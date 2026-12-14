"""Offline simulation of the workflow-run publisher's GitHub API calls."""

import importlib.util
from pathlib import Path
import unittest

SCRIPT = (Path(__file__).resolve().parents[2]
          / ".github/projections/canonical-contracts/publish.py")
SPEC = importlib.util.spec_from_file_location("publish", SCRIPT)
publisher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publisher)

REPO = "ricky-yosh/Ichor"
RUN = "/actions/runs/70"
COMMENTS = "/issues/6/comments"
STARTED = "2026-12-13T12:00:00Z"


class ProjectionCommentTests(unittest.TestCase):
    def setUp(self):
        repo = {"id": 1, "default_branch": "main"}
        head = {"repo": repo, "sha": "a" * 40, "ref": "player-ui"}
        pr = {"number": 6, "state": "open", "head": head,
              "base": {"repo": repo, "ref": "main"}}
        run = {
            "id": 70, "run_attempt": 2, "head_sha": head["sha"],
            "head_branch": head["ref"], "workflow_id": 71, "repository": repo,
            "head_repository": repo, "event": "pull_request", "status": "completed",
            "conclusion": "success", "pull_requests": [], "run_started_at": STARTED,
        }
        self.event = {"workflow_run": run, "repository": repo}
        self.artifact = {"id": 80, "name": "ichor-canonical-contracts-v1-pr6-try2-a0-m1-r0",
                         "expired": False, "size_in_bytes": 3000, "created_at": STARTED}
        self.artifacts = {"total_count": 1, "artifacts": [self.artifact]}
        self.comments = []
        self.responses = {
            "/actions/workflows/contract-projection.yml": {"id": 71, "path": publisher.WORKFLOW},
            RUN: dict(run),
            f"{RUN}/artifacts?per_page=100": self.artifacts,
            f"/commits/{head['sha']}/pulls?per_page=100": [pr],
            f"{COMMENTS}?per_page=100&page=1": self.comments,
            "/pulls/6": pr,
        }
        self.writes = []

    def api(self, method, path, data=None):
        if method == "GET":
            return self.responses[path]
        self.writes.append((method, path, data))

    def publish(self):
        return publisher.publish(self.api, REPO, self.event)

    def assert_skips(self, reason):
        with self.assertRaisesRegex(publisher.Skip, reason):
            self.publish()
        self.assertEqual(self.writes, [])

    def test_create_for_pr6_and_ignore_copied_marker(self):
        self.comments.append({"id": 9, "body": publisher.MARKER + "\nCopied",
                              "user": {"id": 13, "login": "user", "type": "User"}})
        self.assertEqual(self.publish(), "Created the bot comment.")
        [(method, path, data)] = self.writes
        self.assertEqual((method, path), ("POST", COMMENTS))
        self.assertIn("Added **0** · Modified **1** · Removed **0**", data["body"])
        self.assertIn("[Files changed](https://github.com/ricky-yosh/Ichor/pull/6/files)", data["body"])
        self.assertIn("/actions/runs/70/artifacts/80", data["body"])
        self.assertNotIn("Open interactive report", data["body"])

    def test_update_to_zero_and_skip_an_identical_retry(self):
        self.artifact["name"] = "ichor-canonical-contracts-v1-pr6-try2-a0-m0-r0"
        bot_comment = {
            "id": 9, "body": publisher.MARKER + "\nEarlier report",
            "user": {"id": publisher.BOT_ID, "login": "github-actions[bot]", "type": "Bot"},
        }
        self.comments.append(bot_comment)
        self.assertEqual(self.publish(), "Updated the bot comment.")
        [(method, path, data)] = self.writes
        self.assertEqual((method, path), ("PATCH", "/issues/comments/9"))
        self.assertIn("No canonical contract changes.", data["body"])
        bot_comment["body"] = data["body"]
        self.writes.clear()
        self.assertEqual(self.publish(), "Already current.")
        self.assertEqual(self.writes, [])

    def test_skip_report_from_earlier_attempt_or_old_base(self):
        for name in ("ichor-canonical-contracts-v1-pr6-try1-a0-m1-r0",
                     "ichor-canonical-contracts", "ichor-canonical-contracts-v1-pr6-try2-a0-m1-r0\n"):
            with self.subTest(name=name):
                self.artifact["name"] = name
                self.assert_skips("Missing or ambiguous report")

    def test_skip_report_uploaded_before_this_attempt(self):
        self.artifact["created_at"] = "2026-12-13T11:59:59Z"
        self.assert_skips("Unavailable or oversized report")

    def test_skip_fork_run(self):
        self.event["workflow_run"]["head_repository"] = {"id": 99}
        self.assert_skips("Ineligible source run")

    def test_skip_ambiguous_association(self):
        pr = self.responses["/pulls/6"]
        self.responses[f"/commits/{pr['head']['sha']}/pulls?per_page=100"].append(
            dict(pr, number=12)
        )
        self.assert_skips("Missing or ambiguous pull request")

    def test_skip_inconsistent_linked_pull_request(self):
        pr = self.responses["/pulls/6"]
        self.event["workflow_run"]["pull_requests"] = [dict(pr, base=dict(pr["base"], ref="other"))]
        self.assert_skips("Missing or ambiguous pull request")

    def test_pages_needs_original_base_even_when_artifact_can_use_commit_association(self):
        self.event["workflow_run"]["run_number"] = self.responses[RUN]["run_number"] = 10
        self.assertEqual(publisher.identify(self.api, self.event)[0], 6)
        with self.assertRaisesRegex(publisher.Skip, "original comparison base"):
            publisher.identify(self.api, self.event, for_pages=True)
        pr = self.responses["/pulls/6"]
        linked = dict(pr, base=dict(pr["base"], sha="c" * 40))
        self.responses[RUN]["pull_requests"] = [linked]
        self.assertEqual(publisher.identify(self.api, self.event, for_pages=True)[3], "c" * 40)
        self.event["workflow_run"]["pull_requests"] = [dict(pr, base=dict(pr["base"], sha="d" * 40))]
        self.assertEqual(publisher.identify(self.api, self.event)[0], 6)
        with self.assertRaisesRegex(publisher.Skip, "Original comparison base changed"):
            publisher.identify(self.api, self.event, for_pages=True)
        self.assertEqual(self.writes, [])

    def test_closed_pr_cannot_be_backfilled_after_pruning(self):
        run = self.event["workflow_run"]
        pr = self.responses["/pulls/6"]
        linked = dict(pr, base=dict(pr["base"], sha="c" * 40))
        run.update(run_number=10, pull_requests=[linked])
        self.responses[RUN] = dict(run)
        self.responses["/pulls/6"] = dict(pr, state="closed")
        with self.assertRaisesRegex(publisher.Skip, "closed, retargeted or stale"):
            publisher.identify(self.api, self.event, for_pages=True)
        self.assertEqual(self.writes, [])

    def test_skip_stale_head(self):
        pr = self.responses["/pulls/6"]
        self.responses["/pulls/6"] = dict(pr, head=dict(pr["head"], sha="b" * 40))
        self.assert_skips("closed, retargeted or stale")

    def test_skip_superseded_run_attempt(self):
        self.responses[RUN]["run_attempt"] = 3
        self.assert_skips("association is no longer current")


class OrderTests(unittest.TestCase):
    def test_newer_counts_and_last_published_link_survive(self):
        old = publisher.MARKER + "\nNew counts" + publisher.version(4, 1)
        comment = {"id": 4, "body": old, "user": {"id": publisher.BOT_ID,
                   "login": "github-actions[bot]", "type": "Bot"}}

        def api(method, path, data=None):
            if method == "GET":
                return [comment]
            comment["body"] = data["body"]

        older = publisher.MARKER + "\nOld" + publisher.version(3, 2)
        publisher.sticky(api, 1, older, lambda: True)
        self.assertEqual(comment["body"], old)
        publisher.sticky(api, 1, older + publisher.FOOTER + "Page")
        self.assertEqual(comment["body"], old + publisher.FOOTER + "Page")
        latest = publisher.MARKER + "\nLatest" + publisher.version(5, 1)
        publisher.sticky(api, 1, latest, lambda: True)
        self.assertEqual(comment["body"], latest + publisher.FOOTER + "Page")


if __name__ == "__main__":
    unittest.main()
