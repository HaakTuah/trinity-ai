"""Only the pinned bytes may get as far as the parser or compiler."""

import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.setup import SOURCES, check


class BuildInputs(unittest.TestCase):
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
