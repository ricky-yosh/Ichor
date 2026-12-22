"""Real synthetic Git inputs, never a submitted comparison or page."""
import base64
from contextlib import chdir
import copy
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_viewer import fixture, viewer, GROUPS, MERGE, HEAD
import native
import native_viewer as renderer

REAL = "Set ICHOR_NATIVE_BIN to the reviewed Linux amd64 v0.10.0 executable"


def synthetic_history():
    """Create divergent base and head commits in a disposable directory."""
    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false",
             "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            stderr=subprocess.PIPE).decode().strip()

    def commit(rows):
        for owner in {path for [(path, _)] in rows.values()}:
            path = Path(owner)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Unrelated fixture prose\n" + "\n".join(
                text for [(name, text)] in rows.values() if name == owner) + "\n")
        git("add", ".")
        git("commit", "-qm", "Synthetic comparison")
        return git("rev-parse", "HEAD")

    git("init", "-q", "-b", "main")
    left, right = fixture()
    merge = commit(left)
    git("switch", "-qc", "topic")
    Path(left["QUAL-09"][0][0]).unlink()
    Path("unrelated.txt").write_text("Synthetic out-of-scope marker")
    head = commit(right)
    git("switch", "-q", "main")
    base = commit({**left, "QUAL-08": [(left["QUAL-09"][0][0], "| QUAL-08 | Base only |")]})
    return base, merge, head


class NativeViewerTests(unittest.TestCase):
    def test_blob_reader_has_no_runner_token_and_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, _, head = synthetic_history()
            with patch.dict(os.environ, GITHUB_TOKEN="synthetic"), \
                    patch.object(subprocess, "check_output", wraps=subprocess.check_output) as run:
                renderer.preview.compare(base, head)
                for call in run.call_args_list:
                    self.assertNotIn("GITHUB_TOKEN", call.kwargs["env"])
            path = Path("docs/architecture/extra.md")
            path.symlink_to("service-contracts.md")
            subprocess.run(["git", "add", str(path)], check=True)
            tree = subprocess.check_output(["git", "write-tree"], text=True).strip()
            with self.assertRaises(ValueError):
                renderer.preview.snapshot(tree)

    def test_local_inputs_are_merge_base_and_head_not_base_tip_or_worktree(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, merge, head = synthetic_history()
            doc = renderer.comparison(base, head)
            for side, sha, rows in zip(("before", "after"), (merge, head), fixture()):
                snap = doc[side]
                self.assertEqual(snap["provenance"]["revision"]["commit"], sha)
                self.assertEqual(snap["provenance"]["toolchain"]["projections"], renderer.VERSION)
                self.assertEqual(snap["extraction"]["entities"], viewer.extraction(sha, rows)["extraction"]["entities"])
            self.assertEqual(renderer.preview.compare(base, head)[-1], GROUPS)
            for args in [(base, merge), ("main", head)]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    renderer.comparison(*args)
            with patch.object(renderer.preview, "git", return_value=f"{base}\n{merge}\n".encode()), \
                    self.assertRaises(ValueError):
                renderer.comparison(base, head)

    def test_both_sides_must_be_publishable_without_filtering(self):
        for sides in [(0,), (1,), (0, 1)]:
            documents = fixture()
            for idx in sides:
                documents[idx]["SOUND-001"] = [
                    ("docs/architecture/tooling/sound-design/checks.md", "| SOUND-001 | Synthetic |")]
            with patch.object(renderer.preview, "git", return_value=MERGE.encode()), \
                    patch.object(renderer.preview, "snapshot", side_effect=documents), \
                    self.assertRaises(ValueError):
                renderer.comparison(MERGE, HEAD)

    def test_wrong_executable_never_runs(self):
        with patch.dict(os.environ, ICHOR_NATIVE_BIN=__file__), \
                patch.object(renderer.subprocess, "run") as run, self.assertRaises(ValueError):
            renderer.render({})
        run.assert_not_called()

    @unittest.skipUnless(os.getenv("ICHOR_NATIVE_BIN"), REAL)
    def test_real_cli_synthetic_history_full_document_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, merge, head = synthetic_history()
            doc = renderer.comparison(base, head)
            html = renderer.render(doc)
            self.assertEqual(html, renderer.render(doc))
            self.assertNotEqual(native.approval(7, base, head, html), native.approval(8, base, head, html))
            self.assertNotIn(b"Unrelated fixture prose", viewer.canonical(doc))
            self.assertIn(b'comparison', html)
            self.assertIn(b'"theme":"github"', html)
            for side in ("before", "after", "comparison"):
                other = copy.deepcopy(doc)
                if side == "comparison":
                    other[side]["extra"] = 1
                else:
                    other[side]["extraction"]["entities"][0]["data"]["definition"] = "changed unchanged entry"
                with self.subTest(side=side), self.assertRaises(ValueError):
                    renderer.verify(html, other)
            encoded = re.search(rb'"document":"([A-Za-z0-9+/=]+)"', html)[1]
            trailing = base64.b64encode(base64.b64decode(encoded) + b"extra")
            commits = f"comparing commit {merge[:12]} with commit {head[:12]}.".encode()
            for modified in (html + b"extra", html.replace(encoded, trailing),
                             html.replace(commits, b"") + commits,
                             html.replace(b"Added entity", b"Removed entity"),
                             html.replace(merge[:12].encode(), b"0" * 12)):
                with self.assertRaises(ValueError):
                    renderer.verify(modified, doc)
