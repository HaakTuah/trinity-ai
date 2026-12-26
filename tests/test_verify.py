"""Fail on a changed hook, a patch or an extra file in a synthetic package."""

import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from tools.verify import verify_archive, verify_symbols


class PackageChecks(unittest.TestCase):
    def test_hooks(self):
        header = struct.pack("<11I", 1, 1, 1, 1, 0, 0, 0, 0, 0, 4, 28)
        symbols = b"N64RSYMS" + header + b"*recomphook_get_return_s32\0\0"
        # Section, five functions (including a helper) and one import call.
        symbols += struct.pack("<7I", 0, 0, 0x81000000, 128, 0, 5, 1)
        functions = {}
        for index, name in enumerate(["helper", "branch_end", "arrow_added", "arrow_selected", "branch_start"]):
            symbols += struct.pack("<2I", index * 16, 16)
            functions[name] = (0x81000000 + index * 16, 16)
        symbols += struct.pack("<4I", 48, 4, 0, 0xFFFFFFFE)
        symbols += struct.pack("<6I", 0, 0, 1, 1, 25, 0)
        for index, offset, target, flag in [
            (4, 0x31B510, 0x80116484, 0), (2, 0xEA790, 0x800D6D2C, 1),
            (3, 0xEA790, 0x800D7518, 1), (1, 0x31B510, 0x80116484, 1),
        ]:
            symbols += struct.pack("<4I", index, offset, target, flag)
        verify_symbols(symbols, functions)
        # Unknown version, replacement, changed name, table lengths, function
        # offset, wrong import slot or name range, helper index, overlay, VRAM, flag.
        for offset in (8, 28, 54, 100, 104, 116, 156, -84, -80, -76, -72, -68, -16, -12, -8, -4):
            with self.subTest(offset=offset), self.assertRaises(SystemExit):
                changed = bytearray(symbols)
                changed[offset] ^= 1
                verify_symbols(bytes(changed), functions)
        # In particular, swapping two valid indices leaves every target intact.
        for pair in ((2, 4), (2, 2), (4, 99)):
            with self.subTest(indices=pair), self.assertRaises(SystemExit):
                changed = bytearray(symbols)
                changed[-64], changed[-48] = pair
                verify_symbols(bytes(changed), functions)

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
