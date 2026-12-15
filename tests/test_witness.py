"""Public witness interoperability and falsification checks."""

from pathlib import Path
import tempfile
import unittest

from benchmark.witness import WitnessLimit, load_witness, verify_witness

ROOT = Path(__file__).resolve().parents[1]


def example():
    return {"schema": "norrell-product-witness/v1", "copies": 1, "rank_bound": 2,
            "atom_order": ["P0", "P1", "P2", "B"], "denominator": 1,
            "terms": [[[1, 0], [0]], [[-1, 0], [3]]]}


class WitnessTests(unittest.TestCase):
    def test_explicit_campaign_files(self):
        for folder, pattern, sizes in [
            ("round 1/norrell_work/phase_search", "N-m*-mixed-upper-*.json",
             {4: 7, 7: 26, 12: 231, 17: 2046, 20: 7671, 23: 27838}),
            ("round 2/block_search", "N-m*-fiber-upper-*.json",
             {11: 138, 12: 230, 13: 322, 16: 1198, 19: 4684}),
        ]:
            files = list((ROOT / folder).glob(pattern))
            self.assertEqual(len(files), len(sizes))
            self.assertEqual(dict(verify_witness(load_witness(p)) for p in files), sizes)

    def test_all_twelve_rays(self):
        obj = example()
        self.assertEqual(verify_witness(obj), (1, 2))
        obj["schema"] = "norrell-product-witness/v2"
        obj["atom_order"] += ["E0", "E1", "C10", "C11", "C12", "C20", "C21", "C22"]
        roots = [(1, 0), (0, 1), (-1, -1)]
        for k, (a, b) in enumerate(roots):
            obj["terms"] = [[[1, 0], [k]], [[-a, -b], [3]]]
            self.assertEqual(verify_witness(obj), (1, 2))
        obj.update(rank_bound=3, denominator=3)
        obj["terms"] = [[[3, 0], [4]], [[3, 0], [5]], [[2, 0], [0]]]
        self.assertEqual(verify_witness(obj), (1, 3))
        # 3*A = 3*Cuv + (3 - 3*w^u)*E1 + (2 + w^v)*P0.
        for u, (a, b) in enumerate(roots[1:]):
            for v, (c, d) in enumerate(roots):
                obj["terms"] = [[[3, 0], [6 + u*3 + v]],
                                [[3 - 3*a, -3*b], [5]], [[2+c, d], [0]]]
                self.assertEqual(verify_witness(obj), (1, 3))

    def test_reject_bad_claims(self):
        for change in [
            {"schema": "unknown"}, {"unknown": 1}, {"atom_order": ["P1", "P0", "P2", "B"]},
            {"denominator": 2}, {"denominator": True}, {"denominator": -1},
            {"copies": 2}, {"copies": 1.0}, {"rank_bound": 3},
            {"terms": [[[1, 0], [0]], [[-1, 0], [0]]]},  # duplicate
            {"terms": [[[1, 0], [0]], [[0, 0], [3]]]},
            {"terms": [[[1, 0], [0]], [[-1, 0], [-1]]]},
            {"terms": [[[1, 0], [0]], [[-1, 0], [4]]]},
            {"terms": [[[1, 0], [False]], [[-1, 0], [3]]]},
            {"terms": [[[True, 0], [0]], [[-1, 0], [3]]]},
            {"terms": [[[1, 0], [0]], [[-1, 1], [3]]]},  # wrong phase
            {"terms": [[[1, 0], [0]], None]},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_witness(example() | change)

    def test_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ambiguous.json"
            path.write_text('{"copies": 1, "copies": 2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                load_witness(path)

    def test_budget_is_inconclusive(self):
        obj = example()
        factor = 1 << 256
        obj.update(denominator=factor, terms=[[[factor, 0], [0]], [[-factor, 0], [3]]])
        with self.assertRaises(WitnessLimit):
            verify_witness(obj)
