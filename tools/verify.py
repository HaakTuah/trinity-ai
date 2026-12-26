"""Check only this build's output. Never open a user-supplied mod."""
# Last line: yes
# Done: Reject unexpected game references, targets, imports, hooks, replacements and archive contents.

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
ELF = BUILD / "mod.elf"


def verify_inputs(inputs):
    # Resolve exactly the two tables whose bytes the setup checks below cover.
    expected = {
        "elf_path": ELF.as_posix(),
        "mod_filename": Path(NAME).stem,
        "func_reference_syms_file": (CACHE / "marioparty3.us.syms.toml").as_posix(),
        "data_reference_syms_files": [(CACHE / "marioparty3.us.datasyms.toml").as_posix()],
        "additional_files": [],
    }
    if inputs != expected:
        raise SystemExit("Unexpected inputs in mod.toml. Mend: Restore the checked ELF, both pinned "
                         "MP3 tables, the trinity_ai filename and no additional files.")


def verify_relocations(data, length):
    # R_MIPS_26 external jumps: selector import zero and __osRdbSend in
    # MP3's .main section. LiveRecomp independently resolves the table entry.
    external = []
    for offset, kind, target, section in struct.iter_unpack("<4I", data):
        if offset % 4 or offset + 4 > length:
            raise SystemExit("Relocation outside mod_binary.bin. Mend: Check mod.ld and the linked code.")
        if section != 0x80000000:  # local section zero
            external.append((kind, section, target))
    if sorted(external) != [(4, 0x1060, 0x8007B6D0 - 0x80000460), (4, 0xFFFFFFFE, 0)]:
        raise SystemExit("Unexpected external references in mod_syms.bin. "
                         "Mend: Check the selector import and debug call against docs/hook.md.")


def verify_symbols(data, functions, length):
    # Pinned N64Recomp src/mod_symbols.cpp. One section, one dependency,
    # one import and four hooks. No replacements, exports or events.
    header = struct.pack("<8s11I", b"N64RSYMS", 1, 1, 1, 1, 0, 0, 0, 0, 0, 4, 28)
    selector = b"recomphook_get_return_s32"
    if not data.startswith(header + b"*" + selector) or len(data) < 108:
        raise SystemExit("Unexpected mod_syms.bin version, import or patch counts. "
                         "Mend: Check the pinned packager and remove unintended imports or replacements.")

    # SectionHeaderV1 follows the header and 28-byte padded string table.
    flags, position, base, size, _, count, relocs = struct.unpack_from("<7I", data, 80)
    if flags or position or size != length:
        raise SystemExit("Invalid mod_syms.bin section. Mend: Check that mod.ld produces one relocatable "
                         "section covering the entire binary at file offset zero.")
    reloc_start = 108 + 8 * count
    dep_start = reloc_start + 16 * relocs
    if dep_start + 24 + 4 * 16 != len(data):
        raise SystemExit("Invalid mod_syms.bin function or relocation table length. "
                         "Mend: Rebuild RecompModTool with make setup and check its symbol format.")

    # DependencyV1 and ImportV1 must point at '*' and the complete selector
    # name. Each import call (R_MIPS_26) must target import slot zero.
    names = struct.unpack_from("<4x5I", data, dep_start)
    verify_relocations(data[reloc_start:dep_start], length)
    if names != (0, 1, 1, len(selector), 0):
        raise SystemExit("Unexpected mod_syms.bin runtime import. "
                         "Mend: Check that only recomphook_get_return_s32 is imported in src/observer.c.")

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
            raise SystemExit("Unexpected Chilly Waters hook or callback index in mod_syms.bin. "
                             "Mend: Match the four hook declarations in src/observer.c to docs/hook.md.")
        used.add(index)
        offset, size = struct.unpack_from("<2I", data, 108 + 8 * index)
        if not size or offset + size > length or functions.get(name) != (base + offset, size):
            raise SystemExit(f"Hook does not match {name} in mod.elf. "
                             "Mend: Check its hook declaration and linked section against docs/hook.md.")


def verify_archive(path, files):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != FILES or any(archive.read(k) != files[k] for k in FILES):
            raise SystemExit("Unexpected mod archive contents. "
                             "Mend: Check the three payloads listed in docs/build.md and remove extra inputs.")


def package():
    config = tomllib.loads(Path("mod.toml").read_text(encoding="utf-8"))
    verify_inputs(config.get("inputs"))
    if not (BUILD / "RecompModTool").is_file():
        raise SystemExit("Missing build/RecompModTool. Mend: Run make setup before make package.")
    for name, expected in TABLES.items():
        check(CACHE / name, *expected)
    external = subprocess.check_output(
        ["nm", "--undefined-only", "--format=just-symbols", ELF], text=True)
    if set(external.splitlines()) != {"GwPlayer", "GwSystem", "__osRdbSend"}:
        raise SystemExit("Unexpected game references in mod.elf. "
                         "Mend: Inspect nm --undefined-only build/mod.elf against the observer ABI.")
    symbols = subprocess.check_output(["nm", "--defined-only", "--format=posix", ELF], text=True)
    rows = (row.split() for row in symbols.splitlines())
    functions = {row[0]: (int(row[2], 16), int(row[3], 16)) for row in rows if len(row) == 4 and row[1] == "T"}
    manifest = config["manifest"]
    if manifest["game_id"] != "mariopartytrinity" or manifest["minimum_recomp_version"] != "0.2.2":
        raise SystemExit("Wrong target in mod.toml. Mend: Restore mariopartytrinity and minimum version 0.2.2.")
    with TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        subprocess.run([BUILD / "RecompModTool", "mod.toml", work], check=True)
        files = {name: (work / name).read_bytes() for name in FILES}
        if json.loads(files["mod.json"]) != manifest or not files["mod_binary.bin"]:
            raise SystemExit("Empty mod_binary.bin or mismatched mod.json. "
                             "Mend: Check mod.ld and the manifest in mod.toml, then rebuild the package.")
        verify_symbols(files["mod_syms.bin"], functions, len(files["mod_binary.bin"]))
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
