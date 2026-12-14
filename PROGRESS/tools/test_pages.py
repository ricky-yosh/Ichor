"""Offline public-view controls. Never contact GitHub."""
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/projections/canonical-contracts"))
import preview


class PublicViewTests(unittest.TestCase):
    def test_only_changed_ids(self):
        both = {"SECRET-111": ["private unchanged definition"]}
        before = dict(both, **{"AG-DEBUG-001": ["removed text"], "QUAL-01": ["old"]})
        after = dict(both, **{"SUPPORT-001": ["<script>"], "QUAL-01": ["new"]})
        with patch.object(preview, "snapshot", side_effect=[before, after]), \
                patch.object(preview, "git", return_value=b"a" * 40):
            groups = preview.compare("a"*40, "b"*40, (1, 1, 1))
        self.assertEqual(groups, [["SUPPORT-001"], ["QUAL-01"], ["AG-DEBUG-001"]])
        page = preview.render(groups)
        for forbidden in ("SECRET", "private", "removed text", "<script", "https://"):
            self.assertNotIn(forbidden, page)

    def test_invalid_fields(self):
        for key in ("SUPPORT-1234", "QUAL-01\n", "SECRET-123", "QUAL-01<script>", 5):
            with self.assertRaises(ValueError):
                preview.render([[key], [], []])
        with self.assertRaises(ValueError):
            preview.render([["QUAL-01"], [], ["QUAL-01"]])

    def test_real_git_objects_and_rejected_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(*args):
                return subprocess.check_output(["git", "-C", directory, *args])

            def commit():
                run("add", ".")
                run("-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "commit", "-qm", "fixture")
                return run("rev-parse", "HEAD").decode().strip()

            run("init", "-q")
            doc = Path(directory, "docs/architecture/test.md")
            doc.parent.mkdir(parents=True)
            doc.write_text("- QUAL-01 old\n")
            before = commit()
            doc.write_text("- QUAL-01 updated\n")
            after = commit()
            doc.with_name("link.md").symlink_to(doc)
            bad = commit()
            real = preview.git
            with patch.object(preview, "git", lambda *args: real("-C", directory, *args)):
                self.assertEqual(preview.compare(before, after, (0, 1, 0)),
                                 [[], ["QUAL-01"], []])
                with self.assertRaises(ValueError):
                    preview.compare(before, after, (0, 0, 0))
                with self.assertRaises(ValueError):
                    preview.snapshot(bad)
