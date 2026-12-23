"""Exercise SUPPORT-001/002 against a release ichord and the ordinary CLI."""

import hashlib
import json
import os
from pathlib import Path
import select
import signal
import stat
import subprocess
import tempfile
import time
import unittest


BIN = Path(os.getenv("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build")).resolve()
SCOPE = {"project_id": "p-demo", "scene_id": "scene-main"}
PRIVATE = "private-marker"


def rename(revision, key):
    return dict(SCOPE, target="project", content_generation="cg-1",
                expected_revision=revision, idempotency_key=f"{PRIVATE}-{key}",
                commands=[{"op": "entity.rename", "object": {"object_id": "root"},
                           "name": f"{PRIVATE}-door-{key}"}])


class LocalReports(unittest.TestCase):
    def setUp(self):
        # Resolve the macOS /tmp symlink and keep the Unix socket path short.
        work = tempfile.TemporaryDirectory(dir="/tmp", prefix="ichor-diag-")
        self.addCleanup(work.cleanup)
        self.base = Path(work.name).resolve()
        self.project = self.base / "project.db"
        self.logs = self.base / PRIVATE
        self.logs.mkdir(mode=0o700)

    def start(self, session, *, record=True, locale="C"):
        self.session = self.base / session
        args = [BIN / "ichord", "--session", self.session, "--project", self.project]
        if record:
            args.extend(["--diagnostics", self.logs])
        self.env = dict(os.environ, LC_ALL=locale)
        self.server = subprocess.Popen(args, env=self.env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 15)[0], "startup timeout")
        self.assertTrue(self.server.stdout.readline() == b"ready\n", "release server failed to start")

    def reap(self, process):
        if process.poll() is None:
            process.kill()
        stdout, stderr = process.communicate(timeout=10)
        self.assertTrue(PRIVATE.encode() not in stdout + stderr, "private data in server output")

    def stop(self):
        self.assertIs(self.call("server.stop"), True)
        self.assertEqual(self.server.wait(timeout=10), 0)

    def command(self, actor, method, params, *, text=False):
        return [BIN / "ichor", "--endpoint", self.session / f"{actor}.grant",
                "--text" if text else "--json", method, json.dumps(params)]

    def call(self, method, params=None, *, actor="owner", error=None, out=None, text=False):
        command = self.command(actor, method, params or {}, text=text)
        if out is not None:
            command.extend(["--out", out])
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=15, env=self.env)
        self.assertEqual(result.returncode == 0, error is None, f"{actor} {method} exit")
        if text:
            return result.stdout
        reply = json.loads(result.stdout)
        self.assertEqual(reply["operation"], method)
        if error:
            self.assertNotIn("result", reply)
            self.assertEqual(reply["error"]["data"]["code"], error)
            return
        return reply["result"]

    def retained(self):
        files = list(self.logs.iterdir())
        self.assertEqual(len(files), 1)
        path = files[0]
        self.assertEqual(path.lstat().st_mode, stat.S_IFREG | 0o600)
        data = path.read_bytes()
        self.assertLessEqual(len(data), 16_384)
        self.assertTrue(PRIVATE.encode() not in data, "private data in retained log")
        lines = data.splitlines()
        self.assertLessEqual(len(lines), 48)
        for line in lines:
            self.assertEqual(set(json.loads(line)), {
                "schema", "component", "build", "number", "operation", "phase", "outcome", "code", "started"
            })
        return path

    def test_unwritable_reports_leave_project_results_intact(self):
        self.start("unwritable")
        self.call("edit.apply", rename(0, "first"))
        original = self.retained()
        before = original.read_bytes()
        # Occupy the exclusive staging path. This fails even under a privileged CI runner.
        pending = original.with_suffix(".jsonl.pending")
        pending.mkdir(mode=0o700)
        applied = self.call("edit.apply", rename(1, "second"))
        self.call("edit.apply", rename(1, "conflict"), error="conflict.stale_revision")
        report = self.call("diagnostics.report")["text"]
        self.assertIn("Coverage incomplete | local storage unavailable", report)
        self.assertIn("edit.apply | dispatch | failed | conflict.stale_revision", report)
        self.assertNotIn(PRIVATE, report)
        self.assertEqual(original.read_bytes(), before)
        self.stop()
        self.start("reopened", record=False)
        self.assertEqual(self.call("edit.apply", rename(1, "second")), applied)
        self.assertEqual(self.call("session.snapshot", SCOPE)["revision"], 2)
        self.stop()

    def test_review_save_restart_and_revocation(self):
        self.start("initial")
        self.call("edit.apply", rename(0, "ok"))
        self.call("edit.apply", rename(0, "stale"), error="conflict.stale_revision")
        path = self.retained()
        before = path.read_bytes(), self.project.read_bytes()
        report = self.call("diagnostics.report")
        digest = hashlib.sha256((BIN / "ichord").read_bytes()).hexdigest()
        self.assertEqual(report["text"].partition("\n")[0], f"Ichor backend SHA-256 {digest}")
        frozen = report["text"].encode()
        key = {"reference": report["reference"]}
        self.assertIn(b"edit.apply | dispatch | failed | conflict.stale_revision\n", frozen)
        self.assertNotIn(report["reference"].encode(), frozen)
        self.assertEqual(before, (path.read_bytes(), self.project.read_bytes()))

        # Real dependency discovery fails after the reviewed snapshot was frozen.
        document = {"format": "material", "version": 1, "objects": [
            {"object_id": f"{PRIVATE}-source", "assets": []}]}
        source = {"asset_id": f"{PRIVATE}-material", "path": f"art/{PRIVATE}.raw",
                  "kind": "material", "bytes": list(json.dumps(document).encode()),
                  "origin": {"license": "CC0", "notice": f"{PRIVATE}-author", "distribute": True}}
        self.call("asset.import", {"project_id": "p-demo", "expected_revision": 0, "source": source})
        ticket = self.call("content.prepare", {"project_id": "p-demo", "expected_revision": 1})
        published = self.call("content.publish", {"project_id": "p-demo", "attempt": ticket["attempt"]})
        product = dict(project_id="p-demo", asset_id=source["asset_id"], kind="material",
                       content_generation=published["content_generation"])
        original_product = self.call("content.resolve", product)
        document["objects"][0]["assets"].append({"asset_id": f"{PRIVATE}-missing", "kind": "texture"})
        source["bytes"] = list(json.dumps(document).encode())
        self.call("asset.import", {"project_id": "p-demo", "expected_revision": 1, "source": source})
        self.call("content.prepare", {"project_id": "p-demo", "expected_revision": 2}, error="scan.missing")
        pin = self.call("content.pin", {"project_id": "p-demo"})
        self.assertEqual(pin["content_generation"], published["content_generation"])
        self.assertEqual(self.call("content.resolve", product), original_product)
        latest = self.call("diagnostics.report")
        self.assertIn("content.prepare | dependency_scan | failed | scan.missing", latest["text"])
        self.assertTrue(PRIVATE not in latest["text"], "private data in preview")
        self.retained()
        self.assertEqual(self.call("diagnostics.get", key), report)
        self.assertEqual(self.call("diagnostics.get", key, text=True), frozen)
        destination = self.base / "reviewed.txt"
        self.call("diagnostics.get", key, out=destination)
        self.assertEqual(destination.lstat().st_mode, stat.S_IFREG | 0o600)
        self.assertEqual(destination.read_bytes(), frozen)
        self.call("diagnostics.get", key, out=destination, error="cli.output_unavailable")
        self.assertEqual(destination.read_bytes(), frozen)
        self.assertTrue(self.call("diagnostics.revoke", key)["revoked"])
        refused = self.base / "revoked.txt"
        self.call("diagnostics.get", key, error="diagnostics.expired", out=refused)
        self.assertFalse(refused.exists())
        self.stop()

        self.start("restarted", locale="ja_JP.UTF-8")
        self.call("diagnostics.get", {"reference": latest["reference"]}, error="diagnostics.expired")
        original = self.call("diagnostics.report", {"previous": True})
        self.assertEqual(original["text"], latest["text"].replace("current run", "previous run"))
        self.assertIn("build 0.1.0 |", original["text"])
        self.assertTrue(PRIVATE not in original["text"], "private data after restart")
        self.stop()

    def test_non_owner_cannot_claim_or_export_reports(self):
        for session, record in [("memory", False), ("disk", True)]:
            self.start(session, record=record)
            for actor in ["agent", "viewer", "a", "b"]:
                self.call("diagnostics.report", actor=actor, error="capability.denied")
            self.call("edit.apply", rename(99, session), actor="a", error="conflict.stale_revision")
            self.assertEqual(list(self.logs.iterdir()), [])
            self.call("edit.apply", rename(99, session), error="conflict.stale_revision")
            report = self.call("diagnostics.report")
            self.assertIn("operation 1\nedit.apply | dispatch | failed | conflict.stale_revision", report["text"])
            key = {"reference": report["reference"]}
            denied = self.base / "denied.txt"
            for actor in ["agent", "viewer", "a", "b"]:
                self.call("diagnostics.get", key, actor=actor, error="capability.denied", out=denied)
                self.call("diagnostics.revoke", key, actor=actor, error="capability.denied")
            self.assertFalse(denied.exists())
            self.assertEqual(self.call("diagnostics.get", key), report)
            self.stop()
            self.assertEqual(bool(list(self.logs.iterdir())), record)

    def test_kill_during_terminal_write(self):
        self.start("before")
        self.call("edit.apply", rename(99, "failure"), error="conflict.stale_revision")
        log = self.retained()
        pending = log.with_suffix(".jsonl.pending")
        # Look for both the durably published start and a later staging file.
        # Retry only completed calls if the OS ran the server ahead of us.
        for attempt in range(10):
            child = subprocess.Popen(self.command("owner", "edit.apply", rename(99, attempt)),
                                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.addCleanup(self.reap, child)
            deadline = time.monotonic() + 10
            while child.poll() is None and time.monotonic() < deadline:
                if pending.exists() and b'"outcome":"unknown"' in log.read_bytes() and pending.exists():
                    self.server.kill()
                    self.server.wait(timeout=10)
                    break
            child.wait(timeout=10)
            if self.server.poll() is not None:
                break
            self.assertEqual(child.returncode, 3)
        self.assertEqual(self.server.poll(), -signal.SIGKILL, "missed staging window")
        self.assertTrue(pending.is_file(), "kill missed the terminal write")
        self.assertIn(b'"outcome":"unknown"', log.read_bytes())
        self.start("after")
        previous = self.call("diagnostics.report", {"previous": True})["text"]
        self.assertIn("operation 1\nedit.apply | dispatch | failed | conflict.stale_revision", previous)
        self.assertIn("edit.apply | dispatch | unknown\n", previous)
        self.assertIn("Coverage incomplete", previous)
        self.assertFalse(pending.exists())
        self.retained()
        self.stop()


if __name__ == "__main__":
    unittest.main()
