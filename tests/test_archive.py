import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from benchmark import archive


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_export_contains_only_original_hunt_files(self):
        target = self.root / "Hunt v1"
        archive.export(target)

        def contents(folder):
            return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*")
                    if p.is_file()}

        files = contents(target)
        self.assertEqual(len(files), 15)
        self.assertEqual(files, contents(archive.ROOT / archive.HUNT))
        with self.assertRaisesRegex(ValueError, "must be new"):
            archive.export(target)
        self.assertEqual(files, contents(target))

    def test_destinations_in_archived_trees_are_rejected_before_writing(self):
        for folder in (*archive.CAMPAIGNS, ".git"):
            target = self.root / folder / "test"
            with self.assertRaisesRegex(ValueError, "Protected destination"):
                archive.export(target, self.root)
            self.assertFalse(target.exists())

    def test_working_copy_damage_is_detected(self):
        folder = self.root / "round 1"
        shutil.copytree(archive.ROOT / "round 1", folder)
        digest = archive.CAMPAIGNS["round 1"][1]
        for name, message in [("README.md", "Changed file"),
                              ("SHA256SUMS", "Changed manifest"),
                              ("extra.log", "Unexpected file")]:
            with self.subTest(name=name):
                path = folder / name
                before = path.read_bytes() if path.exists() else None
                path.write_bytes(b"corrupt")
                with self.assertRaisesRegex(ValueError, message):
                    archive._verify_files(folder, digest)
                if before is None:
                    path.unlink()
                else:
                    path.write_bytes(before)
        (folder / "README.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing file"):
            archive._verify_files(folder, digest)

    def test_changed_head_tree_fails_even_with_clean_working_files(self):
        with patch.object(archive, "_git", side_effect=[archive.CAMPAIGNS["round 1"][0],
                                                        "changed"]):
            with self.assertRaisesRegex(ValueError, "HEAD:round 1"):
                archive.check()

    def test_staged_changes_block_export(self):
        target = self.root / "export"
        trees = [tree for tree, _ in archive.CAMPAIGNS.values() for _ in range(2)]
        with patch.object(archive, "_git", side_effect=trees + ["round 1/README.md"]):
            with self.assertRaisesRegex(ValueError, "Staged archive changes"):
                archive.export(target)
        self.assertFalse(target.exists())
