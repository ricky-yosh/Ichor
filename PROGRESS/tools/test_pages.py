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
            _, _, _, groups = preview.compare("a"*40, "b"*40, (1, 1, 1))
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
                self.assertEqual(preview.compare(before, after, (0, 1, 0))[3],
                                 [[], ["QUAL-01"], []])
                with self.assertRaises(ValueError):
                    preview.compare(before, after, (0, 0, 0))
                with self.assertRaises(ValueError):
                    preview.snapshot(bad)


from datetime import datetime, timedelta, timezone
import reports


class RetentionTests(unittest.TestCase):
    now = datetime(2026, 12, 10, tzinfo=timezone.utc)

    def setUp(self):
        self.one = dict(base="d"*40, sha="a"*40, run=9, sequence=5, attempt=1, artifact=3,
                        expires=(self.now + timedelta(days=14)).isoformat(),
                        counts=[1, 0, 0], groups=[["QUAL-01"], [], []])
        self.two = dict(self.one, sha="b"*40, groups=[["QUAL-02"], [], []])
        self.closed = {}

    def api(self, method, path):
        key = path.split("/")[-1]
        return {"number": int(key), "base": {"repo": {"id": reports.REPO_ID}},
                "state": "closed" if key in self.closed else "open",
                "closed_at": self.closed.get(key)}

    def test_coexist_stale_rejection_and_expiry(self):
        initial = reports.plan(self.api, {"9": self.one}, self.now, ("10", self.two))
        older = dict(self.one, sequence=4, attempt=7)
        self.assertEqual(reports.plan(self.api, initial, self.now, ("9", older)), initial)
        bad = dict(self.one, sequence=6, groups=[["<img>"], [], []])
        with self.assertRaises(ValueError):
            reports.plan(self.api, initial, self.now, ("9", bad))
        self.closed["9"] = self.now.isoformat()
        end = self.now + timedelta(days=30)
        self.assertEqual(reports.plan(self.api, initial, end-timedelta(seconds=1)), initial)
        expired = reports.plan(self.api, initial, end)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            reports.build(root/"both", initial)
            reports.build(root/"pruned", expired)
            first = "projections/pr-9/index.html"
            second = "projections/pr-10/index.html"
            self.assertIn("QUAL-01", (root/"both"/first).read_text())
            self.assertFalse((root/"pruned"/first).exists())
            self.assertEqual((root/"both"/second).read_bytes(), (root/"pruned"/second).read_bytes())
        live = reports.comment("9", self.one, self.now)
        self.assertIn("[Open interactive report](https://ricky-yosh.github.io/Ichor/projections/pr-9/)", live)
        self.assertIn("/artifacts/3", live)
        gone = reports.comment("9", expired["9"], end)
        for body in (live, gone):
            self.assertEqual(body.count("[Files changed](https://github.com/ricky-yosh/Ichor/pull/9/files)"), 1)
        self.assertIn("Interactive report expired", gone)
        self.assertIn("Added **1**", gone)
        self.assertNotIn("/artifacts/", gone)
        self.assertNotIn("github.io", gone)
        self.closed.clear()
        self.assertEqual(reports.plan(self.api, initial, end), initial)
