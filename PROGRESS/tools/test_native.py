"""Exercise approval, native delivery and recovery without a GitHub write."""
from contextlib import chdir, redirect_stdout
from copy import deepcopy
from http.client import IncompleteRead
import io
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_native_viewer import REAL, synthetic_history, native
from test_projection_comment import (BOT, COMMENT, COMMENTS, MAIN, PR, SOURCE,
                                     PublisherCase, publish)
from test_viewer import GROUPS, fixture

ROOT = Path(__file__).resolve().parents[2]


class NativeTests(PublisherCase):
    def advance(self):
        # Advance the PR and the repository association to a new comparison.
        old_head, self.head = self.head, "c" * 40
        self.get[PR]["head"]["sha"] = self.head
        self.get[f"/commits/{self.head}/pulls?per_page=100"] = [self.get[PR]]
        run = dict(self.get[SOURCE], id=72, run_number=10, run_attempt=1,
                   head_sha=self.head, pull_requests=[self.get[PR]])
        self.event["workflow_run"] = run
        self.get["/actions/runs/72"] = run
        self.get[self.listing.replace(old_head, self.head)] = dict(
            total_count=1, workflow_runs=[run])
        self.html = b"second reviewed native page"
        os.environ[native.REVIEW] = native.approval(6, self.base, self.head, self.html)

    def test_second_head_changes_only_the_sticky_link_and_late_result_cannot_write(self):
        self.run_writer()
        first = deepcopy(self.event)
        original = deepcopy(self.artifacts[0])
        self.advance()
        self.run_writer()
        self.run_writer()
        self.assertIn("/artifacts/4)", self.body())
        self.assertNotIn("/artifacts/3)", self.body())
        self.assertEqual(self.writes.count(("POST", COMMENTS)), 1)
        self.assertEqual(self.writes.count(("PUT", self.route)), 1)
        self.assertEqual(len(self.artifacts), 2)
        self.assertEqual(self.artifacts[0], original)
        self.assertEqual(self.artifacts[1]["commit_oid"], self.head)
        self.event = first
        before = list(self.writes)
        with self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertEqual(self.writes, before)

    def test_head_moves_during_put_without_replacing_a_previous_head(self):
        self.run_writer()
        original = deepcopy(self.artifacts[0])
        self.advance()
        success = self.put

        def moved(data):
            self.get[PR]["head"]["sha"] = "d" * 40
            return success(data)

        self.put = moved
        with self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertEqual(self.artifacts[0], original)
        self.assertEqual(self.artifacts[1]["commit_oid"], "c" * 40)
        self.assertNotIn("Open interactive report", self.body())
        self.assertEqual(len(self.comments), 1)

    def test_cannot_overwrite_changed_content_at_the_same_head(self):
        self.run_writer()
        self.artifacts[0]["body"] = "different"
        self.run_writer()
        self.assertNotIn("Open interactive report", self.body())
        self.assertEqual(self.writes.count(("PUT", self.route)), 1)

    def test_ambiguous_artifact_identity_prevents_writes(self):
        item = self.put(dict(type="embedded_html", commit_oid=self.head, body=self.html.decode()))
        self.artifacts[:] = [item, dict(item, number=4, id=998)]
        self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.assertIn("Interactive report unavailable", self.body())

    def test_off_then_approved_retry_then_invalid_grant(self):
        with patch.dict(os.environ, {native.REVIEW: ""}):
            self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.run_writer()
        self.assertIn("[Open interactive report](https://github.com/ricky-yosh/Ichor/pull/6/artifacts/3)",
                      self.body())
        self.assertIn("Added **1** · Modified **1** · Removed **1**", self.body())
        self.assertIn("Files changed", self.body())
        self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS), ("PATCH", COMMENT),
                                      ("PUT", self.route), ("PATCH", COMMENT)])
        with patch.dict(os.environ, {native.REVIEW: native.approval(6, self.base, "c"*40, self.html)}):
            self.run_writer()
        self.assertEqual(len(self.comments), 1)
        self.assertNotIn("Open interactive report", self.body())
        self.assertIn("needs disclosure approval", self.body())

    def test_require_original_links_even_when_association_suffices_for_counts(self):
        for run in [self.event["workflow_run"], self.get[SOURCE]]:
            with patch.dict(run, pull_requests=[]):
                self.run_writer()
                self.assertIn("Original comparison base unconfirmed", self.body())
                self.assertIn("Modified **1**", self.body())
            with patch.dict(run["pull_requests"][0]["base"], sha="d"*40), self.assertRaises(publish.Skip):
                self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])

    def test_approval_cannot_move_across_pr_base_head_or_bytes(self):
        for pr, base, head, html in [(7, self.base, self.head, self.html),
                                     (6, "e"*40, self.head, self.html),
                                     (6, self.base, "c"*40, self.html),
                                     (6, self.base, self.head, self.html + b"altered")]:
            with self.subTest(pr=pr, base=base, head=head), patch.dict(
                    os.environ, {native.REVIEW: native.approval(pr, base, head, html)}):
                self.run_writer()
                self.assertNotIn("Open interactive report", self.body())
        self.assertNotIn(("PUT", self.route), self.writes)

    def test_pending_sound_and_renderer_failure_preserve_verified_counts(self):
        left, right = fixture()
        left["SOUND-001"] = right["SOUND-001"] = [
            ("docs/architecture/tooling/sound-design/checks.md", "| SOUND-001 | Synthetic |")]
        with patch.object(native.preview, "compare", return_value=(self.base, self.head, left, right, GROUPS)), \
                patch.object(native.native_viewer, "render") as render:
            self.run_writer(real=True)
            render.assert_not_called()
        with patch.object(native.preview, "compare", return_value=(self.base, self.head, *fixture(), GROUPS)), \
                patch.object(native.native_viewer, "render", side_effect=FileNotFoundError()):
            self.run_writer(real=True)
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.assertIn("Interactive report unavailable", self.body())
        self.assertIn("Modified **1**", self.body())
        self.assertNotIn("Open interactive report", self.body())

    def test_denied_interrupted_and_malformed_responses_leave_no_native_link(self):
        success = self.put
        for change in [dict(number=True), dict(commit_oid="f"*40), dict(creator=dict(id=1)),
                       dict(updated_by_actor=dict(id=17)), dict(name="other"), dict(type="generic"),
                       dict(body="changed"), PermissionError(), IncompleteRead(b"")]:
            def respond(data):
                if isinstance(change, Exception):
                    raise change
                return dict(success(data), **change)
            self.put = respond
            self.artifacts.clear()
            before = self.writes.count(("PUT", self.route))
            with self.subTest(change=change):
                self.run_writer()
                self.assertIn("Interactive report unavailable", self.body())
                self.assertNotIn("Open interactive report", self.body())
                self.assertEqual(self.writes.count(("PUT", self.route)), before + 1)
        self.assertEqual(self.writes.count(("POST", COMMENTS)), 1)

    def test_previous_owner_and_readback_must_match(self):
        real = native.lookup
        def replaced(api, route, name, selection):
            item = real(api, route, name, selection)
            if selection == "current":
                return dict(item, commit_oid=None)
            return item
        with patch.object(native, "lookup", side_effect=replaced):
            self.run_writer()
        self.assertNotIn("Open interactive report", self.body())
        self.artifacts[0]["creator"] = dict(id=17, login="other")
        self.run_writer()
        self.assertNotIn("Open interactive report", self.body())
        self.assertEqual(self.writes.count(("PUT", self.route)), 1)

    def test_ambiguous_comment_creation_is_not_retried_as_a_failed_delivery(self):
        real = self.api
        def interrupted(method, path, data=None):
            if method == "POST":
                self.writes.append((method, path))
                raise IncompleteRead(b"")
            return real(method, path, data)
        with patch.object(self, "api", side_effect=interrupted), self.assertRaises(IncompleteRead):
            self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])

    def test_recover_after_put_but_before_comment_without_another_version(self):
        real = self.api
        def interrupted(method, path, data=None):
            if method == "PATCH" and "Open interactive report" in data["body"]:
                raise PermissionError()
            return real(method, path, data)
        with patch.object(self, "api", side_effect=interrupted), self.assertRaises(PermissionError):
            self.run_writer()
        self.assertIn("Waiting for GitHub", self.body())
        self.run_writer()
        self.assertIn("Open interactive report", self.body())
        self.assertEqual(self.writes, [("POST", COMMENTS), ("PUT", self.route), ("PATCH", COMMENT)])

    def test_stale_before_and_during_delivery(self):
        newer = dict(self.get[SOURCE], id=75, run_number=10, run_attempt=1)
        with patch.dict(self.get[self.listing], total_count=2, workflow_runs=[self.get[SOURCE], newer]), \
                self.assertRaises(publish.Superseded):
            self.run_writer()
        self.comments.append(dict(user=BOT,
                                  id=42, body=publish.MARKER + "\n<!-- ichor-run:10/1 -->"))
        with self.assertRaises(publish.Superseded):
            self.run_writer()
        self.assertFalse(self.writes)
        self.comments.clear()
        success = self.put
        def moved(data):
            self.get[PR]["head"]["sha"] = "d"*40
            return success(data)
        self.put = moved
        with self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS), ("PUT", self.route)])
        self.assertNotIn("Open interactive report", self.body())

    def test_base_moving_after_pending_stops_upload(self):
        real = self.api
        def moved(method, path, data=None):
            result = real(method, path, data)
            if method == "POST":
                self.get[MAIN]["object"]["sha"] = "d"*40
            return result
        with patch.object(self, "api", side_effect=moved), self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])

    @unittest.skipUnless(os.getenv("ICHOR_NATIVE_BIN"), REAL)
    def test_real_offline_approval_render_and_mocked_delivery(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, _, head = synthetic_history()
            self.setup_run(base, head)
            local = self.tmp / "review"
            with redirect_stdout(io.StringIO()) as grant, patch.dict(os.environ):
                os.environ.pop("GITHUB_ACTIONS", None)
                native.review(6, base, head, local)
            self.html = (local / "report.html").read_bytes()
            os.environ[native.REVIEW] = grant.getvalue().strip()
            self.run_writer(real=True)
            self.run_writer(real=True)
            self.assertEqual(self.writes, [("POST", COMMENTS), ("PUT", self.route), ("PATCH", COMMENT)])
            self.assertEqual(self.artifacts[0]["commit_oid"], head)
            self.assertIn("Open interactive report", self.body())
            self.assertFalse(Path("report.html").exists())


class WorkflowTests(unittest.TestCase):
    def test_native_only_workflows_and_pins(self):
        producer = (ROOT / publish.WORKFLOW).read_text()
        writer = (ROOT / publish.PUBLISHER).read_text()
        self.assertNotIn(": write", producer)
        self.assertIn("contents: read", producer)
        self.assertIn('--definition-revision "$BASE_SHA" --trust --json', producer)
        self.assertNotIn("--html", producer)
        self.assertIn("GITHUB_STEP_SUMMARY", producer)
        self.assertIn("/v0.5.0/gh-projections-linux-amd64", producer)
        self.assertIn("10a70abe6e93da11cfcf962b85ef47d0c66a97b707838c57f0158e4fc46dd6c1", producer)
        self.assertEqual(writer.count(": write"), 1)
        self.assertIn("pull-requests: write", writer)
        self.assertIn("ref: ${{ github.sha }}", writer)
        self.assertIn("fetch-depth: 0", writer)
        self.assertIn("queue: max", writer)
        self.assertFalse((ROOT / ".github/workflows/contract-projection-pages.yml").exists())
        for workflow in (producer, writer):
            for legacy in ("pull_request_target:", "upload-artifact", "download-artifact", "deploy-pages",
                           "upload-pages", "pages: write", "contents: write", "retention-days:", "schedule:"):
                self.assertNotIn(legacy, workflow)
            self.assertIn("persist-credentials: false", workflow)
            for action in re.findall(r"uses: (\S+)", workflow):
                self.assertRegex(action, r"^actions/checkout@[0-9a-f]{40}$")
        self.assertIn(native.native_viewer.BINARY, writer)
        self.assertIn(f"/v{native.native_viewer.VERSION}/gh-projections-linux-amd64", writer)
        files = [f".github/projections/canonical-contracts/{s}.py"
                 for s in ("native", "native_viewer", "preview", "publish", "viewer")]
        files.append("PROGRESS/tools/contract_definitions.py")
        self.assertEqual((ROOT / ".github/projections/native.sha256").read_text().splitlines(),
                         [f"{native.digest((ROOT / f).read_bytes())}  {f}" for f in files])
