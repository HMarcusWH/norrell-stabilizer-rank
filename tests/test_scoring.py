import unittest
from math import comb

from benchmark.scoring import LIMIT, check, hunt_family, score, strict_target


class ReferenceTests(unittest.TestCase):
    def test_archived_tables(self):
        check()
        rows = (score(m, 1) for m in range(1, LIMIT + 1))
        improved = [row["copies"] for row in rows if row["round2"] < row["round1"]]
        self.assertEqual(sum(m <= 100 for m in improved), 59)
        self.assertEqual(len(improved), 659)

    def test_hunt_definition(self):
        # Direct double sum as written in the paper, independent of the shortcut.
        def direct(t, s):
            return 3**(t + 1) + sum(
                comb(t, j) * comb(s, k) * 3**j
                for j in range(t + 1) for k in range(s + 1) if t + s - j - k >= 3
            )
        for m in range(1, 101):
            self.assertEqual(hunt_family(m), min(direct(t, m - 3*t) for t in range(m//3 + 1)))

    def test_supplementary_blocks(self):
        for m, raw, known in [(1, 3, 2), (4, 8, 7)]:
            row = score(m, known)
            self.assertEqual((row["hunt_family"], row["baseline"]), (raw, known))
            self.assertFalse(row["improves_baseline"])

    def test_ties_and_improvements(self):
        row = score(12, 230)
        self.assertEqual([row[k] for k in ("hunt_family", "baseline", "round1", "round2")],
                         [256, 252, 231, 230])
        self.assertTrue(row["improves_baseline"])
        self.assertTrue(row["improves_round1"])
        self.assertFalse(row["improves_round2"])
        self.assertTrue(score(12, 229)["improves_round2"])
        self.assertFalse(score(12, 229)["improves_hunt_exponent"])

    def test_strict_targets(self):
        for m, last in [(11, 128), (12, 199), (21, 10551), (42, 10552**2 - 1),
                        (987, 10552**47 - 1), (1000, strict_target(1000))]:
            self.assertEqual(strict_target(m), last)
            self.assertTrue(score(m, last)["improves_hunt_exponent"])
            self.assertFalse(score(m, last + 1)["improves_hunt_exponent"])

    def test_invalid_inputs(self):
        for bad in [0, -1, 1.0, False, True, "2", None]:
            with self.assertRaises(ValueError):
                score(bad, 1)
            with self.assertRaises(ValueError):
                score(1, bad)
        with self.assertRaises(ValueError):
            score(LIMIT + 1, 1)
