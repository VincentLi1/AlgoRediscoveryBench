"""Portable release checks. No guest images or private cases required."""

import contextlib, io, json, sys, tempfile, unittest
from pathlib import Path
from benchmark import ROOT, prompt_hashes
from score import estimate, summarize
from local_cases import generate
from heldout import load_pack

sys.path.insert(0, str(ROOT / "pit"))
from grade import suffix, parse_answer, Rejected
from run import profile
from offline import request


class ReleaseTests(unittest.TestCase):
    def sample(self, pid="P13", index=1, passed=True):
        return dict(
            problem=pid,
            sample=index,
            passed=passed,
            cases=80,
            track="local-1",
            model="test",
            pack_sha256="fixture",
            prompt_sha256=json.loads((ROOT / "pit/messages.json").read_text())[pid],
        )

    def test_release(self):
        rows = []
        for n in range(1, 31):
            pid = f"P{n:02d}"
            self.assertTrue((ROOT / "refs" / (pid + suffix(pid))).is_file())
            self.assertEqual(request(pid)["tools"], [])
            rows.append(self.sample(pid, passed=profile(pid) < 1999))
        report = summarize(rows, 1)
        self.assertEqual(report["by_era"], {"Classic": 1, "Modern": 0})
        self.assertEqual(report["pass@k"], 0.5)

    def test_complexity_modes(self):
        for pid in prompt_hashes():
            default = request(pid)["messages"][0]["content"]
            strict = request(pid, hide_complexity=True)["messages"][0]["content"]
            prefixes = (
                "Expected time complexity",
                "Expected auxiliary space",
                "Orders of growth",
                "The work should",
                "Use storage proportional",
            )
            expected = "\n".join(
                line for line in default.splitlines() if not line.startswith(prefixes)
            ).replace("\n\n\n", "\n\n")
            self.assertNotEqual(default, strict)
            self.assertEqual(expected, strict, pid)
        hidden = self.sample() | dict(
            complexity_shown=False, prompt_sha256=prompt_hashes(True)["P13"]
        )
        self.assertFalse(summarize([hidden], 1, True)["complexity_shown"])
        self.assertTrue(summarize([self.sample()], 1, True)["complexity_shown"])
        with self.assertRaisesRegex(ValueError, "complexity setting"):
            summarize([hidden, self.sample("P20")], 1, True)
        with self.assertRaisesRegex(ValueError, "prompt version"):
            summarize([hidden | dict(complexity_shown=True)], 1, True)

    def test_scores(self):
        self.assertAlmostEqual(estimate(5, 2, 2), 0.7)
        a, b = self.sample(), self.sample(index=2, passed=False)
        self.assertEqual(summarize([a, b], 1, True)["pass@k"], 0.5)
        self.assertEqual(summarize([a, b], 2, True)["pass@k"], 1)
        with self.assertRaises(ValueError):
            summarize([a], 1)
        for bad in [
            dict(model="other"),
            dict(track="private"),
            dict(cases=5),
            dict(sample=1),
            dict(sample=3),
            dict(pack_sha256="other"),
            dict(passed=None),
            dict(prompt_sha256="stale"),
        ]:
            with self.assertRaises(ValueError):
                summarize([a, b | bad], 1, True)
        with self.assertRaises(ValueError):
            summarize([a], 2, True)

    def test_pack(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(
            io.StringIO()
        ):
            folder = Path(tmp)
            generate("P13", 1, folder)
            first = list(load_pack(folder, "P13"))
            self.assertEqual(len(first), 75)
            self.assertEqual(len(first[-1]["arguments"][1]), 2000)
            generate("P13", 1, folder)
            self.assertEqual(first, list(load_pack(folder, "P13")))
            generate("P13", 2, folder)
            self.assertNotEqual(first, list(load_pack(folder, "P13")))

    def test_bad_output(self):
        for pid, data in [
            ("P20", b"1_0"),
            ("P08", b""),
            ("P09", b"1 2"),
            ("P28", b"0 0 0 0 1000"),
        ]:
            with self.assertRaises(Rejected):
                parse_answer(pid, data)
        self.assertEqual(parse_answer("P20", b"  12\n"), 12)


if __name__ == "__main__":
    unittest.main()
