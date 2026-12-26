"""Exercise the freshly compiled hooks through Trinity's pinned LiveRecomp."""
# Last line: yes
# Done: Run only the fresh package matching this build's digest and verified test inputs.

import argparse
import hashlib
import io
import re
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from tools import results
from tools.setup import BUILD, CACHE, SOURCES, TABLES, check, fetch
from tools.verify import NAME

PATCH = "6070a3b68948a3f97ad633fc0e9c5c08225ba064"
EXTRA = {
    "Decompollaborate/rabbitizer": ("e0d8003047938e2ec3697eaf8d61a84d11d17b43", 155079,
        "088635b06542c6b0a237c85dadb53444aa4269b350e637cddaf86dee83d6a9e0"),
    "zherczeg/sljit": ("f6326087b3404efb07c6d3deed97b3c3b8098c0c", 416563,
        "3a8752f14e4c1c347a95155cc9f879e58be495a41e196e4e655f76c8cd1714ea"),
}
BASES = (16 << 20, 18 << 20)


def inputs(prepare=False):
    for name, expected in TABLES.items():
        check(CACHE / name, *expected)
    for repo, (pin, size, digest) in (SOURCES | EXTRA).items():
        path = CACHE / (repo.split("/")[1] + ".tar.gz")
        if prepare and repo in EXTRA:
            fetch(f"https://codeload.github.com/{repo}/tar.gz/{pin}", path, size, digest)
        else:
            check(path, size, digest)
    patch = CACHE / "N64Recomp.patch"
    expected_patch = (50303, "644e1ebe6d92d1220b0f99e0f45a366cfe8111eef18780cd0322783ddf893164")
    if prepare:
        fetch(f"https://raw.githubusercontent.com/n64hub/N64Recomp-browser/{PATCH}/patches/N64Recomp.patch",
              patch, *expected_patch)
    else:
        check(patch, *expected_patch)


def sources(work):
    for repo in SOURCES | EXTRA:
        if repo == "serge1/ELFIO":
            continue
        name = repo.split("/")[1]
        path = CACHE / (name + ".tar.gz")
        with tarfile.open(path) as archive:
            for item in archive:
                if item.isfile():
                    item.name = item.name.split("/", 1)[1]
                    archive.extract(item, work / name, filter="data")
    patch = CACHE / "N64Recomp.patch"
    subprocess.run(["patch", "--batch", "-F0", "-p1", "-i", patch.resolve()], cwd=work / "N64Recomp", check=True)


def compile_test(work):
    # Keep Rabbitizer's compilation units in sync with the pinned CMake target.
    cmake = (work / "N64Recomp/CMakeLists.txt").read_text(encoding="utf-8")
    units = re.findall(r'/lib/(rabbitizer/[^"]+\.(?:cpp|c))"', cmake)
    units += ["sljit/sljit_src/sljitLir.c", "N64Recomp/LiveRecomp/live_generator.cpp",
              "fmt/src/format.cc", "fmt/src/os.cc", str(Path("tests/live.cpp").resolve())]
    units += [f"N64Recomp/src/{name}.cpp" for name in
              ("analysis", "cgenerator", "config", "mod_symbols", "operations", "recompilation", "symbol_lists")]

    def build(unit):
        number, path = unit
        obj = f"{number}.o"
        compiler = ["gcc", "-std=gnu17"] if path.endswith(".c") else [
            "g++", "-std=c++20", "-include", "cstdlib", "-include", "cstring",
            "-include", "cstdint", "-include", "algorithm"]
        if path.endswith("/tests/live.cpp"):
            compiler.append("-DTEST_BASES=" + ",".join(map(str, BASES)))
        subprocess.run([*compiler, "-IN64Recomp/include", "-Irabbitizer/include", "-Irabbitizer/cplusplus/include",
                        "-Irabbitizer/tables", "-Isljit/sljit_src", "-Ifmt/include", "-Itomlplusplus/include",
                        "-c", path, "-o", obj], cwd=work, check=True)
        return obj

    with ThreadPoolExecutor(3) as pool:
        subprocess.run(["g++", *pool.map(build, enumerate(units)), "-o", "live"], cwd=work, check=True)


def selected():
    rows = Path("tests/turns.inc").read_text(encoding="utf-8").splitlines()
    if (len(rows) < 2 or not re.fullmatch(r"// \S.*", rows[0])
            or not all(re.fullmatch(r"\{[^{}]+\},", row) for row in rows[1:])):
        raise SystemExit("Invalid turn list. Mend: Use a // header then one trial per line in tests/turns.inc.")
    return (len(rows) - 1) * len(BASES)


def progress(counts, events):
    if not re.fullmatch(rb"(?:>\+)*>?", events) or events.count(b">") > counts.unrun:
        raise SystemExit("Invalid trial progress. Mend: Check the markers in tests/live.cpp.")
    counts.passed = events.count(b"+")
    counts.failed = int(events.endswith(b">"))
    counts.unrun -= counts.passed + counts.failed


def run(counts):
    inputs()
    result = subprocess.check_output(["make", "--no-print-directory", "package"], text=True)
    package = (BUILD / NAME).read_bytes()
    receipt = f"{hashlib.sha256(package).hexdigest()}  {BUILD / NAME}"
    if not result.rstrip().endswith(receipt):
        raise SystemExit("LiveRecomp package checksum mismatch. Mend: Stop concurrent builds and retry "
                         "python3 -B -m tools.live in a private checkout.")
    print(receipt, flush=True)
    with TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        with ZipFile(io.BytesIO(package)) as archive:
            for name in ("mod_binary.bin", "mod_syms.bin"):
                (work / name).write_bytes(archive.read(name))
        sources(work)
        compile_test(work)
        try:
            subprocess.run(["./live", (CACHE / "marioparty3.us.syms.toml").resolve()], cwd=work, check=True)
        finally:
            events = work / "progress"
            if events.exists():
                progress(counts, events.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="fetch and verify test inputs after make setup")
    parser.add_argument("--unprepared", action="store_true", help="report blocked trials and fail after setup failure")
    parser.add_argument("--with-native", action="store_true", help="include make test in the offline run")
    args = parser.parse_args()
    if args.prepare:
        if args.unprepared or args.with_native:
            parser.error("preparation and offline checks must run separately")
        inputs(prepare=True)
        return
    suites = {}
    ok = not args.with_native or results.native(suites)
    suites["tests/live.cpp"] = counts = results.Counts(unrun=selected())
    try:
        if args.unprepared:
            raise SystemExit("not run: packaged hooks need successful preparation. Mend: See docs/live.md.")
        run(counts)
    finally:
        complete = results.report(suites)
    if not complete or not ok:
        raise SystemExit("Incomplete checks. Mend: Inspect the failures and rerun all selected cases.")


if __name__ == "__main__":
    main()
