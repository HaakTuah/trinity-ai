"""Exercise the freshly compiled hooks through Trinity's pinned LiveRecomp."""
# Last line: yes
# Done: Run only the fresh package matching this build's digest and verified test inputs.

import hashlib
import io
import re
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from tools.setup import BUILD, CACHE, SOURCES, fetch
from tools.verify import NAME

PATCH = "6070a3b68948a3f97ad633fc0e9c5c08225ba064"
RUNTIME = "cdf5abbd5026fef5c364c676e4667c45e42b6863"
RUNTIME_FILES = {
    "COPYING": (35149, "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"),
    "librecomp/src/mod_hooks.cpp": (5485, "698faa889634a61341a28e0df4db1a3a96e04f1e62c28771b32f1f6bf61e2830"),
    "librecomp/src/print.cpp": (2006, "81824e664536a5653a4bca4b825154dc362d86dcac7156b775a5b58d40bdbf7f"),
}
EXTRA = {
    "Decompollaborate/rabbitizer": ("e0d8003047938e2ec3697eaf8d61a84d11d17b43", 155079,
        "088635b06542c6b0a237c85dadb53444aa4269b350e637cddaf86dee83d6a9e0"),
    "zherczeg/sljit": ("f6326087b3404efb07c6d3deed97b3c3b8098c0c", 416563,
        "3a8752f14e4c1c347a95155cc9f879e58be495a41e196e4e655f76c8cd1714ea"),
}


def runtime(work):
    for name, expected in RUNTIME_FILES.items():
        url = f"https://raw.githubusercontent.com/N64Recomp/N64ModernRuntime/{RUNTIME}/{name}"
        fetch(url, CACHE / ("runtime-" + Path(name).name), *expected)
    # Exact pinned definitions for one native mod. Exclude platform headers,
    # unrelated functions, mod sorting and registration of other exports.
    hooks = (CACHE / "runtime-mod_hooks.cpp").read_bytes().splitlines(True)
    debug = (CACHE / "runtime-print.cpp").read_bytes().splitlines(True)
    (work / "runtime.inc").write_bytes(b"".join(hooks[5:68] + hooks[95:98] + debug[31:46]))


def sources(work):
    runtime(work)
    for repo, (pin, size, digest) in (SOURCES | EXTRA).items():
        if repo == "serge1/ELFIO":
            continue
        name = repo.split("/")[1]
        path = CACHE / (name + ".tar.gz")
        fetch(f"https://codeload.github.com/{repo}/tar.gz/{pin}", path, size, digest)
        with tarfile.open(path) as archive:
            for item in archive:
                if item.isfile():
                    item.name = item.name.split("/", 1)[1]
                    archive.extract(item, work / name, filter="data")
    patch = CACHE / "N64Recomp.patch"
    fetch(f"https://raw.githubusercontent.com/n64hub/N64Recomp-browser/{PATCH}/patches/N64Recomp.patch",
          patch, 50303, "644e1ebe6d92d1220b0f99e0f45a366cfe8111eef18780cd0322783ddf893164")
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
        subprocess.run([*compiler, "-I.", "-IN64Recomp/include", "-Irabbitizer/include", "-Irabbitizer/cplusplus/include",
                        "-Irabbitizer/tables", "-Isljit/sljit_src", "-Ifmt/include", "-Itomlplusplus/include",
                        "-c", path, "-o", obj], cwd=work, check=True)
        return obj

    with ThreadPoolExecutor(3) as pool:
        subprocess.run(["g++", *pool.map(build, enumerate(units)), "-o", "live"], cwd=work, check=True)


def main():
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
        # A seekable stream allows the test to check the exact runtime output per turn.
        with (work / "records").open("w+b") as output:
            subprocess.run(["./live", (CACHE / "marioparty3.us.syms.toml").resolve()],
                           stdout=output, cwd=work, check=True)
            output.seek(0)
            sys.stdout.buffer.write(output.read())


if __name__ == "__main__":
    main()
