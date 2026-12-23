"""Run after tools/build.sh, or set ICHOR_BIN_DIR to a matching CLI/server pair."""

import hashlib
import json
import os
from pathlib import Path
import select
import shlex
import subprocess
import tempfile
import time
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build")).resolve()
SCOPE = {"project_id": "p-demo"}


def texture(revision, key, pixel=b"rgb"):
    data = b"P6 1 1 255 " + pixel
    return dict(SCOPE, expected_revision=revision, idempotency_key=key, source={
        "asset_id": "paint", "path": "paint.ppm", "kind": "texture", "bytes": list(data),
        "origin": {"license": "CC0", "notice": "creator", "distribute": True,
                   "generator": "swatch", "version": "1", "seed": 41, "settings": "1x1",
                   "inputs": ["palette"], "output_digest": hashlib.sha256(data).hexdigest()},
    })


class Content(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ichor-c-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.number = 0

    def start(self, worker=None, binaries=BIN, project_id=None, workspace=None):
        self.number += 1
        self.endpoint = self.root / f"s{self.number}"
        self.client = binaries / "ichor"
        server = binaries / "ichord"
        # Launch the real authority with a test-only worker at argv[0]. This
        # supplies process failures without putting any fault mode in ichord.
        args = [worker or server, "--session", self.endpoint, "--project", self.root / "project.db"]
        if project_id:
            args += ["--project-id", project_id]
        if workspace:
            root, selections = workspace
            args += ["--asset-root", root]
            for selection in selections:
                args += ["--asset-file", selection]
        proc = subprocess.Popen(args, executable=server, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.proc = proc
        self.addCleanup(self.reap, proc)
        self.assertTrue(select.select([proc.stdout], [], [], 20)[0], "startup timeout")
        self.assertEqual(proc.stdout.readline(), b"ready\n")

    @staticmethod
    def reap(proc):
        if proc.poll() is None:
            proc.kill()
        proc.communicate(timeout=15)

    def command(self, method, args, writer="owner"):
        return [self.client, "--endpoint", self.endpoint / f"{writer}.grant",
                "--json", method, json.dumps(args, separators=(",", ":"))]

    def cli(self, method, args, *, writer="owner", error=None, discard=False):
        call = self.command(method, args, writer)
        result = subprocess.run(call, stdin=subprocess.DEVNULL, timeout=25,
                                stdout=subprocess.DEVNULL if discard else subprocess.PIPE,
                                stderr=subprocess.PIPE)
        if discard:
            self.assertEqual(result.returncode, 0, method)
            return None
        response = json.loads(result.stdout)
        self.assertEqual(response["operation"], method)
        if error:
            self.assertNotEqual(result.returncode, 0, method)
            self.assertEqual(response["error"]["data"]["code"], error)
            return None
        self.assertEqual(result.returncode, 0, response.get("error", {}))
        return response["result"]

    def receipt(self, key, **kwargs):
        return self.cli("content.receipt", dict(SCOPE, idempotency_key=key), **kwargs)

    def resolve(self, pin):
        return self.cli("content.resolve", dict(SCOPE, content_generation=pin,
                                                asset_id="paint", kind="texture"))

    def stop(self):
        self.assertTrue(self.cli("server.stop", {}))
        self.assertEqual(self.proc.wait(timeout=15), 0)

    def test_workspace_rescan(self):
        root = self.root / "art"
        root.mkdir()
        files = ["paint", "ink", "other"]
        for name in files:
            (root / f"{name}.ppm").write_bytes(b"P6 1 1 255 rgb")
        workspace = root, ["paint=paint.ppm", "ink=ink.ppm"]
        self.start(workspace=workspace)
        rights = {"license": "CC0", "notice": "artist", "distribute": True}
        for revision, name in enumerate(files):
            source = dict(asset_id=name, path=f"{name}.ppm", kind="texture",
                          bytes=list(b"P6 1 1 255 rgb"), origin=rights)
            self.cli("asset.import", dict(SCOPE, expected_revision=revision, source=source))
        ticket = self.cli("content.prepare", dict(SCOPE, expected_revision=3))
        pin = self.cli("content.publish", dict(SCOPE, attempt=ticket["attempt"]))
        update = dict(SCOPE, expected_revision=3, idempotency_key="sync")
        self.cli("asset.rescan", update, writer="b", error="capability.denied")
        self.cli("asset.rescan", dict(update, path="other.ppm"), error="validation.failed")
        (root / "paint.ppm").write_bytes(b"P6 1 1 255 red")
        (root / "ink.ppm").write_bytes(b"P6 1 1 255 x")
        (root / "other.ppm").write_bytes(b"not selected")
        self.cli("asset.rescan", update, error="texture.length")
        self.assertEqual(self.cli("content.pin", SCOPE), pin)
        self.assertEqual(self.cli("asset.inspect", dict(SCOPE, asset_id="paint"))["revision"], 1)
        (root / "ink.ppm").write_bytes(b"P6 1 1 255 new")
        changed = self.cli("asset.rescan", update)
        self.assertEqual(changed["revision"], 4)
        self.assertEqual(bytes(self.resolve(changed["content_generation"])["data"])[8:], b"red\xff")
        self.assertEqual(bytes(self.resolve(pin["content_generation"])["data"])[8:], b"rgb\xff")
        ink = self.cli("asset.inspect", dict(SCOPE, asset_id="ink"))
        self.assertEqual(ink["revision"], 4)
        self.assertEqual({k: ink["source"]["origin"][k] for k in rights}, rights)
        self.assertEqual(self.cli("asset.inspect", dict(SCOPE, asset_id="other"))["revision"], 3)

        # Save-by-rename replaces the approved file. Reopening explicitly binds
        # the replacement without publishing it until the next owner request.
        (root / "replacement").write_bytes(b"P6 1 1 255 sky")
        (root / "replacement").replace(root / "paint.ppm")
        self.assertEqual(self.cli("asset.rescan", update), changed)
        retry = dict(SCOPE, expected_revision=4, idempotency_key="refresh")
        self.cli("asset.rescan", retry, error="asset.reapprove")
        self.stop()
        self.start(workspace=workspace)
        self.assertEqual(self.cli("content.pin", SCOPE), changed)
        current = self.cli("asset.rescan", retry)
        self.assertEqual(current["revision"], 5)
        self.assertEqual(bytes(self.resolve(current["content_generation"])["data"])[8:], b"sky\xff")
        # Open descriptors still point to the original directory after a
        # rename. The registered path must match it on both Linux and macOS.
        root.rename(self.root / "moved")
        root.mkdir()
        self.cli("asset.rescan", dict(SCOPE, expected_revision=5), error="asset.reapprove")
        self.assertEqual(self.cli("content.pin", SCOPE), current)
        self.stop()

    def test_project_input_custody(self):
        self.start()
        base = {"asset_id": "base", "path": "base.ppm", "kind": "texture",
                "bytes": list(b"P6 1 1 255 abc"),
                "origin": {"license": "CC0", "notice": "source artist", "distribute": True}}
        original = self.cli("asset.import", dict(SCOPE, expected_revision=0, source=base))
        request = texture(1, "generated")
        inputs = request["source"]["origin"]["inputs"]
        inputs.append("asset:base@" + "0" * 64)
        self.cli("asset.import", request, error="asset.provenance")
        inputs[-1] = "asset:base@" + original["source_hash"]
        adopted = self.cli("asset.import", request)
        pin, = adopted["input_pins"]
        self.assertEqual((pin["revision"], pin["kind"]), (1, "texture"))
        base["bytes"] = list(b"P6 1 1 255 def")
        self.cli("asset.import", dict(SCOPE, expected_revision=2, source=base))
        self.stop()
        self.start()
        self.assertEqual(self.cli("asset.import", request), adopted)
        self.assertEqual(self.cli("asset.inspect", dict(SCOPE, asset_id="base", revision=1)), original)
        ticket = self.cli("content.prepare", dict(SCOPE, expected_revision=3, clean=True))
        published = self.cli("content.publish", dict(SCOPE, attempt=ticket["attempt"]))
        product = self.resolve(published["content_generation"])
        self.assertEqual(bytes(product["data"])[8:], b"rgb\xff")
        self.assertEqual(product["recipe"]["dependencies"], [])
        self.assertEqual(product["recipe"]["input_notices"], ["CC0 — source artist"])
        self.assertNotIn("palette", json.dumps(product))
        self.stop()

    def test_custom_project_worker_and_receipt_scope(self):
        scope = {"project_id": "artist-board"}
        task = self.root / "task"
        report = self.root / "report"
        worker = self.root / "observe"
        worker.write_text(
            "#!/bin/sh\n"
            f"/usr/bin/tee {shlex.quote(str(task))} | "
            f'{shlex.quote(str(BIN / "ichord"))} "$@" | '
            f"/usr/bin/tee {shlex.quote(str(report))}\n", encoding="utf-8")
        worker.chmod(0o700)
        self.start(worker, **scope)
        self.cli("asset.import", texture(0, "paint"), error="project.unknown")
        self.assertFalse(task.exists())
        source = dict(texture(0, "paint"), **scope)
        imported = self.cli("asset.import", source)
        self.assertEqual(json.loads(task.read_bytes())["source_id"], "paint")
        ticket = self.cli("content.prepare", dict(scope, expected_revision=1))
        self.assertEqual(json.loads(task.read_bytes())["project_id"], scope["project_id"])
        envelope = json.loads(report.read_bytes())
        self.assertEqual(envelope["project_id"], scope["project_id"])
        self.assertEqual(envelope["request_hash"], hashlib.sha256(task.read_bytes()).hexdigest())
        self.cli("content.publish", dict(SCOPE, attempt=ticket["attempt"]), error="project.unknown")
        pin = self.cli("content.publish", dict(scope, attempt=ticket["attempt"]))
        self.stop()
        self.start(**scope)
        self.receipt("paint", error="project.unknown")
        receipt = self.cli("content.receipt", dict(scope, idempotency_key="paint"))
        self.assertEqual(receipt["result"], imported)
        self.assertEqual(self.cli("asset.import", source), imported)
        self.assertEqual(self.cli("content.pin", scope), pin)
        self.stop()

    def test_recover_after_import_prepare_and_publication(self):
        self.start()
        source = texture(0, "add")
        self.cli("asset.import", source, discard=True)
        self.reap(self.proc)
        self.start()
        # A semantically identical request normalizes order and defaults.
        retry = dict(reversed(list(source.items())))
        retry["source"]["flip_y"] = False
        self.assertEqual(self.cli("asset.import", retry), self.receipt("add")["result"])
        self.cli("asset.import", texture(0, "add", b"new"), error="idempotency.reused")
        self.receipt("add", writer="b", error="outcome.unknown")
        self.cli("content.prepare", dict(SCOPE, expected_revision=1, idempotency_key="add"),
                 error="idempotency.reused")
        prepare = dict(SCOPE, expected_revision=1, idempotency_key="cook")
        self.cli("content.prepare", prepare, discard=True)
        self.reap(self.proc)
        self.start()
        ticket = self.receipt("cook")["result"]
        self.assertEqual(self.cli("content.prepare", prepare), ticket)
        self.assertEqual(self.cli("content.pin", SCOPE)["content_generation"], "cg-1")
        publish = dict(SCOPE, attempt=ticket["attempt"], idempotency_key="publish")
        self.cli("content.publish", publish, discard=True)
        self.reap(self.proc)
        self.start()
        first = self.receipt("publish")["result"]
        self.assertEqual(self.cli("content.publish", publish), first)
        self.assertEqual(self.cli("content.pin", SCOPE), first)
        gen = first["content_generation"]
        product = self.resolve(gen)
        self.assertEqual(bytes(product["data"])[8:], b"rgb\xff")
        self.assertEqual(product["product_hash"], hashlib.sha256(bytes(product["data"])).hexdigest())
        self.cli("asset.import", texture(1, "change", b"new"))
        self.assertEqual(self.cli("content.publish", publish), first)
        current = self.cli("content.pin", SCOPE)
        self.assertEqual(current["revision"], 2)
        self.assertEqual(current["products"], [])
        self.assertEqual(self.resolve(gen), product)
        self.assertEqual(self.cli("asset.import", retry)["revision"], 1)
        self.assertEqual(self.cli("asset.inspect", dict(SCOPE, asset_id="paint"))["revision"], 2)
        self.stop()

    def test_cancellation_stale_publication_and_recook(self):
        self.start()
        self.cli("asset.import", texture(0, "input"))
        pending = self.cli("content.prepare", dict(SCOPE, expected_revision=1))
        first = dict(SCOPE, attempt=pending["attempt"])
        cancel = dict(first, idempotency_key="cancel")
        cancelled = self.cli("content.cancel", cancel)
        self.cli("content.publish", first, error="content.attempt")
        second = self.cli("content.prepare", dict(SCOPE, expected_revision=1))
        self.assertEqual(self.cli("content.cancel", cancel), cancelled)
        self.cli("asset.import", texture(1, "edit", b"xyz"))
        self.cli("content.publish", dict(SCOPE, attempt=second["attempt"]), error="content.stale")
        self.assertEqual(self.cli("content.pin", SCOPE)["content_generation"], "cg-1")
        fresh = self.cli("content.prepare", dict(SCOPE, expected_revision=2, clean=True))
        result = self.cli("content.publish", dict(SCOPE, attempt=fresh["attempt"]))
        self.assertEqual(bytes(self.resolve(result["content_generation"])["data"])[8:], b"xyz\xff")
        self.stop()

    def interrupted_import(self, kill_server):
        # Pause the actual import before the worker can reply. Killing the
        # authority here must publish nothing. Killing its client must not
        # roll back a later durable commit or lose its receipt.
        gate = self.root / "continue"
        ready = self.root / "started"
        worker = self.root / "barrier"
        worker.write_text(
            "#!/bin/sh\n"
            f"echo $$ > {shlex.quote(str(ready))}\n"
            "i=0\n"
            f"while ! test -f {shlex.quote(str(gate))}; do\n"
            "  i=$((i+1)); test $i -le 300 || exit 1; /bin/sleep 0.02\n"
            "done\n"
            f'exec {shlex.quote(str(BIN / "ichord"))} "$@"\n', encoding="utf-8")
        worker.chmod(0o700)
        self.start(worker)
        request = texture(0, "pending")
        client = subprocess.Popen(self.command("asset.import", request), stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, client)
        deadline = time.monotonic() + 25
        while not ready.exists() and client.poll() is None and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(ready.exists(), f"worker did not reach the barrier, client status {client.poll()}")
        victim = self.proc if kill_server else client
        victim.kill()
        victim.wait(timeout=5)
        gate.touch()
        if kill_server:
            client.communicate(timeout=10)
            self.assertNotEqual(client.returncode, 0)
            self.start()
            self.assertEqual(self.cli("content.pin", SCOPE)["revision"], 0)
            self.receipt("pending", error="outcome.unknown")
        else:
            receipt = self.receipt("pending")
            self.assertEqual(receipt["revision"], 1)
            self.reap(self.proc)
            self.start()
            self.assertEqual(self.receipt("pending"), receipt)
        result = self.cli("asset.import", request)
        self.assertEqual(result, self.receipt("pending")["result"])
        self.assertEqual(self.cli("content.pin", SCOPE)["revision"], 1)
        self.stop()

    def test_process_loss_before_import_commit(self):
        self.interrupted_import(kill_server=True)

    def test_client_loss_during_import(self):
        self.interrupted_import(kill_server=False)

    def test_missing_dependency_is_historical_only(self):
        self.start()
        self.cli("asset.import", texture(0, "input"))
        for revision, asset, kind, dep, dep_kind in [
            (1, "stone", "material", "paint", "texture"),
            (2, "level", "scene", "stone", "material"),
        ]:
            doc = {"format": kind, "version": 1, "objects": [
                {"object_id": "root", "assets": [{"asset_id": dep, "kind": dep_kind}]}]}
            self.cli("asset.import", dict(SCOPE, expected_revision=revision, source={
                "asset_id": asset, "path": f"{asset}.json", "kind": kind,
                "bytes": list(json.dumps(doc).encode()),
                "origin": {"license": "CC0", "notice": "artist", "distribute": True},
            }))
        ticket = self.cli("content.prepare", dict(SCOPE, expected_revision=3))
        pin = self.cli("content.publish", dict(SCOPE, attempt=ticket["attempt"]))
        gen = pin["content_generation"]
        old = self.resolve(gen)
        self.cli("asset.remove", dict(SCOPE, expected_revision=3, asset_id="paint"))
        self.cli("content.prepare", dict(SCOPE, expected_revision=4), error="scan.missing")
        self.reap(self.proc)
        self.start()
        active = self.cli("content.pin", SCOPE)
        self.assertEqual(active["content_generation"], gen)
        self.assertEqual(active["products"], [])
        self.assertEqual(self.resolve(gen), old)
        self.cli("asset.import", texture(4, "restore", b"new"))
        rebuilt = self.cli("content.prepare", dict(SCOPE, expected_revision=5))
        self.assertEqual(rebuilt["reused"], [])
        self.stop()

    def test_worker_failures_leave_last_good_generation(self):
        self.start()
        self.cli("asset.import", texture(0, "before"))
        ticket = self.cli("content.prepare", dict(SCOPE, expected_revision=1))
        pin = self.cli("content.publish", dict(SCOPE, attempt=ticket["attempt"]))
        self.cli("asset.import", texture(1, "truncated", b"x"), error="texture.length")
        self.assertEqual(self.cli("content.pin", SCOPE), pin)
        self.stop()
        worker = self.root / "worker"
        marker = self.root / "pid"
        for name, fault, code in [
            ("crash", "kill -TERM $$", "worker.crashed"),
            ("malformed", "printf '{}'", "worker.malformed"),
            ("timeout", "exec /bin/sleep 30", "worker.timeout"),
        ]:
            with self.subTest(name=name):
                worker.write_text("#!/bin/sh\n"
                                  'test "$1" = --content-worker || exit 1\n'
                                  f"echo $$ > {shlex.quote(str(marker))}\n"
                                  f"/bin/cat >/dev/null\n{fault}\n", encoding="utf-8")
                worker.chmod(0o700)
                self.start(worker)
                started = time.monotonic()
                params = dict(SCOPE, expected_revision=1, idempotency_key=name, clean=True)
                self.cli("content.prepare", params, error=code)
                self.assertLess(time.monotonic() - started, 20)
                pid = int(marker.read_text())
                marker.unlink()
                with self.assertRaises(ProcessLookupError):
                    os.kill(pid, 0)
                self.assertEqual(self.cli("content.pin", SCOPE), pin)
                self.receipt(name, error="outcome.unknown")
                self.assertEqual(bytes(self.resolve(pin["content_generation"])["data"])[8:], b"rgb\xff")
                self.stop()
        self.start()
        self.assertEqual(self.cli("content.pin", SCOPE), pin)
        self.stop()


if __name__ == "__main__":
    unittest.main()
