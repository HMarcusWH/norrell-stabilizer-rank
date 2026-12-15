import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from benchmark import workloads as w


# Small public controls only. Never use as an evaluation seed.
TEST_SEED = b"fixture-" * 4


def task(scale=1):
    # The first column is scale * B^3. The other columns have exactly one P0.
    t = dict(m=3, k=3, support=[[3, 3, 3], [3, 3, 0], [3, 0, 3]],
             column_scale=scale, target=[[0, 0]] * 7 + [[1, 0]])
    t["id"] = hashlib.sha256(w._encode(t)).hexdigest()
    return t


def answer(t, status="UNRESOLVED", cert=None):
    return {"id": t["id"], "disposition": status, "certificate": cert}


class WorkloadsTest(unittest.TestCase):
    def test_published_replay(self):
        self.assertEqual(w.replay(), dict(traces=18, tasks=180, certificates=3240))

    def test_split_is_deterministic_unlabelled_and_excludes_published_orbits(self):
        used = set()
        for name in ("calibration", "evaluation"):
            for t in w._published(name):
                orbit = w._fingerprint(t["support"])
                self.assertEqual(orbit, t["family_fingerprint"])
                used.add(orbit)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "first"
            manifest = w.generate(TEST_SEED, out, 4)
            self.assertEqual(manifest, w.generate(TEST_SEED, Path(folder) / "second", 4))
            with self.assertRaises(FileExistsError):
                w.generate(TEST_SEED, out, 4)
            for stage in ("competition", "transfer"):
                data = (out / f"{stage}.json").read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), manifest[stage + "_sha256"])
                tasks = json.loads(data)
                self.assertEqual(len(tasks), 36)
                for t in tasks:
                    self.assertNotIn("evaluator_kind", t)
                    orbit = w._fingerprint(t["support"])
                    self.assertNotIn(orbit, used)
                    used.add(orbit)
                self.assertEqual(w.verify(tasks, map(answer, tasks))["UNRESOLVED"], 36)

    def test_output_must_be_private_and_outside_checkout(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "fake"
            with patch.object(w, "ROOT", root):
                for name in ("", "round 1", "round 2", ".git", "round 1/new"):
                    with self.assertRaisesRegex(ValueError, "outside"):
                        w.generate(TEST_SEED, root / name / "test")
                self.assertFalse(root.exists())
                root.mkdir()
                link = Path(folder) / "link"
                try:
                    link.symlink_to(root, target_is_directory=True)
                except OSError:
                    self.skipTest("directory symlinks unavailable")
                with self.assertRaisesRegex(ValueError, "outside"):
                    w.generate(TEST_SEED, link / "test")

    def test_point_and_rank_loss(self):
        t = task(1009)
        cert = dict(kind="point", point=["1/1009"] + ["0"] * 5)
        counts = w.verify([t], [answer(t, "FEASIBLE", cert)])
        self.assertEqual(counts, {"FEASIBLE": 1, "INFEASIBLE": 0, "UNRESOLVED": 0})
        # A nonzero target and a zero matrix modulo 1009 do not disprove feasibility.
        wrong = dict(kind="modular", prime=1009, rank=6, augmented_rank=7)
        with self.assertRaises(ValueError):
            w.verify([t], [answer(t, "INFEASIBLE", wrong)])
        for point in (["0"] * 6, ["1/1009"], [0.0] * 6, ["1/0"] * 6):
            with self.assertRaises(ValueError):
                w.verify([t], [answer(t, "FEASIBLE", dict(kind="point", point=point))])

    def test_left_and_modular_rejections(self):
        t = task()
        t["target"][0] = [1, 0]
        del t["id"]
        t["id"] = hashlib.sha256(w._encode(t)).hexdigest()
        left = dict(kind="left", left=["1"] + ["0"] * 15)
        mod = dict(kind="modular", prime=1009, rank=6, augmented_rank=7)
        for cert in (left, mod):
            self.assertEqual(w.verify([t], [answer(t, "INFEASIBLE", cert)])["INFEASIBLE"], 1)
        for bad in (dict(left, left=["0"]*16), dict(mod, prime=7), dict(mod, rank=5)):
            with self.assertRaises(ValueError):
                w.verify([t], [answer(t, "INFEASIBLE", bad)])

    def test_partial_repeated_unbound_or_changed_tasks_fail(self):
        t = task()
        for records in ([], [answer(t)]*2, [answer(task(1009))],
                        [answer(t, cert={})], [answer(t, "TIMEOUT")]):
            with self.assertRaises(ValueError):
                w.verify([t], records)
        with self.assertRaises(ValueError):
            w.verify([t, t], [answer(t)])
        t["target"][0] = [1, 1]
        with self.assertRaisesRegex(ValueError, "ID"):
            w.verify([t], [answer(t)])
