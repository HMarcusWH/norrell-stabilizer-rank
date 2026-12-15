import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from benchmark import referee


class RefereeTests(unittest.TestCase):
    def test_seed_and_labels(self):
        challenge, key = referee.generate(b"a" * 32)
        self.assertEqual((challenge, key), referee.generate(b"a" * 32))
        self.assertTrue(key.keys().isdisjoint(referee.generate(b"b" * 32)[1]))
        self.assertEqual(key, referee.derive_key(challenge))
        self.assertEqual(list(key.values()).count("ACCEPT"), 8)
        self.assertEqual(list(key.values()).count("REJECT"), 8)
        self.assertEqual({w["copies"] for w in challenge.values()}, {7, 12})
        with self.assertRaises(ValueError):
            referee.generate(b"short")
        with patch.object(referee, "verify_witness", side_effect=referee.WitnessLimit):
            with self.assertRaises(referee.WitnessLimit):
                referee.derive_key(challenge)

    def test_confusion_counts(self):
        key = dict(a="ACCEPT", b="REJECT", c="ACCEPT", d="REJECT", e="REJECT")
        calls = dict(a="ACCEPT", b="REJECT", c="REJECT", d="ACCEPT", e="UNRESOLVED")
        self.assertEqual(referee.verify(key, calls), dict(true_accept=1, true_reject=1,
                         false_accept=1, false_reject=1, unresolved=1))
        for bad in [{}, dict(calls, f="ACCEPT"), dict(calls, e="SKIP")]:
            with self.assertRaises(ValueError):
                referee.verify(key, bad)

    def test_offline_cli(self):
        def run(*args):
            return subprocess.run([sys.executable, "-m", "benchmark.referee", *args],
                                  cwd=referee.ROOT, capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as tmp:
            seed = Path(tmp) / "seed"
            seed.write_bytes(b"z" * 32)
            dest = Path(tmp) / "fresh"
            args = ["generate", "--seed-file", seed, "--out", dest]
            result = run(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            key = dest / "key.json"
            self.assertEqual(json.loads(run("score", key, key).stdout)["true_accept"], 8)
            self.assertNotEqual(run(*args).returncode, 0)
            self.assertIn("outside", run(*args[:-1], referee.ROOT).stderr)
            verdicts = Path(tmp) / "calls.json"
            verdicts.write_text('{"a":"ACCEPT","a":"REJECT"}')
            self.assertIn("duplicate ID", run("score", key, verdicts).stderr)
