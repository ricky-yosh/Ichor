"""Exercise build, authored play and release packaging with the installed launcher."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


BIN = Path(os.environ.get("ICHOR_BIN_DIR", Path(__file__).resolve().parents[2] / "build"))


class Workflow(unittest.TestCase):
    def command(self, verb, *args, status=0):
        result = subprocess.run([BIN / "ichor", verb, self.project, *args], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, status, result.stderr)
        if verb in ("build", "play", "package"):
            self.assertNotIn(".grant", result.stdout + result.stderr)
        return result.stderr if status else result.stdout

    def rpc(self, method, **params):
        connection = json.loads(self.command("status", "--json"))
        if params.setdefault("target", "project") == "project":
            params.setdefault("project_id", connection["project_id"])
            params.setdefault("scene_id", "lobby")
        result = subprocess.run([BIN / "ichor", "--endpoint", connection["endpoint"], "--json",
                                 method, json.dumps(params)], capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout)
        return json.loads(result.stdout)["result"]

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def select(self, name):
        self.project = self.root / name
        self.addCleanup(subprocess.run, [BIN / "ichor", "close", self.project], capture_output=True, timeout=15)

    def release(self):
        receipt = self.command("package", "--license", "CC0", "--notice", "Test fixture")
        digest = re.search(r"^Package ([0-9a-f]{64})$", receipt, re.MULTILINE)[1]
        return self.project / ".ichor/exports" / digest, digest

    def installed(self, verb, *args):
        return json.loads(subprocess.check_output(
            [BIN / "ichor-install", verb, self.root / "Installed", *args], timeout=30))

    def test_same_name_projects_cannot_inherit_progress(self):
        def publish(name):
            self.select(f"{name}/Example")
            self.project.parent.mkdir()
            self.command("new", "--template", "2d", "--headless")
            self.rpc("edit.apply", scene_id="scene-main", expected_revision=0, content_generation="cg-1",
                     idempotency_key="name", commands=[dict(op="entity.rename", object={"object_id": "root"},
                                                            name=name)])
            package, digest = self.release()
            self.command("close")
            return package, digest

        mouse, first = publish("Mouse")
        horse, second = publish("Horse")
        self.installed("install", mouse, first)
        saved = self.installed("play", first, "--actions", "[1]")["game"]
        self.assertEqual((saved["actors"][0]["name"], saved["tick"]), ("Mouse", 1))
        before = self.installed("status")
        result = subprocess.run([BIN / "ichor-install", "install", self.root / "Installed", horse, second],
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stderr)["code"], "save.incompatible")
        self.assertEqual(self.installed("status"), before)
        fresh = self.root / "Separate"
        other = json.loads(subprocess.check_output([BIN / "ichor-install", "install", fresh, horse, second],
                                                   timeout=30))
        self.assertEqual(before["save"]["project_id"], other["save"]["project_id"])
        self.assertNotEqual(before["save"]["project_lineage"], other["save"]["project_lineage"])
        game = json.loads(subprocess.check_output(
            [BIN / "ichor-install", "play", fresh, second, "--actions", "[1]"], timeout=30))["game"]
        self.assertEqual((game["actors"][0]["name"], game["tick"]), ("Horse", 1))

    def test_release_after_undo_preserves_saved_actors(self):
        self.select("Siblings")
        self.command("new", "--template", "2d", "--headless")
        scope = dict(scene_id="scene-main", content_generation="cg-1")
        copies = [dict(op="entity.duplicate", object={"object_id": "root"}, parent={"object_id": "root"},
                       temp_id=name, name=name) for name in ("A", "B")]
        first = self.rpc("edit.apply", **scope, expected_revision=0, idempotency_key="add", commands=copies)
        package, digest = self.release()
        self.installed("install", package, digest)
        saved = self.installed("play", digest, "--actions", "[1]")["game"]
        self.assertEqual([actor["name"] for actor in saved["actors"]], ["Root", "A", "B"])
        scope["content_generation"] = self.rpc("session.snapshot", scene_id="scene-main")["content_generation"]
        delete = dict(op="entity.delete", object={"object_id": first["allocated"]["A"]})
        self.rpc("edit.apply", **scope, expected_revision=1, idempotency_key="delete", commands=[delete])
        self.command("close")
        self.command("open", "--headless", "--trust-code")
        for revision, method in enumerate(("edit.undo", "edit.redo", "edit.undo"), start=2):
            self.rpc(method, **scope, expected_revision=revision, idempotency_key=f"reverse-{revision}")
        update, new_digest = self.release()
        self.assertNotEqual(digest, new_digest)
        self.installed("install", update, new_digest)
        resumed = self.installed("play", new_digest, "--actions", "[1]")["game"]
        self.assertEqual(resumed["tick"], saved["tick"] + 1)
        self.assertEqual([a["id"] for a in resumed["actors"]], [a["id"] for a in saved["actors"]])

    def test_typed_scene_components(self):
        self.select("Treasure")
        self.command("new", "--template", "2d", "--headless")
        examples = Path(__file__).resolve().parents[2] / "docs/examples"
        request = json.loads((examples / "loot.json").read_text())
        receipt = self.rpc("edit.apply", **request)
        self.assertEqual(receipt["revision"], 1)
        self.command("close")
        self.command("open", "--headless", "--trust-code")
        self.assertEqual(self.rpc("edit.apply", **request), receipt)
        target = dict(target="world", world_id="play")
        play = self.rpc("session.snapshot", **target)
        self.rpc("world.open", **target, expected_revision=play["revision"],
                 expected_observation=play["observation"], content_generation=play["content_generation"],
                 idempotency_key="with-loot", project_id="Treasure", scene_id="scene-main",
                 expected_project_revision=1, project_content_generation=receipt["content_generation"])
        types = self.rpc("world.describe", **target)["types"]
        self.assertEqual(next(t for t in types if t["id"] == "Loot@1")["fields"],
                         request["commands"][0]["value"]["fields"])
        row, = self.rpc("world.query", **target, query={"required": ["Loot@1"]})["entities"]
        item, = row["object"]["components"]
        self.assertEqual(item["kind"], "Loot@1")
        self.assertEqual(item["fields"][0]["value"], {"Integer": {"0": 5}})
        (self.project / "src/game.blood").write_bytes((examples / "loot.blood").read_bytes())
        (self.project / "module.json").write_bytes((examples / "loot-module.json").read_bytes())
        package = self.command("package", "--license", "Apache-2.0", "--notice", "Treasure example")
        digest = re.search(r"^Package ([0-9a-f]{64})$", package, re.MULTILINE)[1]
        output = self.command("play", "--actions", "ee", "--record", "Chest")
        self.assertIn("Wallet 10", output)
        recording = output.rsplit("Recording ", 1)[1].strip()
        replay = json.loads(self.command("replay", "--id", recording, "--tick", "1", "--json"))
        self.assertEqual(replay["verified_ticks"], 2)
        self.assertEqual(replay["moment"]["events"][0]["value"], 10)
        self.command("close")
        installed = self.root / "Installed"
        subprocess.run([BIN / "ichor-install", "install", installed, self.project / ".ichor/exports" / digest,
                        digest], check=True, capture_output=True, timeout=30)
        self.project.rename(self.root / "Offline")
        for tick in (1, 2):
            state = json.loads(subprocess.check_output(
                [BIN / "ichor-install", "play", installed, digest, "--actions", "[5]"], timeout=30))["game"]
            self.assertEqual((state["tick"], state["actors"][0]["value"]), (tick, 10))
            self.assertEqual(len(state["events"]), 2 - tick)

    def test_visual_capture_and_review(self):
        self.select("Frame comparison")
        self.command("new", "--headless")
        self.command("build")
        first, next_run = self.root / "first.json", self.root / "second.json"
        self.command("play", "--actions", "dd", "--capture", first)
        self.command("play", "--actions", "dw", "--capture", next_run)
        self.command("close")
        frames = json.loads(first.read_bytes())
        self.assertEqual([f["pin"]["origin"]["tick"] for f in frames], [1, 2])
        self.assertEqual([f["pin"]["settings"]["frame"] for f in frames], [1, 2])
        pin = frames[0]["pin"]["context"]
        self.assertTrue(pin["engine_revision"])
        self.assertEqual((pin["temporal_history"], pin["comparison"]), ("disabled", "exact-rgba8-ids"))
        self.assertEqual(first.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(b"world_id", first.read_bytes())
        self.assertIn(1, frames[0]["ids"])

        def visual(*args, status=0):
            result = subprocess.run([BIN / "ichor", "visual", *args], capture_output=True, timeout=30)
            self.assertEqual(result.returncode, status, result.stderr[:200])

        policy, baseline = self.root / "policy.json", self.root / "baseline.json"
        policy.write_text(json.dumps({"absolute": 255, "regions": [dict(
            label="player", bounds=dict(x=0, y=0, width=192, height=120), subject={"Object": {"0": 1}})]}))
        visual("baseline", first, baseline, "--policy", policy)
        original = baseline.read_bytes()
        difference = self.root / "turn upwards"
        visual("compare", baseline, next_run, difference, status=1)
        report = json.loads((difference / "report.json").read_bytes())
        self.assertEqual(report["exact"]["first"]["tick"], 2)
        self.assertEqual(report["threshold"]["failed_frames"], 0)
        self.assertEqual(report["semantic"][0]["first"]["tick"], 2)
        for name, check in [("exact", report["exact"]), ("region-1", report["semantic"][0])]:
            diff = (difference / (name + ".ppm")).read_bytes()
            self.assertEqual("sha256:" + hashlib.sha256(diff).hexdigest(), check["first"]["hash"])
        updated = self.root / "updated.json"
        visual("replace", baseline, next_run, updated, "--reason", "Use the upper route")
        self.assertEqual(original, baseline.read_bytes())
        replacement = json.loads(updated.read_bytes())
        self.assertEqual(replacement["previous"]["baseline_hash"], json.loads(original)["hash"])
        self.assertEqual(replacement["reason"], "Use the upper route")
        visual("compare", updated, next_run, self.root / "matches")

    def test_swept_motion_replay_and_installed_contacts(self):
        fixture = Path(__file__).resolve().parents[1] / "physics" / "fast_body.blood"
        for template in ("2d", "3d"):
            with self.subTest(template=template):
                self.select("Fast-" + template)
                self.command("new", "--template", template, "--headless")
                (self.project / "src/game.blood").write_bytes(fixture.read_bytes())
                path = self.project / "module.json"
                module = json.loads(path.read_text())
                module["game"]["systems"] = [
                    dict(id="fast", reads=["actors", "motion"], writes=["actors", "motion"])
                ]
                path.write_text(json.dumps(module))
                package, digest = self.release()
                run = self.command("play", "--actions", "..", "--record", "Impact")
                recording = run.rsplit("Recording ", 1)[1].splitlines()[0]
                replay = json.loads(self.command("replay", "--id", recording, "--json"))
                self.assertEqual(replay["verified_ticks"], 2)

                installed = self.root / ("Installed-" + template)
                subprocess.run([BIN / "ichor-install", "install", installed, package, digest],
                               capture_output=True, check=True, timeout=30)
                for tick, kind in enumerate(("begin", "stay"), 1):
                    saved = json.loads(subprocess.check_output(
                        [BIN / "ichor-install", "play", installed, digest, "--actions", "[0]"], timeout=30))["game"]
                    self.assertEqual(saved["tick"], tick)
                    self.assertAlmostEqual(saved["actors"][0]["position"][0], 0.45, places=6)
                    self.assertEqual(saved["dynamics"]["bodies"][0]["sweep"], "static")
                    self.assertEqual(saved["dynamics"]["contacts"], [dict(a="root", b="game-wall", kind=kind)])

                module["game"]["physics"] = "ichor.xpbd"
                path.write_text(json.dumps(module))
                self.command("build")
                failure = self.command("play", "--actions", ".", status=1)
                self.assertIn("game.sweep_unsupported", failure)
                self.command("close")

    def test_motion_replay_and_installed_contacts(self):
        self.select("Puck")
        self.command("new", "--template", "2d", "--headless")
        example = Path(__file__).resolve().parents[2] / "docs/examples/puck.blood"
        (self.project / "src/game.blood").write_bytes(example.read_bytes())
        path = self.project / "module.json"
        module = json.loads(path.read_text())
        module["game"]["systems"] = [
            dict(id="puck", reads=["actors", "motion"], writes=["actors", "motion", "hud"])
        ]
        path.write_text(json.dumps(module))
        package = self.command("package", "--license", "CC0", "--notice", "Puck example")
        digest = re.search(r"^Package ([0-9a-f]{64})$", package, re.MULTILINE)[1]
        capture = self.root / "motion.json"
        run = self.command("play", "--actions", ".dje", "--record", "Launch", "--capture", capture)
        self.assertIn("Previous contact: end", run)
        recording = run.rsplit("Recording ", 1)[1].splitlines()[0]
        verified = json.loads(self.command("replay", "--id", recording, "--json"))
        self.assertEqual(verified["verified_ticks"], 4)
        frames = json.loads(capture.read_bytes())
        self.assertEqual([frame["pin"]["origin"]["reset"] for frame in frames],
                         ["Spawn", "None", "None", "Correction"])
        for tick, frame in enumerate(frames, 1):
            origin = frame["pin"]["origin"]
            continuous = tick in (2, 3)
            self.assertEqual((origin["tick"], origin["held"]), (tick, not continuous))
            self.assertEqual(origin["interval"], dict(start=tick - int(continuous), end=tick, factor=int(continuous)))
        self.command("close")

        def installer(*args):
            return json.loads(subprocess.check_output([BIN / "ichor-install", *args], timeout=30))

        install = self.root / "Installed"
        installer("install", install, self.project / ".ichor/exports" / digest, digest)
        self.project.rename(self.root / "Offline")
        # Two independent processes must resume a contact without firing begin again.
        first = installer("play", install, digest, "--actions", "[0]")["game"]
        self.assertEqual(first["dynamics"]["contacts"][0]["kind"], "begin")
        held = installer("play", install, digest, "--actions", "[1]")["game"]
        self.assertEqual(held["dynamics"]["contacts"][0]["kind"], "stay")
        launched = installer("play", install, digest, "--actions", "[8,0]")["game"]
        self.assertEqual((launched["tick"], launched["hud"][-1]), (4, "Previous contact: end"))
        self.assertLess(launched["dynamics"]["bodies"][0]["velocity"][1], 0)

    def test_generated_ridge_upgrade(self):
        self.select("Ridge")
        self.command("new", "--headless", "--template", "shooter")

        def texture(name, channels, credit, *flags, status=0):
            image = self.root / (name + ".ppm")
            image.write_text(f"P3\n1 1\n255\n{channels}\n")
            return json.loads(self.command("import", "--file", image, "--id", name, "--kind", "texture",
                                           "--license", "CC0", "--notice", credit, "--distribute", "--json",
                                           *flags, status=status))

        sky = texture("sky", "54 140 220", "Sky swatch")
        dusk = ("dusk", "27 70 110", "Dusk derivative", "--generator", "shade", "--version", "1",
                "--settings", "floor(channel / 2)", "--publish", "--input")
        denied = texture(*dusk, "asset:sky@" + "0" * 64, status=1)
        self.assertEqual(denied["code"], "asset.provenance")
        adopted = texture(*dusk, "asset:sky@" + sky["source_hash"])
        self.assertEqual(adopted["revision"], sky["revision"] + 1)
        scene = self.rpc("session.snapshot", scene_id="scene-main")
        self.rpc("edit.apply", scene_id="scene-main", expected_revision=scene["revision"],
                 content_generation=adopted["content_generation"], idempotency_key="paint",
                 commands=[dict(op="asset.reference", object={"object_id": "root"}, type="texture", asset_id="dusk")])

        def package():
            receipt = self.command("package", "--license", "CC0", "--notice", "Ridge example")
            return re.search(r"^Package ([0-9a-f]{64})$", receipt, re.MULTILINE)[1]

        first = package()
        module = self.project / "module.json"
        module.write_text(json.dumps({**json.loads(module.read_bytes()), "version": 2}))
        upgrade = package()
        self.assertNotEqual(first, upgrade)
        self.command("close")
        releases = self.project.rename(self.root / "Offline") / ".ichor/exports"
        for digest in (first, upgrade):
            notices = (releases / digest / "NOTICE.txt").read_text()
            self.assertIn("Sky swatch", notices)
            self.assertIn("Dusk derivative", notices)
            content = (releases / digest / "content.json").read_text()
            self.assertNotIn("floor(channel / 2)", content)
            products = {p["asset_id"]: p for p in json.loads(content)["products"]}
            self.assertNotIn("sky", products)
            self.assertTrue(products["dusk"]["provenance"])

        home = self.root / "Player"

        def installer(verb, *args):
            return json.loads(subprocess.check_output([BIN / "ichor-install", verb, home, *args], timeout=30))

        installer("install", releases / first, first)
        aim = installer("play", first, "--actions", "[4,0,-3,-3,-3,1,1,9,4]")["game"]
        self.assertEqual(aim["tick"], 9)
        saved = installer("status")
        rule = self.root / "upgrade.json"
        rule.write_text(json.dumps(dict(from_version=1, to_version=2, mappings=[])))
        migrated = installer("install", releases / upgrade, upgrade, rule)
        self.assertEqual(migrated["save"]["runs"][0]["game"], aim)
        won = installer("play", upgrade, "--actions", "[0]")["game"]
        self.assertEqual([e["name"] for e in won["events"]], ["hit", "damage", "victory"])
        self.assertEqual(installer("rollback", upgrade), saved)

    def test_scene_games(self):
        for template, keys, expected in (("roguelike", "dddddddde.", "Floor 2/3"),
                                         ("shooter", "f.wwwddtf.", "Ridge secured!")):
            with self.subTest(template=template):
                self.select(template)
                self.command("new", "--headless", "--template", template)
                self.command("build")
                output = self.command("play", "--actions", keys)
                self.assertIn(expected, output)
                self.assertIn("Tick 10 ", output)
                if template == "shooter":
                    self.assertIn("Unknown action", self.command("play", "--action-names", "fly", status=2))
                    named = self.command("play", "--action-names", "fire,idle,up,up,up,right,right,aim,fire,idle",
                                         "--record", "Upper deck")
                    route, saved = named.rsplit("Recording ", 1)
                    self.assertEqual(route, output)
                    self.command("close")
                    self.command("open", "--trust-code", "--headless")
                    entry, = json.loads(self.command("recordings", "--json"))
                    self.assertEqual((entry["name"], entry["recording_id"]), ("Upper deck", saved.strip()))
                    verified = json.loads(self.command("replay", "--id", saved.strip(), "--tick", "10", "--json"))
                    self.assertEqual(verified["verified_ticks"], 10)
                    self.assertEqual([e["name"] for e in verified["moment"]["events"]], ["hit", "damage", "victory"])

    def test_trusted_project(self):
        self.select("Maze Studio")
        self.command("new", "--headless", "--template", "unknown", status=2)
        self.assertFalse(self.project.exists())
        self.command("new", "--headless")
        self.assertIn("ichor build", self.command("play", "--actions", "a", status=1))
        self.assertIn("Active development build", self.command("build"))
        self.assertIn("WASD", self.command("play", "--actions", "x", status=2))
        play = self.command("play", "--player", "root", "--actions", "ddwwdddd")
        self.assertIn("Exit reached!", play)
        row = next(line for line in play.splitlines() if line.startswith("Tick 8 "))
        self.assertEqual(json.loads(row.split("Position ", 1)[1]), [6, -2, 0])

        start = json.loads(self.command("scenes", "--json"))
        self.rpc("author.scene.create", expected_revision=start["revision"], idempotency_key="create-lobby",
                 content_generation=start["content_generation"], commands=[dict(op="scene.create", name="Lobby")])
        self.assertIn('"lobby"  "Lobby"', self.command("scenes"))
        lobby = self.rpc("session.snapshot")
        self.assertEqual(lobby["objects"][0]["name"], "Lobby")
        self.assertIn("module.json", self.command("play", "--scene", "lobby", "--actions", "d", status=2))
        path = self.project / "module.json"
        descriptor = json.loads(path.read_text())
        descriptor["roots"].append("lobby")
        path.write_text(json.dumps(descriptor))

        # Reconcile an explicit source change for the release, and verify the
        # exact on-disk artifact rather than relying on the launcher's output.
        source = self.project / "src/game.blood"
        source.write_text(source.read_text() + "\n// Ready for release.\n")
        self.command("package", "--license", "CC0", status=2)
        output = self.command("package", "--license", "CC0", "--notice", "Maze Studio example")
        self.assertIn("Active release build", output)
        self.assertIn("Export job ", output)
        digest = re.search(r"^Package ([0-9a-f]{64})$", output, re.MULTILINE)[1]
        package = self.project / ".ichor/exports" / digest
        manifest = (package / "manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(manifest).hexdigest(), digest)
        build = json.loads(manifest)["build"]
        self.assertEqual(build["project_id"], self.project.name)
        self.assertEqual(build["profile"], "release")
        self.assertIn("lobby", build["descriptor"]["roots"])
        alternate = self.command("play", "--scene", "lobby", "--actions", "dd")
        self.assertIn("Tick 2 ", alternate)
        self.assertEqual(self.rpc("session.snapshot")["objects"], lobby["objects"])
        self.assertEqual(hashlib.sha256((package / "game").read_bytes()).hexdigest(), build["build_digest"])
        self.assertIn("Maze Studio example", (package / "NOTICE.txt").read_text())

        self.command("close")
        self.command("open", "--headless")
        self.assertIn('"lobby"  "Lobby"', self.command("scenes"))
        self.assertIn("--trust-code", self.command("build", status=5))


if __name__ == "__main__":
    unittest.main()
