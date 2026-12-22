"""Local workflow_run and GitHub API fixtures. No repository credentials needed."""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_native_viewer import native
from test_viewer import fixture, GROUPS
from native import REPO, REPO_ID, publish

BOT = dict(login="github-actions[bot]", type="Bot", id=publish.BOT_ID)
COMMENTS = "/issues/6/comments"
COMMENT = "/issues/comments/42"
ARTIFACTS = "/pulls/6/artifacts"
SOURCE = "/actions/runs/70"
PUBLISHER = "/actions/runs/81"
PR = "/pulls/6"
MAIN = "/git/ref/heads/main"


class PublisherCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ))
        self.setup_run("a" * 40, "b" * 40)
        self.html = b"<!doctype html>synthetic approved page"
        os.environ[native.REVIEW] = native.approval(6, self.base, self.head, self.html)

    def setup_run(self, base, head):
        self.base, self.head = base, head
        repo = dict(id=REPO_ID, default_branch="main", full_name=REPO)
        pr = dict(number=6, state="open", head=dict(repo=repo, sha=head, ref="feature"),
                  base=dict(repo=repo, sha=base, ref="main"))
        run = dict(id=70, run_attempt=2, run_number=9, workflow_id=71, path=publish.WORKFLOW,
                   repository=repo, head_repository=repo, head_sha=head, head_branch="feature",
                   event="pull_request", conclusion="success", status="completed",
                   run_started_at="2026-12-13T12:00:00Z", pull_requests=[pr])
        self.event = deepcopy(dict(repository=repo, action="completed", workflow_run=run))
        self.listing = ("/actions/workflows/contract-projection.yml/runs"
                        f"?event=pull_request&head_sha={head}&per_page=100")
        self.association = f"/commits/{head}/pulls?per_page=100"
        self.comments = []
        self.get = {
            "/actions/workflows/contract-projection.yml": dict(id=71, path=publish.WORKFLOW),
            SOURCE: deepcopy(run),
            PUBLISHER: dict(id=81, run_attempt=1, path=publish.PUBLISHER, event="workflow_run",
                            repository=repo, head_sha=base, head_branch="main", status="in_progress"),
            self.listing: dict(total_count=1, workflow_runs=[deepcopy(run)]),
            self.association: [deepcopy(pr)],
            MAIN: dict(object=dict(sha=base)),
            PR: deepcopy(pr),
            f"{COMMENTS}?per_page=100&page=1": self.comments,
        }
        self.artifacts = []
        self.writes = []
        self.put = lambda data: dict(data, name=native.artifact_name(self.head), creator=BOT,
                                     id=987 + len(self.artifacts), number=3 + len(self.artifacts))
        os.environ.update(GITHUB_REPOSITORY=REPO, GITHUB_REPOSITORY_ID=str(REPO_ID),
                          GITHUB_REF="refs/heads/main", GITHUB_SHA=base, GITHUB_WORKFLOW_SHA=base,
                          GITHUB_EVENT_NAME="workflow_run", GITHUB_RUN_ID="81", GITHUB_RUN_ATTEMPT="1",
                          GITHUB_WORKFLOW_REF=f"{REPO}/{publish.PUBLISHER}@refs/heads/main",
                          GITHUB_EVENT_PATH=str(self.tmp / "event.json"))

    @property
    def route(self):
        return f"{ARTIFACTS}/ichor.canonical-contracts.{self.head}"

    def api(self, method, path, data=None):
        if method == "GET":
            if path.startswith(ARTIFACTS + "?"):
                index = int(path.rsplit("=", 1)[1]) - 1
                self.assertIn(path, [f"{ARTIFACTS}?commit_oid={s}&per_page=1&page={index+1}"
                                     for s in ("current", "all")])
                items = self.artifacts
                if "commit_oid=current" in path:
                    items = [a for a in items if a.get("commit_oid") in (None, self.get[PR]["head"]["sha"])]
                return deepcopy(items[index:index+1])
            self.assertIn(path, self.get)
            return deepcopy(self.get[path])
        self.writes.append((method, path))
        if method == "PUT":
            self.assertEqual(path, self.route)
            self.assertEqual(data, dict(type="embedded_html", body=self.html.decode(), commit_oid=self.head))
            result = self.put(data)
            self.artifacts[:] = [a for a in self.artifacts if a["name"] != result["name"]]
            self.artifacts.append(result)
            return result
        self.assertIn((method, path), [("PATCH", COMMENT), ("POST", COMMENTS)])
        self.assertNotIn("github.io", data["body"])
        self.assertNotIn(f"/actions/runs/70/artifacts", data["body"])
        comment = dict(user=BOT, id=42, body=data["body"])
        if method == "PATCH":
            old, = [x for x in self.comments if x["id"] == 42]
            old.update(comment)
        else:
            self.comments.append(comment)

    def run_writer(self, *, real=False):
        Path(os.environ["GITHUB_EVENT_PATH"]).write_text(json.dumps(self.event))
        with patch.object(publish, "client", return_value=self.api), redirect_stdout(io.StringIO()), \
                patch.object(sys, "argv", ["native.py", "publish"]):
            if real:
                return native.main()
            snapshots = (self.base, self.head, *fixture(), GROUPS)
            with patch.object(native.preview, "compare", return_value=snapshots), \
                    patch.object(native.native_viewer, "render", return_value=self.html):
                return native.main()

    def body(self):
        return self.comments[-1]["body"]


class CommentTests(PublisherCase):
    def setUp(self):
        super().setUp()
        os.environ[native.REVIEW] = ""

    def test_off_counts_diff_and_retry_ignore_copied_marker(self):
        copied = dict(user=dict(id=13, login="reader", type="User"),
                      id=2, body=publish.MARKER + "\nCopied")
        self.comments.append(copied)
        self.run_writer()
        self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])
        self.assertEqual(self.comments[0], copied)
        self.assertIn("Added **1** · Modified **1** · Removed **1**", self.body())
        self.assertIn("docs/architecture/", self.body())
        self.assertIn("[Files changed](https://github.com/ricky-yosh/Ichor/pull/6/files)", self.body())
        self.assertIn("Native delivery is off", self.body())
        self.assertNotIn("Open interactive report", self.body())

    def test_checking_failure_then_success_replace_old_links_in_place(self):
        old = publish.MARKER + "\nold link\n<!-- ichor-run:8/3 -->"
        self.comments.append(dict(id=42, body=old, user=BOT))
        for status, conclusion, label in [("in_progress", None, "Checking this revision"),
                                          ("completed", "failure", "did not succeed"),
                                          ("completed", "success", "delivery is off")]:
            self.event["action"] = status
            for run in (self.event["workflow_run"], self.get[SOURCE]):
                run.update(status=status, conclusion=conclusion)
            self.run_writer()
            self.assertIn(label, self.body())
            self.assertNotIn("old link", self.body())
            self.assertNotIn("Open interactive report", self.body())
        self.assertEqual(self.writes, [("PATCH", COMMENT)] * 3)

    def test_no_changes_and_unreadable_history_distinguish_zero_from_unknown(self):
        with patch.object(native.preview, "compare", return_value=(None, None, {}, {}, [[], [], []])):
            self.run_writer(real=True)
        self.assertIn("Added **0** · Modified **0** · Removed **0**", self.body())
        self.assertIn("No canonical contract changes", self.body())
        with patch.object(native.preview, "compare", side_effect=ValueError("private text")):
            self.run_writer(real=True)
        self.assertIn("Unable to verify", self.body())
        self.assertNotIn("private text", self.body())
        self.assertNotIn("Added **", self.body())
        self.assertNotIn("Open interactive report", self.body())

    def test_skip_fork_closed_retargeted_and_stale_attempts(self):
        for target, changes in [
            (self.event["workflow_run"], dict(head_repository=dict(id=99))),
            (self.event["repository"], dict(id=99)),
            (self.get[PR], dict(state="closed")),
            (self.get[PR]["base"], dict(ref="release")),
            (self.get[PR]["head"], dict(sha="c"*40)),
            (self.get[PR]["base"], dict(sha="c"*40)),
            (self.get[MAIN]["object"], dict(sha="c"*40)),
            (self.get[SOURCE], dict(run_attempt=3)),
            (self.get[SOURCE], dict(status="in_progress")),
            (self.get[SOURCE], dict(path=".github/workflows/unrelated.yml")),
            (self.get[PUBLISHER], dict(run_attempt=2)),
            (self.get[self.listing], dict(total_count=2)),
        ]:
            with self.subTest(changes=changes), patch.dict(target, changes), self.assertRaises(publish.Skip):
                self.run_writer()
        self.assertFalse(self.writes)

    def test_require_unique_pr_but_distinguish_branches_at_the_same_commit(self):
        other = dict(self.get[PR], number=7)
        self.get[self.association].append(other)
        with self.assertRaises(publish.Skip):
            self.run_writer()
        other["head"] = dict(other["head"], ref="another")
        self.get[self.listing]["workflow_runs"].append(dict(
            self.get[SOURCE], id=75, run_number=10, head_branch="another", pull_requests=[other]))
        self.get[self.listing]["total_count"] = 2
        self.run_writer()
        self.assertEqual(self.writes, [("POST", COMMENTS)])

    def test_bad_publisher_context_and_duplicate_bot_comments(self):
        for field in ("GITHUB_REPOSITORY", "GITHUB_REPOSITORY_ID", "GITHUB_REF", "GITHUB_WORKFLOW_REF",
                      "GITHUB_WORKFLOW_SHA", "GITHUB_EVENT_NAME", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
            with self.subTest(field=field), patch.dict(os.environ, {field: "invalid"}), \
                    self.assertRaises(publish.Skip):
                self.run_writer()
        self.comments.extend(dict(id=i, user=BOT, body=publish.MARKER + "\n") for i in (1, 2))
        with self.assertRaises(publish.Skip):
            self.run_writer()
        self.assertFalse(self.writes)


if __name__ == "__main__":
    unittest.main()
