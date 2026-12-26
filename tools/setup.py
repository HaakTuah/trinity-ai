"""Prepare a local packaging tool and the two MP3 name/address tables."""
# Last line: yes
# Done: Reject missing, linked or unpinned inputs before parsing or compiling them.

import hashlib
import subprocess
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

BUILD = Path("build")
CACHE = BUILD / "cache"
MP3 = "48c65bec0db46eff507587474e1918a7e0d1d8c6"
TABLES = {
    "marioparty3.us.syms.toml":
        (878462, "2f3c5ce93f8280c8bbe2c3fbe7e419cc81b95d50a7a64732377c8787d269100c"),
    "marioparty3.us.datasyms.toml":
        (3265908, "85b3e059b668f6832098f4786e24255c71b89c4336c392edc7789b2062b51300"),
}
# RecompModTool and its linked dependencies from N64Recomp's gitlinks.
SOURCES = {
    "N64Recomp/N64Recomp": ("81213c1831fab2521a6a5459c67b63437d67e253", 121244,
        "eeaa1d172adc718832f4b2b3ae5bea5a2678693dbf4294bdace259f48bd6dc91"),
    "serge1/ELFIO": ("ad8b641f9682b6091ba8b9f7c8152255c1a2c803", 4150580,
        "7ac1348e9bc9fc2c983c6ce318ee0398626f2dbdafe3a3382f7cd56a3caa09b4"),
    "fmtlib/fmt": ("407c905e45ad75fc29bf0f9bb7c5c2fd3475976f", 711737,
        "2bc1fe4a5b6d5d6a614239b4ca1d520e66e152a02d3d262684d26dfd6ab3438a"),
    "marzer/tomlplusplus": ("1f7884e59165e517462f922e7b6de131bd9844f3", 1297209,
        "e2af055f0ababf8ed4d6294df1f2616494f5f01d8f3df5100400597672841c4c"),
}


def check(path, size, digest):
    if (path.is_symlink() or not path.is_file() or path.stat().st_size != size
            or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
        raise SystemExit(f"Invalid build input {path.name}. Mend: Verify its source and digest in tools/setup.py "
                         "or tools/live.py. Remove only the bad cache entry and run make setup. "
                         "For packaged tests run python3 -B -m tools.live --prepare before retrying.")


def fetch(url, path, size, digest):
    if not path.exists():
        print(f"Fetching {path.name}", flush=True)
        with TemporaryDirectory(dir=CACHE) as tmp:
            dest = Path(tmp) / "download"
            subprocess.run(["curl", "-q", "--fail", "--silent", "--show-error",
                            "--proto", "=https", "--max-time", "120",
                            "--max-filesize", str(size), "-o", dest, url], check=True)
            check(dest, size, digest)
            dest.replace(path)
    check(path, size, digest)


def extract_sources(work):
    for repo, (commit, size, digest) in SOURCES.items():
        name = repo.split("/")[1]
        path = CACHE / (name + ".tar.gz")
        fetch(f"https://codeload.github.com/{repo}/tar.gz/{commit}", path, size, digest)
        with tarfile.open(path) as archive:
            for member in archive:
                _, _, rel = member.name.partition("/")
                if member.isfile() and rel.startswith(("include/", "src/", "RecompModTool/", "elfio/")):
                    member.name = rel
                    archive.extract(member, work / name, filter="data")


def setup():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, expected in TABLES.items():
        url = f"https://raw.githubusercontent.com/n64hub/mario-party-3-recomp/{MP3}/syms/{name}"
        fetch(url, CACHE / name, *expected)
    # Build the sources of just the RecompModTool, N64RecompElf and fmt targets.
    # No upstream build scripts, submodule checkouts or installation required.
    with TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        extract_sources(work)
        print("Compiling RecompModTool", flush=True)
        subprocess.run([
            "g++", "-std=c++20", "-include", "cstdint", "-include", "cstdlib", "-include", "cstring",
            "-IN64Recomp/include", "-Ifmt/include", "-IELFIO", "-Itomlplusplus/include",
            "N64Recomp/RecompModTool/main.cpp", "N64Recomp/src/mod_symbols.cpp", "N64Recomp/src/elf.cpp",
            "N64Recomp/src/mdebug.cpp", "N64Recomp/src/symbol_lists.cpp", "N64Recomp/src/config.cpp",
            "fmt/src/format.cc", "fmt/src/os.cc", "-o", "RecompModTool",
        ], cwd=work, check=True)
        (work / "RecompModTool").replace(BUILD / "RecompModTool")


if __name__ == "__main__":
    setup()
