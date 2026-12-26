"""Only the pinned bytes may get as far as the parser or compiler."""

import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

from tools.setup import CACHE, SOURCES, TABLES, check, fetch_tables


class BuildInputs(unittest.TestCase):
    def test_symbol_sources(self):
        # Identical symbol bytes can hide setup using a stale MP3 revision.
        audit = json.loads(Path("checks/licences-audit.json").read_text(encoding="utf-8"))
        repo = "n64hub/mario-party-3-recomp"
        revision, = [item["version"] for item in audit["entries"] if item["name"] == repo]
        base = f"https://raw.githubusercontent.com/{repo}/{revision}/syms"
        with patch("tools.setup.fetch") as fetch:
            fetch_tables()
        self.assertCountEqual(fetch.call_args_list, [
            call(f"{base}/{name}", CACHE / name, *TABLES[name])
            for name in ("marioparty3.us.syms.toml", "marioparty3.us.datasyms.toml")
        ])

    def test_digest_and_size(self):
        data = b"valid"
        digest = hashlib.sha256(data).hexdigest()
        with TemporaryDirectory(dir="build") as tmp:
            path = Path(tmp) / "asset"
            with self.assertRaisesRegex(SystemExit, r"Invalid build input asset\. Mend: .*cache entry"):
                check(path, len(data), digest)
            for sample in (b"", b"valid!", b"wrong", b"<img>", b"../..", b"99999"):
                with self.subTest(sample=sample), self.assertRaises(SystemExit):
                    path.write_bytes(sample)
                    check(path, len(data), digest)
            path.write_bytes(data)
            check(path, len(data), digest)
            link = path.with_suffix(".link")
            link.symlink_to(path)
            with self.assertRaises(SystemExit):
                check(link, len(data), digest)

    def test_largest_archive_limit(self):
        _, size, digest = max(SOURCES.values(), key=lambda source: source[1])
        with TemporaryDirectory(dir="build") as tmp:
            path = Path(tmp) / "source"
            path.write_bytes(bytes(size + 1))
            with self.assertRaises(SystemExit):
                check(path, size, digest)
