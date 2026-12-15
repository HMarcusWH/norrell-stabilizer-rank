import json
import shutil
import tempfile
import unittest
from pathlib import Path

from benchmark import freeze, submission as s
from tests.test_workloads import TEST_SEED, answer, task


class EntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.session = Path(temp.name) / "run"
        args = (b"Public test protocol", TEST_SEED)
        cls.digest = freeze.prepare(*args, cls.session, "a" * 40)
        # Reproducing in a different location must preserve the complete commitment.
        assert freeze.prepare(*args, cls.session.with_name("replay"), "a" * 40) == cls.digest

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.entry = Path(temp.name) / "entry"
        shutil.copytree(s.ROOT / "benchmark/example", self.entry)

    def put(self, name, obj):
        (self.entry / name).write_text(json.dumps(obj))

    def seal(self):
        (self.entry / "SHA256SUMS").write_bytes(s.manifest(self.entry).encode())

    def metadata(self, **fields):
        self.put("submission.json", s._read(self.entry / "submission.json") | fields)

    def attach(self, track, path):
        self.metadata(track=track)
        shutil.rmtree(self.entry / "witnesses")
        shutil.copyfile(path, self.entry / "workload.json")
        self.put("results.json", {"workload_sha256": s._sha(path)})

    def test_key_commitment_is_bound_to_secret(self):
        record = s._read(self.session / "freeze.json")
        key = (self.session / "key.json").read_bytes()
        self.assertNotEqual(record["key_commitment"], freeze.digest(key))
        self.assertNotEqual(record["key_commitment"], s.referee.key_commitment(b"b"*32, key))

    def test_example_and_false_discoveries(self):
        self.assertEqual(s.check(self.entry)["metrics"]["terms"], 2)
        self.metadata(track="B")
        self.put("results.json", {"copies": 1, "terms": 1})
        with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
            s.check(self.entry)
        self.seal()
        with self.assertRaisesRegex(ValueError, "claim differs"):
            s.check(self.entry)
        self.put("results.json", {"copies": 1, "terms": 2})
        self.seal()
        self.assertFalse(s.check(self.entry)["metrics"]["improves_round2"])

    def test_metadata_and_data_only_entries(self):
        with self.assertRaisesRegex(ValueError, "protocol"):
            s.check(self.entry, self.digest)
        self.metadata(track="F")
        self.seal()
        with self.assertRaisesRegex(ValueError, "track"):
            s.check(self.entry)
        self.metadata(track="A")
        (self.entry / "extra.py").write_text("raise AssertionError()")
        self.seal()
        with self.assertRaisesRegex(ValueError, "unexpected submission"):
            s.check(self.entry)
        (self.entry / "results.json").write_text('{"copies":1,"terms":1,"terms":2}')
        self.seal()
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            s.check(self.entry)

    def frozen(self):
        for name in ("terms.md", "freeze.json"):
            shutil.copyfile(self.session / name, self.entry / name)
        self.metadata(protocol=self.digest)

    def test_referee_and_protocol_binding(self):
        self.attach("D", self.session / "challenge.json")
        self.frozen()
        shutil.copyfile(self.session / "key.json", self.entry / "verdicts.json")
        self.seal()
        self.assertEqual(s.check(self.entry, self.digest)["metrics"]["true_reject"], 8)
        (self.entry / "terms.md").write_text("changed budget")
        self.seal()
        with self.assertRaisesRegex(ValueError, "terms"):
            s.check(self.entry)

    def test_competition_and_transfer_cannot_be_substituted(self):
        self.attach("C", self.session / "tasks/transfer.json")
        self.frozen()
        self.seal()
        with self.assertRaisesRegex(ValueError, "frozen track"):
            s.check(self.entry, self.digest)

    def performance(self, arms, records):
        (self.entry / "certificates").mkdir()
        row = dict(setup_ns=7, wall_ns=10, cpu_ns=8, peak_bytes=1024)
        self.put("performance.json", dict(hardware="test", environment="test", budget="test",
                                          runs=[dict.fromkeys(arms, row)] * 3))
        for arm in arms:
            for i in range(1, 4):
                path = self.entry / f"certificates/{arm}-{i}.jsonl"
                path.write_text("".join(json.dumps(a) + "\n" for a in records[arm]))
        self.seal()

    def test_paired_transfer_with_progress(self):
        t = task()
        path = self.entry.parent / "test.json"
        path.write_text(json.dumps([t]))
        self.attach("E", path)
        solved = answer(t, "FEASIBLE", dict(kind="point", point=["1"] + ["0"]*5))
        self.performance(["before", "after"], {"before": [answer(t)], "after": [solved]})
        metrics = s.check(self.entry)["metrics"]
        self.assertEqual(metrics["paired_change_in_resolved"], [1, 1, 1])
        self.assertEqual(metrics["after"]["reported_median_cold_ns"], 17)
        (self.entry / "certificates/after-2.jsonl").write_text("")
        self.seal()
        with self.assertRaisesRegex(ValueError, "missing answers"):
            s.check(self.entry)

    def test_full_competition_abstention(self):
        path = self.session / "tasks/competition.json"
        self.attach("C", path)
        self.frozen()
        self.performance(["solver"], {"solver": list(map(answer, s._read(path)))})
        metrics = s.check(self.entry, self.digest)["metrics"]["solver"]
        self.assertEqual([x["UNRESOLVED"] for x in metrics["certified_counts"]], [180]*3)
        perf = s._read(self.entry / "performance.json")
        perf["runs"][0]["solver"]["cpu_ns"] = -1
        self.put("performance.json", perf)
        self.seal()
        with self.assertRaisesRegex(ValueError, "performance counters"):
            s.check(self.entry)
