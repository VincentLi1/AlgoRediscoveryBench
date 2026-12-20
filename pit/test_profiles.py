"""Fast dataset and environment checks. No emulator or downloads needed."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from run import HERE, ROOT, GUESTS, prepare, profile
from public import encode


class ProfileTests(unittest.TestCase):
    def test_cutoff(self):
        for task in json.loads((ROOT / "key.json").read_text())["problems"]:
            for cutoff in (1996, 1997, 1999, 2025):
                allowed = [y for y in GUESTS if y <= cutoff and y < task["year"]]
                if allowed:
                    self.assertEqual(profile(task["id"], cutoff), max(allowed))
                else:
                    with self.assertRaises(ValueError):
                        profile(task["id"], cutoff)
        with self.assertRaises(ValueError):
            profile("unknown")

    def test_guests(self):
        for year, (kernel, _) in GUESTS.items():
            lock = json.loads((HERE / f"{year}.json").read_text())
            self.assertIn("kernel-image-" + kernel, lock)
            for url, digest in lock.values():
                self.assertTrue(url.startswith("https://archive.debian.org/debian/"))
                self.assertEqual(len(bytes.fromhex(digest)), hashlib.sha256().digest_size)

    def test_wrong_digest_blocks_extraction(self):
        with tempfile.TemporaryDirectory() as directory, patch("run.execute") as execute:
            root = Path(directory)
            (root / "kernel-image-2.0.30.deb").write_bytes(b"wrong package")
            with self.assertRaisesRegex(ValueError, "Cache mismatch"):
                prepare(1997, root, root)
            execute.assert_not_called()

    def test_public_contracts(self):
        self.assertEqual(encode('P14', [[4,7], [[0,0,1],[3,1]]]), b'2 2\n4 7\n0 0 1\n3 1\n')
        self.assertEqual(encode('P20', ['aaa']), b'aaa\n')
        self.assertEqual(encode('P10', ['aba']), b'aba\n')
        with self.assertRaises(ValueError):
            encode('P01', ['aba'])


if __name__ == '__main__':
    unittest.main()
