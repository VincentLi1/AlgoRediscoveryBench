"""Fast dataset and environment checks. No emulator or downloads needed."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from run import HERE, ROOT, GUESTS, prepare, profile, toolchain
from public import encode
from ibm704 import cards, cases
from offline import request
from image import normalize, epoch
import struct


class ProfileTests(unittest.TestCase):
    def test_publication_year(self):
        for task in json.loads((ROOT / "key.json").read_text())["problems"]:
            year = profile(task["id"])
            self.assertEqual(year, task["year"] - 1)
            allowed = [y for y in GUESTS if y <= year]
            if allowed:
                self.assertEqual(toolchain(year), max(allowed))
            else:
                with self.assertRaises(ValueError):
                    toolchain(year)
        self.assertEqual(profile("P13"), 1958)
        self.assertEqual(profile("P20"), 1998)
        self.assertEqual(profile("P10"), 2014)
        with self.assertRaises(ValueError):
            profile("unknown")

    def test_704_cards(self):
        data = cards([2, [[0, 1, 1000000000]], 0, 1])
        self.assertEqual(
            data, b"    2    1    1    2\n    1    2    1    0    0    0\n"
        )
        self.assertEqual(len(list(cases(False))), 7)
        for n, m in [(1001, 1), (1000, 2001), (500000, 500000)]:
            with self.assertRaisesRegex(ValueError, "task limits"):
                cards([n, [[0, 1, 0]] * m, 0, 1])

    def test_guests(self):
        for year, (kernel, _) in GUESTS.items():
            lock = json.loads((HERE / f"{year}.json").read_text())
            self.assertIn("kernel-image-" + kernel, lock)
            for url, digest in lock.values():
                self.assertTrue(url.startswith("https://archive.debian.org/debian/"))
                self.assertEqual(
                    len(bytes.fromhex(digest)), hashlib.sha256().digest_size
                )

    def test_wrong_digest_blocks_extraction(self):
        with tempfile.TemporaryDirectory() as directory, patch(
            "run.execute"
        ) as execute:
            root = Path(directory)
            (root / "kernel-image-2.0.30.deb").write_bytes(b"wrong package")
            with self.assertRaisesRegex(ValueError, "Cache mismatch"):
                prepare(1997, root, root)
            execute.assert_not_called()

    def test_offline_cache_miss(self):
        with tempfile.TemporaryDirectory() as directory, patch(
            "run.execute"
        ) as execute:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, "Missing"):
                prepare(1999, root, root)
            execute.assert_not_called()

    def test_no_tools(self):
        for pid in ("P10", "P14", "P20"):
            payload = request(pid)
            self.assertEqual(payload["n"], 1)
            self.assertEqual(payload["tools"], [])
            self.assertEqual(payload["tool_choice"], "none")
            self.assertEqual(len(payload["messages"]), 1)
            text = payload["messages"][0]["content"]
            self.assertIn("Submit one complete program.", text)
            self.assertIn("g++ -O2 -static main.cc -o program", text)
            self.assertIn(GUESTS[toolchain(profile(pid))][1], text)
            self.assertIn("libstdc++ 2.9" if pid == "P10" else "libg++ 2.7.2.1", text)
            self.assertEqual(text.count("Public test case"), 5)
            for private in ("http", "key.json", "Classic", "Modern", "QEMU", "ARB_"):
                self.assertNotIn(private, text)
        for n in range(1, 31):
            pid = f"P{n:02d}"
            text = request(pid)["messages"][0]["content"]
            self.assertEqual(text.count("EXAMPLE ") + text.count("Public test case"), 5)
            for forbidden in ("http", "key.json", "QEMU", "ARB_", "pass@", "ChatGPT"):
                self.assertNotIn(forbidden, text)
        self.assertIn("Python 3.4.2", request("P09")["messages"][0]["content"])
        self.assertIn("FORTRAN II", request("P13")["messages"][0]["content"])

    def test_injected_context(self):
        with patch.dict("offline.CONTRACTS", {"P10": "Today is 2026-12-19."}):
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                request("P10")

    def test_ext2_dates(self):
        with tempfile.TemporaryDirectory() as directory:
            disk = Path(directory) / "fixture"
            data = bytearray(17 * 1024)
            for pos, value in [(0, 16), (4, 17), (20, 1), (32, 8), (40, 8), (88, 128)]:
                struct.pack_into("<I", data, 1024 + pos, value)
            for base in (1024, 9216):
                struct.pack_into("<H", data, base + 56, 0xEF53)
            for i, block in enumerate((4, 12)):
                struct.pack_into("<I", data, 2048 + 32 * i + 8, block)
                struct.pack_into("<H", data, 1024 * block, 0o106755)
                for offset in (8, 12, 16):
                    struct.pack_into("<I", data, 1024 * block + offset, 1800000000)
            disk.write_bytes(data)
            self.assertEqual(normalize(disk, 1997), 2)
            normalize(disk, 1997, audit=True)
            data = bytearray(disk.read_bytes())
            for offset in (4096 + 12, 12288 + 16, 9216 + 264):
                self.assertEqual(struct.unpack_from("<I", data, offset)[0], epoch(1997))
                struct.pack_into("<I", data, offset, 1800000000)
                disk.write_bytes(data)
                with self.assertRaises(ValueError):
                    normalize(disk, 1997, audit=True)
                struct.pack_into("<I", data, offset, epoch(1997))

    def test_public_contracts(self):
        self.assertEqual(
            encode("P14", [[4, 7], [[0, 0, 1], [3, 1]]]), b"2 2\n4 7\n0 0 1\n3 1\n"
        )
        self.assertEqual(encode("P20", ["aaa"]), b"aaa\n")
        self.assertEqual(encode("P10", ["aba"]), b"aba\n")
        with self.assertRaises(ValueError):
            encode("P01", ["aba"])


if __name__ == "__main__":
    unittest.main()
