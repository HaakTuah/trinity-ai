"""Fail on a changed hook, a patch or an extra file in a synthetic package."""

import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from tools.verify import verify_archive, verify_inputs, verify_symbols


class PackageChecks(unittest.TestCase):
    def test_inputs(self):
        inputs = {
            "elf_path": "build/mod.elf",
            "mod_filename": "trinity_ai",
            "func_reference_syms_file": "build/cache/marioparty3.us.syms.toml",
            "data_reference_syms_files": ["build/cache/marioparty3.us.datasyms.toml"],
            "additional_files": [],
        }
        verify_inputs(inputs)
        for key, value in inputs.items():
            with self.subTest(field=key), self.assertRaisesRegex(SystemExit, "Unexpected inputs"):
                verify_inputs({**inputs, key: ["other"] if isinstance(value, list) else "other"})
        for invalid in (None, {}, {**inputs, "extra": []}, {**inputs, "additional_files": None}):
            with self.assertRaises(SystemExit):
                verify_inputs(invalid)

    def test_hooks(self):
        header = struct.pack("<11I", 1, 1, 1, 1, 0, 0, 0, 0, 0, 4, 28)
        symbols = b"N64RSYMS" + header + b"*recomphook_get_return_s32\0\0"
        # Section, five functions (including a helper), selector and debug call.
        symbols += struct.pack("<7I", 0, 0, 0x81000000, 128, 0, 5, 2)
        functions = {}
        for index, name in enumerate(["helper", "branch_end", "arrow_added", "arrow_selected", "branch_start"]):
            symbols += struct.pack("<2I", index * 16, 16)
            functions[name] = (0x81000000 + index * 16, 16)
        symbols += struct.pack("<4I", 48, 4, 0, 0xFFFFFFFE)
        symbols += struct.pack("<4I", 16, 4, 0x7B270, 0x1060)
        symbols += struct.pack("<6I", 0, 0, 1, 1, 25, 0)
        for index, offset, target, flag in [
            (4, 0x31B510, 0x80116484, 0), (2, 0xEA790, 0x800D6D2C, 1),
            (3, 0xEA790, 0x800D7518, 1), (1, 0x31B510, 0x80116484, 1),
        ]:
            symbols += struct.pack("<4I", index, offset, target, flag)
        verify_symbols(symbols, functions, 128)
        # Hook records can arrive in any order.
        verify_symbols(symbols[:-64] + symbols[-16:] + symbols[-64:-16], functions, 128)
        with self.assertRaises(SystemExit):
            verify_symbols(symbols, functions, 124)
        # A bad extent must fail even when it agrees with the supplied ELF.
        for offset, size in ((124, 8), (64, 0)):
            changed = bytearray(symbols)
            struct.pack_into("<2I", changed, 140, offset, size)
            with self.assertRaises(SystemExit):
                verify_symbols(bytes(changed), {**functions, "branch_start": (0x81000000 + offset, size)}, 128)
        # Unknown version, replacement, changed name, table lengths, function
        # offset, wrong import slot or name range, helper index, overlay, VRAM, flag.
        for offset in (8, 28, 54, 80, 84, 92, 100, 104, 116, 148, 156, 168, 172, 176,
                       -84, -80, -76, -72, -68, -16, -12, -8, -4):
            with self.subTest(offset=offset), self.assertRaises(SystemExit):
                changed = bytearray(symbols)
                changed[offset] ^= 1
                verify_symbols(bytes(changed), functions, 128)
        # In particular, swapping two valid indices leaves every target intact.
        for pair in ((2, 4), (2, 2), (4, 99)):
            with self.subTest(indices=pair), self.assertRaises(SystemExit):
                changed = bytearray(symbols)
                changed[-64], changed[-48] = pair
                verify_symbols(bytes(changed), functions, 128)

    def test_files(self):
        files = {"mod.json": b"{}", "mod_binary.bin": b"code", "mod_syms.bin": b"hooks"}
        with TemporaryDirectory(dir="build") as tmp:
            path = Path(tmp) / "sample.nrm"
            with ZipFile(path, "w") as archive:
                for name, payload in files.items():
                    archive.writestr(name, payload)
            verify_archive(path, files)
            with self.assertRaisesRegex(SystemExit, r"archive contents\. Mend: .*payloads"):
                verify_archive(path, {**files, "mod_binary.bin": b"other"})
            with ZipFile(path, "a") as archive:
                archive.writestr("../extra", b"")
            with self.assertRaises(SystemExit):
                verify_archive(path, files)
