"""Exercise Pages jobs against a durable in-memory API, without deployment."""
import base64
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".github/projections/canonical-contracts"))
import pages
import publish
import reports
import preview
import viewer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_viewer


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.now = datetime(2026, 12, 12, tzinfo=timezone.utc)
        self.state = {"live": {}, "pending": None}
        self.jobs = {}
        self.comments = {}
        self.closed = {}
        self.site = {"build_type": "workflow", "html_url": reports.ROOT + "/", "cname": None}
        self.record = dict(base="d"*40, sequence=3, run=100, attempt=1, sha="a"*40, artifact=30,
                           counts=[1, 0, 0], groups=[["QUAL-01"], [], []],
                           expires=(self.now+timedelta(days=14)).isoformat())

    def api(self, method, path, data=None):
        if path == pages.FILE + "?ref=" + pages.BRANCH:
            return {"type": "file", "sha": "abc", "encoding": "base64",
                    "content": base64.b64encode(json.dumps(self.state).encode())}
        if path == pages.FILE:
            self.assertEqual((method, data["branch"], data["sha"]), ("PUT", pages.BRANCH, "abc"))
            self.state = json.loads(base64.b64decode(data["content"]))
            return {}
        if path == "/pages":
            return self.site
        if path.startswith("/pulls/"):
            key = path.split("/")[-1]
            return {"number": int(key), "base": {"repo": {"id": reports.REPO_ID}},
                    "state": "closed" if key in self.closed else "open",
                    "closed_at": self.closed.get(key)}
        if path.startswith("/actions/runs/") and "/artifacts?name=" in path:
            return self.jobs.get(path, {"total_count": 1, "artifacts": [
                dict(name="ichor-pages-1", expired=False, expires_at=(self.now+timedelta(days=1)).isoformat())]})
        if path.startswith("/actions/runs/"):
            return self.jobs[path]
        if path.startswith("/issues/"):
            key = path.split("/")[2 if method != "PATCH" else 3]
            if method == "GET":
                return [self.comments[key]] if key in self.comments else []
            self.comments[key] = dict(id=int(key), body=data["body"],
                                      user=dict(login="github-actions[bot]", type="Bot", id=publish.BOT_ID))
            return {}
        self.fail(path)

    def stage(self, run, incoming=None):
        dest = Path(self.tmp.name, str(run))
        plan = pages.build(self.api, [run, 1], incoming, dest, self.now)
        self.assertIsNotNone(plan)
        self.assertTrue(pages.stage(self.api, [run, 1], plan, self.now))
        self.digest = plan["digest"]
        return dest

    def finish(self, run, deployment="success", comment="success", publish_step=None):
        steps = [] if publish_step is None else [
            dict(name="Publish aggregate", conclusion=publish_step)]
        self.jobs[f"/actions/runs/{run}/attempts/1/jobs?per_page=100"] = {
            "total_count": 2, "jobs": [
                dict(name="Deploy retained reports", status="completed", conclusion=deployment, steps=steps),
                dict(name="Refresh report links", status="completed", conclusion=comment)]}

    def test_publisher_requires_expected_repository_main_and_current_revision(self):
        event = Path(self.tmp.name, "event.json")
        repo = dict(full_name=reports.REPO, id=reports.REPO_ID, default_branch="main")
        env = dict(ICHOR_PROJECTIONS_PAGES="enabled", ICHOR_PROJECTIONS_VIEWER="public-contracts-v1",
                   GITHUB_REPOSITORY=reports.REPO, GITHUB_REF="refs/heads/main",
                   GITHUB_SHA="a"*40, GITHUB_EVENT_PATH=str(event))
        for metadata, context in [
            (dict(repo, id=reports.REPO_ID + 1), env),
            (dict(repo, default_branch="other"), env),
            (repo, dict(env, GITHUB_REF="refs/heads/other")),
            (repo, dict(env, GITHUB_REPOSITORY="other/Ichor")),
        ]:
            event.write_text(json.dumps({"repository": metadata}), encoding="utf-8")
            with self.subTest(repo=metadata, context=context), patch.dict(os.environ, context, clear=True), \
                    patch.object(publish, "client") as client:
                with self.assertRaises(ValueError):
                    pages.main("stage")
                client.assert_not_called()

        event.write_text(json.dumps({"repository": repo}), encoding="utf-8")
        for job in ("prepare", "stage", "guard"):
            with self.subTest(job=job), patch.dict(os.environ, env, clear=True), \
                    patch.object(publish, "client") as client:
                api = client.return_value
                api.return_value = {"object": {"sha": "b"*40}}
                with self.assertRaises(ValueError):
                    pages.main(job)
                api.assert_called_once_with("GET", "/git/ref/heads/main")

    def test_failed_deploy_recovery_and_expiry_retry(self):
        self.stage(11, ("9", self.record))
        self.assertFalse(self.comments)
        self.finish(11)
        pages.notify(self.api, [11, 1], self.now, self.digest)
        self.assertIn("Open interactive report", self.comments["9"]["body"])
        bad = dict(self.record, sequence=4, groups=[["QUAL-02"], [], []])
        self.stage(12, ("9", bad))
        self.finish(12, "failure", "skipped", publish_step="skipped")
        site = self.stage(13, ("10", bad))
        self.assertIn("QUAL-01", (site/"projections/pr-9/index.html").read_text())
        self.finish(13)
        self.closed["9"] = self.now.isoformat()
        self.now += timedelta(days=30)
        site = self.stage(14)
        self.assertFalse((site/"projections/pr-9").exists())
        self.finish(14, comment="failure")
        site = self.stage(15)
        pages.guard(self.api, [15, 1], {}, self.now, self.digest)
        pages.notify(self.api, [15, 1], self.now, self.digest)
        self.assertIn("Interactive report expired", self.comments["9"]["body"])
        self.assertIn("Added **1**", self.comments["9"]["body"])
        self.assertIn("Open interactive report", self.comments["10"]["body"])
        self.finish(15)
        self.stage(16)
        self.assertEqual(set(self.state["pending"]["records"]), {"10"})

    def test_reopen_after_deployed_expiry_does_not_block_comment_retry(self):
        self.stage(70, ("9", self.record))
        self.finish(70)
        self.stage(71, ("10", self.record))
        self.finish(71)
        pages.notify(self.api, [71, 1], self.now, self.digest)
        self.closed["9"] = self.now.isoformat()
        self.now += timedelta(days=30)
        expired = self.stage(72)
        pages.guard(self.api, [72, 1], {}, self.now, self.digest)
        self.assertFalse((expired / "projections/pr-9").exists())

        def partial(method, path, data=None):
            if method == "PATCH" and path == "/issues/comments/9":
                raise OSError("comment unavailable")
            return self.api(method, path, data)

        with self.assertRaisesRegex(RuntimeError, "PRs 9$"):
            pages.notify(partial, [72, 1], self.now, self.digest)
        self.finish(72, comment="failure")
        self.assertIn("Open interactive report", self.comments["9"]["body"])
        self.assertIn("Artifact expired", self.comments["10"]["body"])

        # The removal already deployed. A reopened PR needs a fresh comparison.
        self.closed.clear()
        retry = self.stage(73)
        pages.guard(self.api, [73, 1], {}, self.now, self.digest)
        pages.notify(self.api, [73, 1], self.now, self.digest)
        self.finish(73)
        self.assertFalse((retry / "projections/pr-9").exists())
        retained = "projections/pr-10/index.html"
        self.assertEqual((retry / retained).read_bytes(), (expired / retained).read_bytes())
        self.assertIn("Interactive report expired", self.comments["9"]["body"])
        self.assertIn("Added **1**", self.comments["9"]["body"])
        self.assertIn("Open interactive report", self.comments["10"]["body"])
        self.stage(74)
        self.assertEqual(set(self.state["pending"]["records"]), {"10"})

    def test_stale_update_cannot_stage_an_unrelated_expiry(self):
        self.stage(80, ("9", self.record))
        self.finish(80)
        self.stage(81, ("10", self.record))
        self.finish(81)
        self.closed["9"] = self.now.isoformat()
        self.now += timedelta(days=30)
        old = dict(self.record, sequence=2, attempt=9)
        before = json.dumps(self.state)
        self.assertFalse(pages.build(self.api, [82, 1], ("10", old),
                                     Path(self.tmp.name, "82"), self.now))
        self.assertEqual(json.dumps(self.state), before)
        current = self.stage(83)
        pages.guard(self.api, [83, 1], {}, self.now, self.digest)
        self.assertFalse((current / "projections/pr-9").exists())
        self.assertTrue((current / "projections/pr-10/index.html").exists())

    def test_ambiguous_deploy_failure_preserves_pending_inventory(self):
        self.stage(90, ("9", self.record))
        pending = json.dumps(self.state)
        for step in ("failure", "success", None):
            with self.subTest(publish_step=step):
                self.finish(90, deployment="failure", comment="skipped", publish_step=step)
                with self.assertRaisesRegex(ValueError, "Inspect"):
                    self.stage(91)
                self.assertEqual(json.dumps(self.state), pending)
                self.assertFalse(self.comments)
        self.finish(90, deployment="skipped", comment="skipped")
        self.assertEqual(pages.resolved(self.api, self.state), {})

    def test_reject_unconfirmed_or_replaced_state(self):
        self.stage(20, ("9", self.record))
        self.finish(20, "cancelled")
        with self.assertRaises(ValueError):
            self.stage(21)
        with self.assertRaises(ValueError):
            pages.notify(self.api, [20, 2], self.now, self.digest)
        self.assertFalse(self.comments)

    def test_recheck_head_and_pages_target_before_deploy(self):
        self.stage(30, ("9", self.record))
        with patch.object(publish, "identify", side_effect=publish.Skip("stale")):
            with self.assertRaises(publish.Skip):
                pages.guard(self.api, [30, 1], {"workflow_run": {}}, self.now, self.digest)
        self.site["cname"] = "other.invalid"
        with self.assertRaises(ValueError):
            pages.guard(self.api, [30, 1], {}, self.now, self.digest)

    def test_reject_malformed_and_stale_without_writing(self):
        self.stage(40, ("9", self.record))
        self.finish(40)
        original = json.dumps(self.state)
        with self.assertRaises(ValueError):
            self.stage(41, ("../9", self.record))
        with self.assertRaises(ValueError):
            self.stage(42, ("9", dict(self.record, groups=[["SECRET-00"], [], []])))
        with self.assertRaises(ValueError):
            pages.build(self.api, [44, 1], ("9", dict(self.record, sequence=4, groups=None)),
                        Path(self.tmp.name, "44"), self.now)
        self.assertFalse(pages.build(self.api, [43, 1], ("9", dict(self.record, sequence=2)),
                                     self.tmp.name, self.now))
        self.assertEqual(json.dumps(self.state), original)

    def test_original_comparison_base_bound_to_publisher(self):
        self.stage(50, ("9", self.record))
        event = {"workflow_run": {"head_sha": "a"*40, "id": 100, "run_attempt": 1}}
        with patch.object(publish, "identify", return_value=(9, {"id": 30}, (1, 0, 0), "d"*40)):
            pages.guard(self.api, [50, 1], event, self.now, self.digest)
        with patch.object(publish, "identify", return_value=(9, {"id": 30}, (1, 0, 0), "c"*40)):
            with self.assertRaises(ValueError):
                pages.guard(self.api, [50, 1], event, self.now, self.digest)

    def test_expiry_of_only_report_and_reopen_during_approval(self):
        self.stage(60, ("9", self.record))
        self.finish(60)
        self.closed["9"] = self.now.isoformat()
        self.now += timedelta(days=30)
        dest = self.stage(61)
        self.assertEqual([p.name for p in dest.iterdir()], ["index.html"])
        self.closed.clear()
        with self.assertRaises(ValueError):
            pages.guard(self.api, [61, 1], {}, self.now, self.digest)
        self.finish(61, deployment="failure", comment="skipped", publish_step="skipped")
        dest = self.stage(62)
        self.assertTrue((dest/"projections/pr-9/index.html").exists())
        self.finish(62)
        self.closed["9"] = self.now.isoformat()
        self.now += timedelta(days=30)
        self.stage(63)
        self.finish(63)
        plan = pages.build(self.api, [64, 1], None, self.tmp.name, self.now)
        self.assertFalse(pages.stage(self.api, [64, 1], plan, self.now))
        self.assertEqual(self.state, {"live": {}, "pending": None})

    def test_original_pages_switch_cannot_opt_in_to_full_payload(self):
        for job in ("prepare", "stage", "guard", "notify"):
            for env in ({}, {"ICHOR_PROJECTIONS_PAGES": "enabled"},
                        {"ICHOR_PROJECTIONS_VIEWER": "public-contracts-v1"},
                        {"ICHOR_PROJECTIONS_PAGES": "enabled", "ICHOR_PROJECTIONS_VIEWER": "off"}):
                with self.subTest(job=job, env=env), patch.dict(os.environ, env, clear=True), \
                        patch.object(publish, "client") as client:
                    with self.assertRaises(ValueError):
                        pages.main(job)
                    client.assert_not_called()

    def test_writer_rechecks_inventory_and_notification_binds_to_deployed_plan(self):
        plan = pages.build(self.api, [92, 1], ("9", self.record),
                           Path(self.tmp.name, "92"), self.now)
        self.assertEqual(self.state, {"live": {}, "pending": None})
        for changed in (dict(plan, sha="replaced"), dict(plan, digest="0"*64)):
            with self.assertRaises(ValueError):
                pages.stage(self.api, [92, 1], changed, self.now)
            self.assertIsNone(self.state["pending"])
        pages.stage(self.api, [92, 1], plan, self.now)
        self.state["pending"]["records"]["9"]["artifact"] += 1
        with self.assertRaises(ValueError):
            pages.guard(self.api, [92, 1], {}, self.now, plan["digest"])
        with self.assertRaises(ValueError):
            pages.notify(self.api, [92, 1], self.now, plan["digest"])
        self.assertFalse(self.comments)

    def test_legacy_duplicate_with_unrelated_expiry_is_recoverable(self):
        self.state["live"] = {"9": self.record, "10": self.record}
        self.state["pending"] = {"publisher": [112, 1], "key": "9", "records": {
            "9": self.record, "10": dict(self.record, groups=None)}}
        self.finish(112)
        _, state = pages.load(self.api)
        self.assertEqual(pages.resolved(self.api, state), {"9": self.record})
        self.finish(112, deployment="failure", comment="skipped", publish_step="skipped")
        self.assertEqual(pages.resolved(self.api, state), self.state["live"])
        self.state["pending"]["records"]["10"] = self.record
        with self.assertRaises(ValueError):
            pages.load(self.api)
        self.state["pending"]["records"]["10"] = dict(self.record, groups=None)
        graph = dict(self.record, merge="c"*40, graph_digest="d"*64)
        self.state["live"]["9"] = self.state["pending"]["records"]["9"] = graph
        with self.assertRaises(ValueError):
            pages.load(self.api)

    def test_expired_or_wrong_attempt_aggregate_stops_before_publish(self):
        self.state["live"] = {"9": self.record}
        self.stage(113)
        old = dict(name="ichor-pages-1", expired=False, expires_at=self.now.isoformat())
        for uploads in ([], [old], [dict(old, expired=True)], [old, old],
                        [dict(old, name="ichor-pages-2", expires_at=self.record["expires"])]):
            self.jobs["/actions/runs/113/artifacts?name=ichor-pages-1"] = dict(
                total_count=len(uploads), artifacts=uploads)
            with self.assertRaises(ValueError):
                pages.guard(self.api, [113, 1], {}, self.now, self.digest)
        self.assertFalse(self.comments)

    def test_unavailable_retained_commit_does_not_replace_state(self):
        record = dict(self.record, merge="c"*40, graph_digest="d"*64)
        self.state["live"] = {"9": record}
        before = json.dumps(self.state)
        with patch.object(preview, "ensure_commit", side_effect=OSError("unreachable")):
            with self.assertRaisesRegex(OSError, "unreachable"):
                self.stage(114, ("10", self.record))
        self.assertEqual(json.dumps(self.state), before)
        self.assertFalse(self.comments)

    def test_missing_retained_record_is_not_a_valid_update(self):
        self.state["live"] = {"9": self.record}
        self.state["pending"] = {"publisher": [12, 1], "key": "10", "records": {"10": self.record}}
        with self.assertRaises(ValueError):
            pages.load(self.api)

    @unittest.skipUnless(os.getenv("ICHOR_PROJECTIONS_BIN"), "Set the reviewed Projections binary")
    def test_legacy_pending_index_two_graphs_and_staggered_expiry(self):
        # Simulate the original index, including a pending update to an ID-only page.
        old = dict(self.record, sequence=1)
        self.state = {"live": {"8": old, "9": old}, "pending": {
            "publisher": [100, 1], "key": "9", "records": {"8": old, "9": self.record}}}
        self.finish(100)
        left, right = test_viewer.fixture()
        repo = Path(self.tmp.name, "source")
        repo.mkdir()
        git = preview.git
        def run(*args):
            return git("-C", str(repo), *args)

        def commit(snapshot):
            for doc in repo.rglob("*.md"):
                doc.write_text("", encoding="utf-8")
            for [(owner, definition)] in snapshot.values():
                path = repo / owner
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(definition + "\n", encoding="utf-8")
            run("add", "docs")
            run("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "fixture")
            return run("rev-parse", "HEAD").decode().strip()

        run("init", "-q")
        base, head = commit(left), commit(right)
        event = {"repository": dict(full_name=reports.REPO, id=reports.REPO_ID, default_branch="main"),
                 "workflow_run": dict(head_sha=head, run_number=4, id=110, run_attempt=1)}
        artifact = dict(id=31, expires_at=self.record["expires"])
        with patch.object(preview, "git", run), \
                patch.object(publish, "identify", return_value=(10, artifact, (1, 1, 1), base)):
            candidate = reports.candidate(self.api, event)
            self.assertNotIn("Airlock", json.dumps(candidate))
            first = self.stage(101, candidate)
            pages.guard(self.api, [101, 1], event, self.now, self.digest)
            pages.notify(self.api, [101, 1], self.now, self.digest)
            self.finish(101)
            self.assertNotIn("Airlock", json.dumps(self.state))
            legacy = "projections/pr-9/index.html"
            graph = "projections/pr-10/index.html"
            self.assertNotIn(b"projections-export", (first / legacy).read_bytes())
            original = viewer.embedded((first / graph).read_bytes())
            self.assertIn(b"Amber Airlock", original)
            self.assertIn(b"Old docking station", original)
            self.assertIn(b"Keep focus", original)

            second = self.stage(102, ("11", dict(candidate[1], run=111, sequence=5)))
            self.finish(102)
            self.assertEqual((first / legacy).read_bytes(), (second / legacy).read_bytes())
            self.assertEqual(viewer.embedded((second / graph).read_bytes()), original)
            self.closed.update({"8": self.now.isoformat(), "11": self.now.isoformat()})
            self.now += timedelta(days=30)
            final = self.stage(103)
            pages.guard(self.api, [103, 1], {}, self.now, self.digest)
            pages.notify(self.api, [103, 1], self.now, self.digest)
            self.finish(103)
            self.assertEqual({p.name for p in (final / "projections").iterdir()}, {"pr-9", "pr-10"})
            self.assertEqual(viewer.embedded((final / graph).read_bytes()), original)
            self.assertIn("Interactive report expired", self.comments["11"]["body"])
            self.assertIn("Open interactive report", self.comments["10"]["body"])
            self.assertIn("Artifact expired", self.comments["10"]["body"])

            # A parser change affecting only unchanged text must block a rebuild.
            before = json.dumps(self.state)
            changed = [("docs/architecture/service-contracts.md", "| SVC-UI-001 | New text |")]
            with patch.object(preview, "snapshot", side_effect=[
                    dict(side, **{"SVC-UI-001": changed}) for side in (left, right)]):
                with self.assertRaises(ValueError):
                    self.stage(104)
            self.assertEqual(json.dumps(self.state), before)
