"""Synthetic workflow_run, read-only renderer and an in-memory GitHub API."""
from contextlib import chdir, redirect_stdout
from copy import deepcopy
from http.client import IncompleteRead
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_native_viewer import REAL, synthetic_history, native
from native import REPO, REPO_ID, PUBLISHER, publish, native_viewer

ROOT = Path(__file__).resolve().parents[2]
BOT = dict(login="github-actions[bot]", type="Bot", id=publish.BOT_ID)
ZIP = "/actions/runs/70/artifacts?per_page=100"
ROUTE = "/pulls/6/artifacts/ichor.canonical-contracts"
COMMENTS = "/issues/6/comments"
START = "2026-12-13T12:00:00Z"


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.page = self.tmp / "report.html"
        self.enterContext(patch.dict(os.environ))
        self.setup_run("a" * 40, "b" * 40)
        self.html = b"<!doctype html>synthetic approved page"
        self.page.write_bytes(self.html)
        os.environ[native.REVIEW] = native.approval(6, "a" * 40, "b" * 40, self.html)
        os.environ["NATIVE_RECEIPT"] = native.receipt(native.source(self.api, self.event), self.html)

    def setup_run(self, base, head):
        repo = dict(id=REPO_ID, default_branch="main", full_name=REPO)
        pr = dict(number=6, state="open", head=dict(repo=repo, sha=head, ref="feature"),
                  base=dict(repo=repo, sha=base, ref="main"))
        run = dict(id=70, run_attempt=2, run_number=9, workflow_id=71, path=publish.WORKFLOW,
                   repository=repo, head_repository=repo, head_sha=head, head_branch="feature",
                   event="pull_request", conclusion="success", status="completed",
                   run_started_at=START, pull_requests=[pr])
        self.event = deepcopy(dict(repository=repo, action="completed", workflow_run=run))
        self.listing = ("/actions/workflows/contract-projection.yml/runs"
                        f"?event=pull_request&head_sha={head}&per_page=100")
        self.get = {
            "/actions/workflows/contract-projection.yml": dict(id=71, path=publish.WORKFLOW),
            "/actions/runs/70": deepcopy(run),
            "/actions/runs/81": dict(id=81, run_attempt=1, path=PUBLISHER, event="workflow_run",
                                     repository=repo, head_sha=base, head_branch="main", status="in_progress"),
            ZIP: dict(total_count=1, artifacts=[dict(
                id=80, name="ichor-canonical-contracts-v1-pr6-try2-a1-m1-r1",
                expired=False, created_at=START, size_in_bytes=3000)]),
            self.listing: dict(total_count=1, workflow_runs=[deepcopy(run)]),
            f"/commits/{head}/pulls?per_page=100": [deepcopy(pr)],
            "/git/ref/heads/main": dict(object=dict(sha=base)),
            "/pulls/6": deepcopy(pr),
            f"{COMMENTS}?per_page=100&page=1": [],
        }
        self.comments = self.get[f"{COMMENTS}?per_page=100&page=1"]
        self.put = lambda data: dict(data, name=native.NAME, creator=BOT, id=987, number=3)
        self.writes = []
        os.environ.update(GITHUB_REPOSITORY=REPO, GITHUB_REPOSITORY_ID=str(REPO_ID),
                          GITHUB_REF="refs/heads/main", GITHUB_SHA=base, GITHUB_WORKFLOW_SHA=base,
                          GITHUB_EVENT_NAME="workflow_run", GITHUB_RUN_ID="81", GITHUB_RUN_ATTEMPT="1",
                          GITHUB_WORKFLOW_REF=f"{REPO}/{PUBLISHER}@refs/heads/main",
                          GITHUB_EVENT_PATH=str(self.tmp / "event.json"),
                          GITHUB_OUTPUT=str(self.tmp / "outputs"))

    def api(self, method, path, data=None):
        if method == "GET":
            self.assertIn(path, self.get)
            return deepcopy(self.get[path])
        self.writes.append((method, path))
        if method == "PUT":
            self.assertEqual(path, ROUTE)
            self.assertEqual(data, dict(type="embedded_html", body=self.html.decode(),
                                        commit_oid=self.event["workflow_run"]["head_sha"]))
            return self.put(data)
        self.assertEqual((method, path), ("PATCH", "/issues/comments/42") if self.comments
                         else ("POST", COMMENTS))
        self.comments[:] = [dict(user=BOT, id=42, body=data["body"])]

    def run_writer(self):
        Path(os.environ["GITHUB_EVENT_PATH"]).write_text(json.dumps(self.event))
        with patch.object(publish, "client", return_value=self.api), redirect_stdout(io.StringIO()), \
                patch.object(sys, "argv", ["native.py", "publish", str(self.page)]):
            native.main()

    def test_off_and_one_sticky_upgrade_retry_and_pages_refresh(self):
        with patch.dict(os.environ, {native.REVIEW: ""}):
            self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.assertNotIn(publish.NATIVE, self.comments[0]["body"])
        self.run_writer()
        self.run_writer()
        self.assertEqual(self.writes[1:], [("PUT", ROUTE), ("PATCH", "/issues/comments/42")])
        body = self.comments[0]["body"]
        self.assertIn(f"[Open interactive report](https://github.com/{REPO}/pull/6/artifacts/3)", body)
        self.assertIn("/pull/6/files", body)
        self.assertIn("/actions/runs/70/artifacts/80", body)
        self.assertNotIn("synthetic approved page", body)
        live = body.split(publish.NATIVE)[0] + publish.FOOTER + "[Open interactive report](https://example.invalid/)"
        publish.sticky(self.api, 6, live)
        self.assertEqual(self.comments[0]["body"].count("[Open interactive report]"), 1)
        self.assertIn("[Pages fallback](https://example.invalid/)", self.comments[0]["body"])
        refresh = body.split(publish.NATIVE)[0] + publish.FOOTER + "Interactive report expired"
        publish.sticky(self.api, 6, refresh)
        self.assertIn(publish.NATIVE, self.comments[0]["body"])
        self.assertTrue(self.comments[0]["body"].endswith("Interactive report expired"))

    def test_stale_or_ambiguous_source_cannot_publish(self):
        for target, changes in [
            (self.event["workflow_run"], dict(head_repository={"id": 22})),
            (self.event["workflow_run"], dict(event="push")),
            (self.get["/actions/runs/70"], dict(run_attempt=3)),
            (self.get["/actions/runs/70"], dict(workflow_id=0)),
            (self.get["/actions/runs/81"], dict(run_attempt=2)),
            (self.get["/actions/runs/81"], dict(path=publish.WORKFLOW)),
            (self.get["/pulls/6"], dict(state="closed")),
            (self.get["/pulls/6"]["head"], dict(sha="c" * 40)),
            (self.get[ZIP], dict(total_count=2)),
            (self.get[self.listing], dict(total_count=2)),
            (self.get[self.listing]["workflow_runs"][0], dict(run_number=10)),
            (self.get[self.listing]["workflow_runs"][0], dict(head_repository=None)),
        ]:
            with self.subTest(changes=changes), patch.dict(target, changes), self.assertRaises(publish.Skip):
                self.run_writer()
        runs = self.get[self.listing]["workflow_runs"]
        runs.append(dict(runs[0], id=75, run_attempt=1, run_number=10))
        self.get[self.listing]["total_count"] = 2
        with self.assertRaises(native.Superseded):
            self.run_writer()
        self.assertFalse(self.writes)

    def test_newer_counts_prevent_native_mutation(self):
        self.comments.append(dict(user=BOT, id=42, body=publish.MARKER + "\nNew" + publish.version(10, 1)))
        self.run_writer()
        self.assertFalse(self.writes)

    def test_newer_run_on_another_branch_at_same_commit_does_not_block(self):
        other = deepcopy(self.get["/pulls/6"])
        other["number"] = 9
        other["head"]["ref"] = "independent"
        sha = other["head"]["sha"]
        self.get[f"/commits/{sha}/pulls?per_page=100"].append(other)
        listing = self.get[self.listing]
        listing["workflow_runs"].append(dict(
            listing["workflow_runs"][0], id=75, run_number=10, run_attempt=1,
            head_branch="independent", pull_requests=[other]))
        listing["total_count"] = 2
        self.run_writer()
        self.assertEqual(self.writes, [("PUT", ROUTE), ("POST", COMMENTS)])

    def test_superseded_preparation_cannot_post_zip_when_newer_comment_is_missing(self):
        # The workflow runs publish.py without a receipt after a skipped render.
        # A newer run may have stored the artifact but died before commenting.
        self.page.unlink()
        Path(os.environ["GITHUB_EVENT_PATH"]).write_text(json.dumps(self.event))
        listing = self.get[self.listing]
        newer = dict(listing["workflow_runs"][0], id=75, run_number=10, run_attempt=1)
        for target, changes in [
            (listing, dict(total_count=2, workflow_runs=listing["workflow_runs"] + [newer])),
            (self.get["/actions/runs/81"], dict(run_attempt=2)),
        ]:
            with self.subTest(changes=changes), patch.dict(target, changes), \
                    patch.dict(os.environ, NATIVE_RECEIPT=""), patch.object(publish, "client", return_value=self.api):
                with self.assertRaises(native.Superseded):
                    native.prepare(self.api, self.event, self.page)
                self.assertFalse(self.page.exists())
                self.assertFalse(Path(os.environ["GITHUB_OUTPUT"]).exists())
                with self.assertRaises(native.Superseded):
                    publish.main()
        self.assertFalse(self.writes)

    def test_unapproved_bytes_never_reach_the_actions_handoff(self):
        self.page.unlink()
        with patch.object(native_viewer, "comparison", return_value={}), \
                patch.object(native_viewer, "render", return_value=self.html + b"changed"), \
                self.assertRaises(ValueError):
            native.prepare(self.api, self.event, self.page)
        self.assertFalse(self.page.exists())
        self.assertFalse(Path(os.environ["GITHUB_OUTPUT"]).exists())
        self.assertFalse(self.writes)

    def test_require_original_and_current_base_even_when_zip_is_eligible(self):
        for target, changes in [
            (self.event["workflow_run"], dict(pull_requests=[])),
            (self.get["/actions/runs/70"], dict(pull_requests=[])),
            (self.get["/pulls/6"]["base"], dict(sha="d" * 40)),
            (self.get["/actions/runs/70"]["pull_requests"][0]["base"], dict(sha="d" * 40)),
            (self.get["/git/ref/heads/main"]["object"], dict(sha="d" * 40)),
        ]:
            with self.subTest(changes=changes), patch.dict(target, changes):
                self.run_writer()
                self.assertNotIn(publish.NATIVE, self.comments[0]["body"])
        self.assertEqual(self.writes, [("POST", COMMENTS)])

    def test_guard_malformed_publisher_and_cross_repository(self):
        for field in ("GITHUB_REPOSITORY", "GITHUB_REPOSITORY_ID", "GITHUB_REF", "GITHUB_WORKFLOW_REF",
                      "GITHUB_WORKFLOW_SHA", "GITHUB_EVENT_NAME", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
            with self.subTest(field=field), patch.dict(os.environ, {field: "invalid"}), \
                    self.assertRaises(publish.Skip):
                self.run_writer()
        self.assertFalse(self.writes)

    def test_mismatched_review_or_cross_attempt_handoff_cannot_write_html(self):
        wrong = native.approval(6, "a" * 40, "b" * 40, b"different")
        for values in [{native.REVIEW: wrong}, {"NATIVE_RECEIPT": "0" * 64}]:
            with patch.dict(os.environ, values):
                self.run_writer()
        with patch.dict(os.environ, GITHUB_RUN_ATTEMPT="2"), patch.dict(
                self.get["/actions/runs/81"], run_attempt=2):
            self.run_writer()
        self.page.write_bytes(self.html + b"changed")
        self.run_writer()
        self.page.unlink()
        self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.assertNotIn(publish.NATIVE, self.comments[0]["body"])

    def test_no_link_for_denial_interruption_or_malformed_response(self):
        success = self.put
        for change in [dict(number=True), dict(commit_oid="f" * 40), dict(creator=dict(id=1)),
                       dict(name="other"), dict(type="generic"), dict(body="changed"),
                       PermissionError(), IncompleteRead(b"")]:
            def respond(data):
                if isinstance(change, Exception):
                    raise change
                return dict(success(data), **change)
            self.put = respond
            with self.subTest(change=change):
                self.run_writer()
                self.assertNotIn(publish.NATIVE, self.comments[0]["body"])
        self.assertEqual(self.writes.count(("POST", COMMENTS)), 1)
        self.assertEqual(self.writes.count(("PUT", ROUTE)), 8)

    def test_pr_moves_during_write_no_stale_comment(self):
        success = self.put

        def moved(data):
            self.get["/pulls/6"]["head"]["sha"] = "c" * 40
            return success(data)
        self.put = moved
        with self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertEqual(self.writes, [("PUT", ROUTE)])

    def test_workflow_permissions_pins_and_no_pr_handoff(self):
        workflow = (ROOT / PUBLISHER).read_text()
        render, writer = workflow.split("\n  publish:\n")
        self.assertNotIn(": write", render)
        self.assertEqual(writer.count(": write"), 1)
        self.assertIn("pull-requests: write", writer)
        self.assertIn("artifact-ids: ${{ needs.native.outputs.handoff }}", writer)
        self.assertNotIn("workflow_run.id", writer)
        self.assertNotIn("pull_request_target:", workflow)
        self.assertNotIn("githubnext/projections/comment", workflow)
        for action in re.findall(r"uses: (\S+)", workflow):
            self.assertRegex(action, r"^actions/[\w-]+@[0-9a-f]{40}$")
        self.assertIn(native_viewer.BINARY, render)
        self.assertIn(f"/v{native_viewer.VERSION}/gh-projections-linux-amd64", render)
        files = [f".github/projections/canonical-contracts/{s}.py" for s in ("native", "native_viewer")]
        self.assertEqual((ROOT / ".github/projections/native.sha256").read_text().splitlines(),
                         [f"{native.digest((ROOT / f).read_bytes())}  {f}" for f in files])

    @unittest.skipUnless(os.getenv("ICHOR_NATIVE_BIN"), REAL)
    def test_offline_review_to_actual_render_to_mocked_put(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, _, head = synthetic_history()
            self.setup_run(base, head)
            local = self.tmp / "review"
            with redirect_stdout(io.StringIO()) as receipt, patch.dict(os.environ):
                os.environ.pop("GITHUB_ACTIONS", None)
                native.review(6, base, head, local)
            self.html = (local / "report.html").read_bytes()
            self.page.unlink()
            os.environ[native.REVIEW] = receipt.getvalue().strip()
            native.prepare(self.api, self.event, self.page)
            self.assertEqual(self.page.read_bytes(), self.html)
            os.environ["NATIVE_RECEIPT"] = (self.tmp / "outputs").read_text().strip().split("=")[1]
            self.run_writer()
            self.assertEqual(self.writes, [("PUT", ROUTE), ("POST", COMMENTS)])
