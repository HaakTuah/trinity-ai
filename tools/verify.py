"""Check only this build's output. Never open a user-supplied mod."""

import hashlib
import json
import struct
import subprocess
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from tools.setup import BUILD, CACHE, TABLES, check

FILES = ["mod.json", "mod_binary.bin", "mod_syms.bin"]
NAME = "trinity_ai.nrm"


def verify_symbols(data, functions):
    # Pinned N64Recomp src/mod_symbols.cpp. One section, one dependency,
    # one import and four hooks. No replacements, exports or events.
    header = struct.pack("<8s11I", b"N64RSYMS", 1, 1, 1, 1, 0, 0, 0, 0, 0, 4, 28)
    selector = b"recomphook_get_return_s32"
    if not data.startswith(header + b"*" + selector) or len(data) < 108:
        raise SystemExit("Unexpected symbol version, import or patch counts.")

    # SectionHeaderV1 follows the header and 28-byte padded string table.
    _, _, base, _, _, count, relocs = struct.unpack_from("<7I", data, 80)
    reloc_start = 108 + 8 * count
    dep_start = reloc_start + 16 * relocs
    if dep_start + 24 + 4 * 16 != len(data):
        raise SystemExit("Invalid function or relocation table length.")

    # DependencyV1 and ImportV1 must point at '*' and the complete selector
    # name. Each import call (R_MIPS_26) must target import slot zero.
    names = struct.unpack_from("<4x5I", data, dep_start)
    jumps = {(kind, slot) for _, kind, slot, target in
             struct.iter_unpack("<4I", data[reloc_start:dep_start]) if target == 0xFFFFFFFE}
    if names != (0, 1, 1, len(selector), 0) or jumps != {(4, 0)}:
        raise SystemExit("Unexpected runtime import.")

    # Resolve HookV1 indices through FuncV1, comparing with this ELF. A
    # compiler can reorder callbacks or emit additional helper functions.
    expected = {
        (0x31B510, 0x80116484, 0): "branch_start",
        (0x31B510, 0x80116484, 1): "branch_end",
        (0x0EA790, 0x800D6D2C, 1): "arrow_added",
        (0x0EA790, 0x800D7518, 1): "arrow_selected",
    }
    used = set()
    for index, overlay, address, flag in struct.iter_unpack("<4I", data[-64:]):
        name = expected.pop((overlay, address, flag), None)
        if not name or index >= count or index in used:
            raise SystemExit("Unexpected Chilly Waters hook or callback index.")
        used.add(index)
        offset, size = struct.unpack_from("<2I", data, 108 + 8 * index)
        if functions.get(name) != (base + offset, size):
            raise SystemExit("Hook points at the wrong callback.")


def verify_archive(path, files):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != FILES or any(archive.read(k) != files[k] for k in FILES):
            raise SystemExit("Unexpected mod contents.")


def package():
    if not (BUILD / "RecompModTool").is_file():
        raise SystemExit("Run make setup first.")
    for name, expected in TABLES.items():
        check(CACHE / name, *expected)
    external = subprocess.check_output(
        ["nm", "--undefined-only", "--format=just-symbols", BUILD / "mod.elf"], text=True)
    if set(external.splitlines()) != {"GwPlayer", "GwSystem", "__osRdbSend"}:
        raise SystemExit("Unexpected game references.")
    symbols = subprocess.check_output(["nm", "--defined-only", "--format=posix", BUILD / "mod.elf"], text=True)
    rows = (row.split() for row in symbols.splitlines())
    functions = {row[0]: (int(row[2], 16), int(row[3], 16)) for row in rows if len(row) == 4 and row[1] == "T"}
    manifest = tomllib.loads(Path("mod.toml").read_text(encoding="utf-8"))["manifest"]
    if manifest["game_id"] != "mariopartytrinity" or manifest["minimum_recomp_version"] != "0.2.2":
        raise SystemExit("Expected Trinity 0.2.2 as the minimum target.")
    with TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        subprocess.run([BUILD / "RecompModTool", "mod.toml", work], check=True)
        files = {name: (work / name).read_bytes() for name in FILES}
        if json.loads(files["mod.json"]) != manifest or not files["mod_binary.bin"]:
            raise SystemExit("Missing mod code or mismatched manifest.")
        verify_symbols(files["mod_syms.bin"], functions)
        verify_archive(work / NAME, files)
        # Info-ZIP records timestamps and local account IDs. Rewrap the exact
        # payloads with deterministic ZIP headers and verify again before moving.
        out = work / "checked.nrm"
        with ZipFile(out, "w") as archive:
            for name in FILES:
                archive.writestr(ZipInfo(name), files[name])
        verify_archive(out, files)
        out.replace(BUILD / NAME)
    print(f"{hashlib.sha256((BUILD / NAME).read_bytes()).hexdigest()}  {BUILD / NAME}")


if __name__ == "__main__":
    package()
