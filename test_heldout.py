"""Exercise alternative answers without requiring the private packs."""
import unittest
from heldout import accepts


class WitnessTests(unittest.TestCase):
    def test_alternatives(self):
        cases = [
            ("P05", [[1]], [1], [0], []),
            ("P06", [[2,3],[[0,2]]], [[2,1]], [[3,1]], [[4,1]]),
            ("P07", [2,[[1,2]]], [1,0], [0,1], [0,0]),
            ("P12", [2,1,[[0,0],[1,0]]], [[0,0]], [[1,0]], [[1,1]]),
            ("P13", [3,[[0,1,1],[1,2,1],[0,2,2]],0,2], [2,[0,2]], [2,[0,1,2]], [2,[0,1]]),
            ("P17", [[[1,0],[2,0],[3,0]]], [0,1], [2,1], [0,2]),
            ("P18", [3,[[0,1],[1,0]]], [[0,1],[2]], [[2],[1,0]], [[0],[1,2]]),
            ("P24", [[2,1,3]], [0,2], [1,2], [0,1]),
        ]
        for pid, args, expected, valid, invalid in cases:
            with self.subTest(pid=pid):
                self.assertTrue(accepts(pid, args, expected, valid))
                self.assertFalse(accepts(pid, args, expected, invalid))


if __name__ == "__main__":
    unittest.main()
