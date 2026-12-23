"""Exercise the release server, CLI, installer and packaged game in clean directories."""

import base64
import hashlib
import json
from pathlib import Path
import platform
import select
import shutil
import subprocess
import tempfile
import unittest


BUILD = Path(__file__).resolve().parents[2] / "build"
PROJECT = {"project_id": "p-demo"}
SCENE = {**PROJECT, "scene_id": "scene-main", "target": "project"}
HOSTS = {
    ("Darwin", "arm64"): ("macos-arm64-dev", "ichor.mac.local.1"),
    ("Linux", "x86_64"): ("linux-x86_64-dev", "ichor.linux.local.1"),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LocalDelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ichor-export-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.source = self.base / "source"
        self.packages = self.base / "packages"
        self.home = self.base / "player"

    def start(self, name):
        self.session = self.base / name
        self.server = subprocess.Popen([
            BUILD / "ichord", "--session", self.session, "--project", self.base / "project.json",
            "--trusted-source", self.source, "--export-root", self.packages,
        ], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.reap, self.server)
        self.assertTrue(select.select([self.server.stdout], [], [], 20)[0], "startup timeout")
        if self.server.stdout.readline() != b"ready\n":
            self.fail(f"server exited before startup with status {self.server.wait(timeout=10)}")

    def reap(self, child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=10)

    def rpc(self, method, params, *, status=0, error=None, writer="owner"):
        result = subprocess.run([
            BUILD / "ichor", "--endpoint", self.session / f"{writer}.grant",
            "--json", method, json.dumps(params),
        ], stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
        self.assertEqual(result.returncode, status, f"{method} {result.stdout[:500]}")
        doc = json.loads(result.stdout)
        self.assertEqual((doc["operation"], doc["jsonrpc"], doc["id"]), (method, "2.0", 1))
        if error:
            self.assertEqual(doc["error"]["data"]["code"], error)
            self.assertNotIn("result", doc)
            return
        return doc["result"]

    def installer(self, *args, error=None):
        result = subprocess.run([BUILD / "ichor-install", *args], stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
        if error:
            failure = json.loads(result.stderr)
            self.assertEqual(failure["code"], error)
            self.assertFalse(result.stdout)
            return failure
        return json.loads(result.stdout)

    def build(self, project, key, name):
        doc = {"format": "scene", "version": 2, "objects": [{"object_id": key}]}
        source = {"asset_id": "scene-main", "kind": "scene", "path": "main.scene",
                  "bytes": list(json.dumps(doc).encode()),
                  "origin": {"license": "CC0", "notice": f"Fixture {key}", "distribute": True}}
        revision = self.rpc("content.pin", PROJECT)["revision"]
        self.rpc("asset.import", {**PROJECT, "source": source, "expected_revision": revision})
        attempt = self.rpc("content.prepare", {**PROJECT, "expected_revision": revision + 1, "clean": True})
        pin = self.rpc("content.publish", {**PROJECT, "attempt": attempt["attempt"]})
        code = {**PROJECT, "expected_revision": project["project_revision"],
                "content_generation": pin["content_generation"]}
        build = self.rpc("code.build", {**code, "profile": "release", "source_digest": project["source_digest"],
                                        "idempotency_key": f"build-{name}"})
        self.rpc("code.restart", {**code, "build_digest": build["build_digest"],
                                  "idempotency_key": f"restart-{name}"})
        scene = self.rpc("session.snapshot", SCENE)
        self.assertEqual(scene["content_generation"], pin["content_generation"])
        return {**PROJECT, "revision": scene["revision"], "build_digest": build["build_digest"],
                "content_generation": pin["content_generation"], "project_snapshot": pin["project_snapshot"],
                "roots": ["scene-main", "paint"], "current_only": True, "idempotency_key": name}

    def prepare(self, inputs):
        running = self.rpc("export.prepare", inputs)
        self.assertEqual((running["status"], running["package_hash"]), ("running", ""))
        return {"job_id": running["job_id"]}

    def publish(self, job):
        published = self.rpc("export.publish", job)
        self.assertEqual((published["status"], published["freshness"]), ("succeeded", "current"))
        digest = published["package_hash"]
        package = self.packages / digest
        manifest = package / "manifest.json"
        self.assertEqual(sha256(manifest), digest)
        self.assertEqual(json.loads(manifest.read_bytes()), published["manifest"])
        names = {"game", "NOTICE.txt", "scenes.json", "content.json"}
        self.assertEqual({p.name for p in package.iterdir()}, names | {"manifest.json"})
        self.assertEqual({e["name"] for e in published["manifest"]["entries"]}, names)
        for entry in published["manifest"]["entries"]:
            path = package / entry["name"]
            self.assertEqual((sha256(path), path.stat().st_size), (entry["hash"], entry["bytes"]))
        artifact = published["artifact"]
        self.assertEqual(artifact["hash"], "sha256:" + digest)
        download = self.rpc("artifact.get", {"artifact_id": artifact["id"], "expected_hash": artifact["hash"]})
        self.assertEqual(base64.b64decode(download["data_base64"], validate=True), manifest.read_bytes())
        self.assertEqual(self.installer("verify", package, digest), published["manifest"])
        return digest

    def launch(self, installed, x):
        path = Path(installed["path"])
        result = subprocess.run([path / "game"], cwd=path, stdin=subprocess.DEVNULL,
                                capture_output=True, check=True, timeout=10)
        self.assertEqual(json.loads(result.stdout), {"tick": 1, "x": x, "y": 0, "action": 1})

    def link_victory(self):
        rights = dict(license="CC0", attribution="Test chime", reviewer="owner", modify=True, distribute=True)
        source = dict(id="chime", revision=1, rights=rights, notes=[dict(id="win", start=0, length=4, pitch=69)])
        self.rpc("audio.save", dict(source=source, expected_revision=0, expected_generation=0, idempotency_key="chime"))
        self.rpc("audio.cook", dict(id="chime", expected_revision=1, expected_generation=0, idempotency_key="cook"))
        self.rpc("audio.bind", dict(id="chime", expected_revision=1, expected_generation=1,
                                    event="victory", expected_binding_revision=0, idempotency_key="bind"))
        self.rpc("audio.link", dict(PROJECT, event="victory", expected_binding_revision=1, idempotency_key="link",
                                    expected_content_revision=self.rpc("content.pin", PROJECT)["revision"]))

    def check_requirements(self, digest):
        # Keep the actual payload bytes and vary only the independently trusted
        # manifest. A legacy package must still install under its original hash.
        package = shutil.copytree(self.packages / digest, self.base / "compatible")
        path = package / "manifest.json"
        manifest = json.loads(path.read_bytes())
        target, local_format = HOSTS[platform.system(), platform.machine()]
        self.assertEqual((manifest["build"]["target"], manifest["format"]), (target, local_format))
        self.assertEqual(json.loads((package / "content.json").read_bytes())["target"], target)
        for product in manifest["products"]:
            self.assertEqual(product["recipe"]["environment"]["target"], target)

        # Unmarked installations retain their existing slots. A different
        # release needs proof of lineage, even with an identical project ID.
        legacy = dict(manifest)
        self.assertRegex(legacy.pop("project_lineage"), r"^[0-9a-f]{64}$")
        path.write_bytes(json.dumps(legacy, separators=(",", ":")).encode())
        anonymous = sha256(path)
        archive = self.base / "legacy"
        existing = self.installer("install", archive, package, anonymous)
        self.assertNotIn("project_lineage", existing["save"])
        self.assertEqual(self.installer("install", archive, package, anonymous), existing)
        self.installer("install", archive, self.packages / digest, digest, error="save.incompatible")
        del legacy["requirements"]
        path.write_bytes(json.dumps(legacy, separators=(",", ":")).encode())
        self.installer("install", archive, package, sha256(path), error="save.incompatible")
        self.assertEqual(self.installer("status", archive), existing)

        spec = manifest.pop("requirements")
        self.assertEqual(spec["schema"], 1)
        self.assertTrue({target, "frame.write", "play.batch", "render.offscreen",
                         "content.scene", "content.texture"}.issubset(spec["required"]))
        self.assertEqual(spec["optional"], [])
        path.write_bytes(json.dumps(manifest, separators=(",", ":")).encode())
        old = sha256(path)
        root = self.base / "compatibility"
        prior = self.installer("install", root, package, old)
        self.assertEqual(sha256(Path(prior["path"]) / "manifest.json"), old)
        self.assertEqual(prior["negotiation"]["selected"], spec["required"])

        # A trusted hash cannot authorize a foreign format or executable target.
        # Also check a copied installation before the game can touch its save.
        foreign, foreign_format = next(pair for pair in HOSTS.values() if pair[0] != target)
        path.write_bytes(json.dumps(dict(manifest, format=foreign_format), separators=(",", ":")).encode())
        self.installer("verify", package, sha256(path), error="export.build")
        other = dict(manifest, build=dict(manifest["build"], target=foreign))
        path.write_bytes(json.dumps(other, separators=(",", ":")).encode())
        wrong = sha256(path)
        self.installer("install", root, package, wrong, error="export.build")
        self.assertEqual(self.installer("status", root), prior)
        shutil.copytree(package, root / "releases" / wrong)
        pointer = root / "installed.json"
        original = pointer.read_bytes()
        pointer.write_bytes(original.replace(old.encode(), wrong.encode()))
        self.installer("play", root, wrong, "--actions", "[1]", error="export.build")
        pointer.write_bytes(original)
        self.assertEqual(self.installer("status", root), prior)

        # A stricter requirement must block both installation and a later
        # launch on an incompatible host, leaving the current save untouched.
        manifest["requirements"] = spec
        spec["required"].append("render.unavailable")
        path.write_bytes(json.dumps(manifest, separators=(",", ":")).encode())
        strict = sha256(path)
        error = self.installer("install", root, package, strict, error="install.capability")
        self.assertEqual(error["input"], "render.unavailable")
        self.assertEqual(self.installer("status", root), prior)
        shutil.copytree(package, root / "releases" / strict)
        pointer.write_bytes(original.replace(old.encode(), strict.encode()))
        error = self.installer("play", root, strict, "--actions", "[1]", error="install.capability")
        self.assertEqual(error["input"], "render.unavailable")
        current = self.installer("status", root)
        self.assertEqual(current["negotiation"]["missing"], ["render.unavailable"])
        self.assertEqual(current["save_hash"], prior["save_hash"])
        spec["required"].remove("content.texture")
        path.write_bytes(json.dumps(manifest, separators=(",", ":")).encode())
        self.installer("verify", package, sha256(path), error="export.closure")

    def test_installed_scene_and_saved_query(self):
        self.start("scene")
        project = self.rpc("project.create", dict(PROJECT, template="roguelike", idempotency_key="vault"))
        paint = dict(asset_id="paint", path="paint.ppm", kind="texture", bytes=list(b"P3 1 1 255 8 75 32"),
                     origin=dict(license="CC0", notice="Swatch", distribute=True))
        self.rpc("asset.import", dict(PROJECT, expected_revision=0, source=paint))
        self.rpc("asset.import", dict(PROJECT, expected_revision=1,
                                     source=dict(paint, asset_id="alternate", path="other.ppm")))
        mesh = b"v -1 -1 0\nv 1 -1 0\nv 1 1 0\nvt 0 1\nvt 1 1\nvt 1 0\nf 1/1 2/2 3/3\n"
        self.rpc("asset.import", dict(PROJECT, expected_revision=2, source=dict(
            paint, asset_id="face", path="face.obj", kind="mesh", bytes=list(mesh))))
        request = self.build(project, "key", "vault-build")
        request["roots"].append("face")
        companion = self.rpc("edit.apply", dict(SCENE, expected_revision=request["revision"], idempotency_key="friend",
                             content_generation=request["content_generation"], commands=[
                                 dict(op="entity.create", parent={"object_id": "root"}, temp_id="friend", name="Friend"),
                                 dict(op="component.add", object={"temp_id": "friend"}, type="Transform",
                                      value={"position": [-2, 0, 0]}),
                                 dict(op="asset.reference", object={"temp_id": "friend"}, type="mesh", asset_id="face"),
                                 dict(op="entity.create", parent={"object_id": "root"}, temp_id="coat", name="Coat"),
                                 dict(op="component.add", object={"temp_id": "friend"}, type="Reference",
                                      value={"target": {"temp_id": "coat"}}),
                                 dict(op="asset.reference", object={"temp_id": "coat"}, type="texture",
                                      asset_id="paint")]))
        request["revision"] = companion["revision"]
        digest = self.publish(self.prepare(request))
        replaced, update = self.scene_updates(project, request, paint)
        self.rpc("server.stop", {})
        self.assertEqual(self.server.wait(timeout=10), 0)
        self.source.rename(self.base / "offline")
        self.reject_scene_upgrade(digest, paint)
        installed = self.installer("install", self.home, self.packages / digest, digest)
        self.assertTrue({"scene.write", "play.scene", "physics.2d", "ichor.reference"}.issubset(
            installed["negotiation"]["selected"]))
        play = ("play", self.home, digest, "--actions")
        first = self.installer(*play, "[1,1]")
        world = first["game"]
        self.assertEqual((world["tick"], world["player_id"], first["position"]), (2, "root", [-2, 0, 0]))
        self.assertIn("game-key", [hit["actor"] for hit in world["hits"]])
        self.assertTrue(world["hud"])
        self.installer(*play, "[1,99]", error="game.unknown_action")
        self.assertEqual(self.installer("status", self.home)["save_hash"], first["save_hash"])
        original = self.migrate_scene(digest, replaced, update, first)
        # The updated process must consume the old query, not recreate the room.
        play = ("play", self.home, update, "--actions")
        second = self.installer(*play, "[0]")
        self.assertEqual(second["game"]["tick"], 3)
        self.assertIn("pickup", [event["name"] for event in second["game"]["events"]])
        self.assertEqual(json.loads(second["game"]["data"])["keys"], 1)
        self.assertNotEqual(second["ppm_base64"], first["ppm_base64"])
        terminal = subprocess.run([BUILD / "ichor-install", "play", self.home, update],
                                  input=b":bind 1 k\nk\n:clear 1\nk\n:action 6\n:bind 1 d\nddde\nq\n",
                                  capture_output=True, timeout=20, check=True)
        self.assertIn(b"K ", terminal.stdout)
        self.assertIn(b"Unrecognized input", terminal.stdout)
        self.assertIn(b"Stopped at tick 9.", terminal.stdout)
        winner = self.installer("status", self.home)
        self.assertIn("victory", [e["name"] for e in winner["save"]["runs"][0]["game"]["events"]])
        self.assertEqual(self.installer("rollback", self.home, update), original)
        self.assertEqual(self.installer("install", self.home, self.packages / update, update), winner)
        resumed = self.installer(*play, "[0]")
        self.assertEqual(json.loads(resumed["game"]["data"])["floor"], 2)
        # Both identities are real authored actors. A valid hash alone cannot
        # authorize a save for a different player within the same scene.
        friend = next(actor["id"] for actor in world["actors"] if actor["name"] == "Friend")
        prior = resumed["save_hash"]
        old = (self.home / "saves" / prior).read_bytes()
        prefix, marker, rest = old.rpartition(b'"player_id":"root"')
        self.assertTrue(marker)
        altered = prefix + b'"player_id":' + json.dumps(friend).encode() + rest
        new = hashlib.sha256(altered).hexdigest()
        (self.home / "saves" / new).write_bytes(altered)
        pointer = self.home / "installed.json"
        pointer.write_bytes(pointer.read_bytes().replace(prior.encode(), new.encode()))
        self.installer(*play, "[1]", error="save.incompatible")

    def scene_updates(self, project, request, paint):
        def replace(revision, asset):
            cmd = dict(op="asset.replace", object={"path": "Root/Coat"}, type="texture", asset_id=asset)
            edit = self.rpc("edit.apply", dict(SCENE, expected_revision=revision, idempotency_key="use-" + asset,
                                               content_generation=request["content_generation"], commands=[cmd]))
            return edit["revision"]

        # Equal texture bytes under another identity cannot satisfy a saved prototype.
        revision = replace(request["revision"], "alternate")
        replaced = self.publish(self.prepare(dict(request, revision=revision, roots=["scene-main", "alternate", "face"],
                                                  idempotency_key="replaced")))
        replace(revision, "paint")
        # A new cook under the original logical identity is a supported upgrade.
        self.rpc("asset.import", dict(PROJECT, expected_revision=self.rpc("content.pin", PROJECT)["revision"],
                                     source=dict(paint, bytes=list(b"P3 1 1 255 255 70 0"))))
        module = self.source / "module.json"
        module.write_text(json.dumps({**json.loads(module.read_text()), "version": 2}))
        disk = self.rpc("source.inspect", PROJECT)
        changed = self.rpc("source.reconcile", dict(PROJECT, expected_revision=project["project_revision"],
                                                    disk_digest=disk["disk_digest"], idempotency_key="reconcile"))
        update = self.build(changed, "vault-key", "vault-upgrade")
        update["roots"].append("face")
        return replaced, self.publish(self.prepare(update))

    def migrate_scene(self, digest, replaced, update, first):
        key = dict(id="key", asset_id="scene-main")
        checkpoint = self.base / "checkpoint.json"
        current = self.installer("status", self.home)["save"]
        checkpoint.write_text(json.dumps(dict(current, progress=1, unlocks=[dict(reference=key)])))
        original = self.installer("checkpoint", self.home, digest, first["save_hash"], checkpoint)
        error = self.installer("install", self.home, self.packages / replaced, replaced, error="save.content")
        self.assertEqual(error["input"], "paint")
        self.assertIn("compatible version", error["recovery"])
        target = dict(id="vault-key", asset_id="missing")
        edge = dict(from_version=1, to_version=2, mappings=[dict(before=key, after=target)])
        path = self.base / "upgrade.json"
        install = ("install", self.home, self.packages / update, update, path)
        path.write_text(json.dumps(edge))
        self.assertEqual(self.installer(*install, error="save.content")["input"], "missing")
        self.assertEqual(self.installer("status", self.home), original)
        target["asset_id"] = "scene-main"
        path.write_text(json.dumps(edge))
        newer = self.installer(*install)
        self.assertEqual(newer["save"]["runs"][0]["game"], first["game"])
        spent = self.installer("use", self.home, update, newer["save_hash"], "vault-key")
        self.assertEqual(spent["save"], dict(original["save"], progress=2, version=2,
                                             unlocks=[dict(reference=target, used=True)]))
        self.installer("use", self.home, update, spent["save_hash"], "vault-key", error="save.unavailable")
        return original

    def reject_scene_upgrade(self, scene_hash, paint):
        starter = LocalDelivery()
        starter.setUp()
        self.addCleanup(starter.doCleanups)
        starter.start("frame")
        project = starter.rpc("project.create", dict(PROJECT, idempotency_key="starter"))
        starter.rpc("asset.import", dict(PROJECT, expected_revision=0, source=paint))
        old = starter.publish(starter.prepare(starter.build(project, "key", "frame")))
        starter.rpc("server.stop", {})
        self.assertEqual(starter.server.wait(timeout=10), 0)
        root = starter.home
        initial = self.installer("install", root, starter.packages / old, old)
        first = self.installer("play", root, old, "--actions", "[1]")
        # Model a same-lineage format change so the identity guard alone
        # cannot make the compatibility regression pass.
        package = shutil.copytree(self.packages / scene_hash, self.base / "format-change")
        path = package / "manifest.json"
        candidate = dict(json.loads(path.read_bytes()), project_lineage=initial["save"]["project_lineage"])
        path.write_bytes(json.dumps(candidate, separators=(",", ":")).encode())
        failure = self.installer("install", root, package, sha256(path), error="save.incompatible")
        self.assertIn("format", failure["input"])
        active = self.installer("status", root)
        self.assertEqual((active["package_hash"], active["save_hash"]), (old, first["save_hash"]))
        resumed = self.installer("play", root, old, "--actions", "[1]")
        self.assertEqual((resumed["frame"]["tick"], resumed["frame"]["x"]), (2, 2))

    def test_release_update_and_rollback(self):
        self.start("first")
        project = self.rpc("project.create", {**PROJECT, "idempotency_key": "create"})
        paint = {"asset_id": "paint", "path": "paint.ppm", "kind": "texture",
                 "bytes": list(b"P3 1 1 255 8 75 32"),
                 "origin": {"license": "CC0", "notice": "Swatch", "distribute": True}}
        self.rpc("asset.import", {**PROJECT, "expected_revision": 0, "source": paint})
        request = self.build(project, "key", "a")
        first = self.prepare(request)
        self.rpc("export.publish", first, writer="a", status=4, error="capability.denied")
        a = self.publish(first)
        self.server.kill()
        self.server.wait(timeout=10)
        self.start("restart")
        self.assertEqual(self.rpc("export.get", first)["package_hash"], a)
        self.assertEqual(self.rpc("export.prepare", request)["package_hash"], a)
        strict = self.prepare({**request, "idempotency_key": "strict"})
        history = self.prepare({**request, "idempotency_key": "history", "current_only": False})
        self.rpc("edit.apply", {**SCENE, "expected_revision": request["revision"], "idempotency_key": "edit",
                                "content_generation": request["content_generation"], "commands": [
                                    {"op": "entity.rename", "object": {"object_id": "root"}, "name": "Edited"},
                                    {"op": "asset.reference", "object": {"object_id": "root"},
                                     "type": "texture", "asset_id": "paint"},
                                    {"op": "component.set", "object": {"object_id": "root"}, "type": "Transform",
                                     "field": "position", "value": [4, 5, 6]}]})
        self.rpc("export.publish", strict, status=3, error="stale_preview")
        refused = self.rpc("export.get", strict, status=1)
        self.assertEqual((refused["status"], refused["package_hash"]), ("failed", ""))
        historical = self.rpc("export.publish", history)
        self.assertEqual((historical["freshness"], historical["package_hash"]), ("stale", a))

        module = self.source / "module.json"
        module.write_text(json.dumps({**json.loads(module.read_text()), "version": 2}))
        game = self.source / "src/game.blood"
        game.write_text(game.read_text().replace("+= frame.action", "+= 2 * frame.action"))
        disk = self.rpc("source.inspect", PROJECT)
        changed = self.rpc("source.reconcile", {**PROJECT, "expected_revision": project["project_revision"],
                                                "disk_digest": disk["disk_digest"], "idempotency_key": "reconcile"})
        self.link_victory()
        update = self.build(changed, "vault-key", "b")
        update["roots"].append("binding.victory")
        b = self.publish(self.prepare(update))
        self.assertNotEqual(a, b)
        self.assertIs(self.rpc("server.stop", {}), True)
        self.assertEqual(self.server.wait(timeout=10), 0)
        self.source.rename(self.base / "offline")

        self.check_requirements(a)
        self.exercise_installer(a, b)

    def exercise_installer(self, a, b):
        home = self.home
        player = self.installer("install", home, self.packages / a, a)
        self.launch(player, 1)
        key = {"id": "key", "asset_id": "scene-main"}
        checkpoint = self.base / "progress.json"
        save = {**player["save"], "progress": 7, "unlocks": [{"reference": key, "used": False}]}
        command = ("checkpoint", home, a, player["save_hash"], checkpoint)
        checkpoint.write_text('{"progress":0,' + json.dumps(save)[1:])
        self.installer(*command, error="save.invalid")
        checkpoint.write_text(json.dumps(save))
        original = self.installer(*command)
        self.assertEqual(original["save"], save)
        self.installer(*command, error="install.stale")

        self.installer("play", home, b, "--actions", "[1]", error="install.stale")
        self.installer("play", home, a, "--player", "absent", "--actions", "[1]", error="play.player")
        executable = Path(original["path"]) / "game"
        executable.write_bytes(b"changed")
        self.installer("play", home, a, "--actions", "[1]", error="export.hash")
        shutil.copyfile(self.packages / a / "game", executable)
        self.assertEqual(self.installer("status", home), original)

        # The starter's wall stops the third move. Resume without a server or project.
        first = self.installer("play", home, a, "--actions", "[1,1,1]")
        self.assertEqual([frame["x"] for frame in first["frames"]], [1, 2, 2])
        self.assertEqual(first["position"], [2, 0, 0])
        ppm = base64.b64decode(first["ppm_base64"], validate=True)
        self.assertTrue(ppm.startswith(b"P6\n400 240\n255\n"))
        self.assertNotIn(str(home), json.dumps(first))
        launcher = shutil.copy2(BUILD / "ichor-install", self.base / "launcher")
        terminal = subprocess.run([launcher, "play", "player", a], cwd=self.base, env={},
                                  input=b"w\nq\n", capture_output=True, timeout=15, check=True)
        self.assertIn(b"Stopped at tick 4.", terminal.stdout)
        self.assertIn(b"Reach the exit", terminal.stdout)
        original = self.installer("status", home)
        save = original["save"]
        self.assertEqual(save["runs"][0]["frame"], {"x": 2, "y": -1, "tick": 4, "action": -3})

        damaged = shutil.copytree(self.packages / b, self.base / "damaged")
        (damaged / "NOTICE.txt").write_text("tampered")
        self.installer("install", home, damaged, b, error="export.hash")
        update = ("install", home, self.packages / b, b)
        self.installer(*update, error="save.migration")
        edge = self.base / "mapping.json"
        mapping = {"before": key, "after": {**key, "id": "missing"}}
        rule = {"from_version": 1, "to_version": 2, "mappings": [mapping]}
        edge.write_text(json.dumps(rule))
        self.installer(*update, edge, error="save.reference")
        self.assertEqual(self.installer("status", home), original)
        mapping["after"]["id"] = "vault-key"
        edge.write_text(json.dumps(rule))
        newer = self.installer(*update, edge)
        self.launch(newer, 2)
        spend = ("use", home, b, newer["save_hash"], "vault-key")
        spent = self.installer(*spend)
        self.assertEqual(spent["save"], {**save, "version": 2, "progress": 8,
                                         "unlocks": [{"reference": mapping["after"], "used": True}]})
        self.installer(*spend, error="install.stale")
        self.assertEqual(self.installer("rollback", home, b), original)
        self.launch(original, 1)
        self.assertEqual(self.installer(*update), spent)
        continued = self.installer("play", home, b, "--scene", "scene-main", "--player", "root", "--actions", "[1]")
        self.assertIn("content.cue", continued["negotiation"]["selected"])
        self.assertEqual(continued["negotiation"]["fallbacks"], [{"capability": "audio.afplay", "fallback": "silent"}])
        self.assertEqual(continued["frame"], {"x": 4, "y": -1, "tick": 5, "action": 1})
        self.assertEqual(continued["position"], [8, 4, 6])
        pixels = base64.b64decode(continued["ppm_base64"], validate=True).split(b"\n", 3)[3]
        sample = (104 * 400 + 264) * 3
        self.assertEqual(pixels[sample:sample + 3], bytes([8, 75, 32]))
        self.assertEqual(self.installer("uninstall", home, b), {"installed": False, "saves": "retained"})
        self.assertFalse(list((home / "releases").iterdir()))
        for state in (original, spent):
            self.assertEqual(sha256(home / "saves" / state["save_hash"]), state["save_hash"])


if __name__ == "__main__":
    unittest.main()
