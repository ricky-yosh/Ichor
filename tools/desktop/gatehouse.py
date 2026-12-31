"""Create editable 2D and 3D Gatehouse projects with an original gate cue."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import wave
import struct
import zlib


ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "build/ichor"
SOURCE = ROOT / "docs/examples/gatehouse.blood"
LICENSE = "Apache-2.0"
SYSTEMS = [{"id": "gatehouse", "reads": ["actors", "motion"],
            "writes": ["actors", "motion", "events", "hud"]}]


def check(ok, message):
    if not ok:
        raise SystemExit(f"Gatehouse failed · {message}")


def cli(action, *args):
    result = subprocess.run([CLI, *args], capture_output=True, stdin=subprocess.DEVNULL, timeout=180)
    check(result.returncode == 0, f"{action} (exit {result.returncode})")
    return result.stdout.decode(errors="replace")


def cue_source():
    rights = dict(license=LICENSE, attribution="Ichor Gatehouse · original gate chime",
                  reviewer="Ichor example builder", modify=True, distribute=True)
    notes = []
    # A compact rising three-note chime, authored as editable note events.
    for index, pitch in enumerate((60, 67, 72)):
        notes.append(dict(id=f"gate-{index + 1}", start=index * 10, length=18,
                          pitch=pitch, velocity=72 - index * 7, wave="sine"))
    return dict(id="gatehouse-open", revision=1, tempo=120, rights=rights, notes=notes)


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


def harbor_hero_atlas():
    """Build three editable 20×24 RGBA pixel poses for the Gatehouse courier."""
    palette = {
        "ink": (22, 43, 59, 255), "coat": (36, 116, 111, 255),
        "light": (91, 194, 166, 255), "gold": (244, 190, 92, 255),
        "skin": (232, 169, 126, 255), "scarf": (228, 111, 89, 255),
        "pants": (49, 76, 103, 255), "boot": (35, 46, 62, 255),
        "shine": (255, 225, 152, 255),
    }
    poses = []
    for pose in range(3):
        pixels = [[None for _ in range(20)] for _ in range(24)]

        def rect(x0, y0, x1, y1, color):
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    pixels[y][x] = color

        # Hood, face and bright brass brow lamp give the hero a readable head.
        rect(7, 2, 12, 2, "ink"); rect(6, 3, 13, 7, "ink")
        rect(7, 3, 12, 5, "gold"); rect(8, 4, 11, 6, "skin")
        rect(11, 5, 12, 5, "ink"); rect(9, 2, 10, 2, "shine")
        # Sea-glass coat, coral scarf and a small lantern on the left hip.
        rect(6, 8, 13, 14, "ink"); rect(7, 8, 12, 13, "coat")
        rect(7, 8, 12, 9, "scarf"); rect(8, 10, 8, 12, "light")
        rect(10, 11, 11, 12, "gold"); rect(10, 11, 10, 11, "shine")
        rect(4, 10, 5, 13, "ink"); rect(4, 11, 5, 12, "scarf")
        rect(14, 10, 15, 13, "ink"); rect(14, 11, 15, 12, "coat")
        # Opposed step poses move the boots and free arm without shifting the
        # torso anchor, so captured object masks expose animation itself.
        if pose == 0:
            legs = ((7, 14, 8, 19), (11, 14, 12, 19))
            arms = ((4, 12), (14, 12))
        elif pose == 1:
            legs = ((5, 14, 6, 18), (11, 14, 12, 20))
            arms = ((3, 11), (14, 13))
        else:
            legs = ((7, 14, 8, 20), (13, 14, 14, 18))
            arms = ((4, 13), (15, 11))
        for x0, y0, x1, y1 in legs:
            rect(x0, y0, x1, y1, "ink")
            rect(x0, y0, x1, y1 - 1, "pants")
            rect(x0, y1, x1, y1, "boot")
            rect(x1, y1, x1, y1, "gold")
        for x, y in arms:
            rect(x, y, x + 1, y + 2, "ink")
            rect(x, y, x, y + 1, "coat")
        poses.append(pixels)

    rows = []
    for y in range(24):
        row = bytearray([0])
        for pose in poses:
            for x in range(20):
                color = pose[y][x]
                row.extend(palette[color] if color else (0, 0, 0, 0))
        rows.append(row)
    header = struct.pack(">IIBBBBB", 60, 24, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) +
            png_chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + png_chunk(b"IEND", b""))


def hero_animation():
    def clip(name, poses):
        return {"id": name, "version": 1, "looping": True,
                "keys": [{"tick": tick, "local": [{}], "sprite": pose}
                         for tick, pose in enumerate(poses)]}

    return {"format": "ichor.animation/1", "atlas": {"columns": 3, "rows": 1},
            "graph": {"id": "gatehouse-hero", "version": 1, "is_3d": False,
                      "rig": [{"name": "body", "parent": 0}],
                      "clips": [clip("idle", [0, 0]), clip("walk", [1, 2, 1])],
                      "nodes": [{"Sample": {"clip": 0}}, {"Sample": {"clip": 1}},
                                {"Blend": {"low": 0, "high": 1}}]}}


class Example:
    def __init__(self, folder, template):
        self.folder = folder
        self.name = f"Gatehouse {template.upper()}"
        self.project = folder / self.name
        self.template = template
        self.session = None
        self.beacon_frame_id = None
        self.player_id = None
        self.gate_id = None
        self.player_frame_id = None
        self.gate_frame_id = None

    def launch(self, verb, *options):
        return cli(verb, verb, self.project, *options)

    def rpc(self, method, **params):
        payload = json.dumps(params, separators=(",", ":"))
        result = subprocess.run([CLI, "--endpoint", self.session["endpoint"], "--json", method, "-"],
                                capture_output=True, input=payload.encode(), timeout=180)
        check(result.returncode == 0, f"{method} (exit {result.returncode})")
        try:
            return json.loads(result.stdout)["result"]
        except (KeyError, ValueError):
            raise SystemExit(f"Gatehouse failed · invalid {method} reply") from None

    def author(self):
        (self.project / "src/game.blood").write_text(SOURCE.read_text())
        module_path = self.project / "module.json"
        module = json.loads(module_path.read_text())
        module["game"]["dimension"] = 2 if self.template == "2d" else 3
        module["game"]["systems"] = SYSTEMS
        flat = self.template == "2d"
        module["game"]["actions"] = [dict(code=8, action="diagonal_dash")]
        module["game"]["controls"] = [
            dict(code=-1, label="Left"), dict(code=1, label="Right"),
            dict(code=-3, label="Up" if flat else "Forward"),
            dict(code=3, label="Down" if flat else "Back"),
            dict(code=8, label="Diagonal dash"), dict(code=5, label="Open gate"), dict(code=0, label="Wait"),
        ]
        module_path.write_text(json.dumps(module, indent=2) + "\n")

    def stage_pier(self):
        """Commit the generated geometry once so it is visible and editable at tick zero."""
        self.launch("build")
        target = dict(project_id=self.session["project_id"], scene_id=self.session["scene_id"])
        active = self.rpc("code.status", project_id=target["project_id"])["active"]
        owner = self.rpc("session.info")
        snapshot = self.rpc("session.snapshot", **target)
        run = self.rpc("run.start_authored", target="run", **target, object_id="root",
                       session_incarnation=owner["session_incarnation"],
                       expected_revision=snapshot["revision"], content_generation=snapshot["content_generation"],
                       build_digest=active["build_digest"], idempotency_key="gatehouse-layout")

        def control():
            return dict(target="run", world_id=run["world_id"], expected_revision=run["revision"],
                        expected_observation=run["observation"], content_generation=run["content_generation"])

        # Observe the same compiled game as a player, never transfer its save,
        # physics contacts or transient event log to the authored scene.
        run = self.rpc("run.play", **control(), actions=[0], idempotency_key="gatehouse-seed")
        self.rpc("run.close", **control(), idempotency_key="gatehouse-finish")
        actors = run["authored"]["game"]["actors"]
        check(len(actors) == 45 and actors[0]["id"] == "root", "procedural pier and courier")
        check(sum(item["id"] == "game-gate" for item in actors) == 1, "one gate")
        # A group carries no Transform. A moving parent would drag the
        # entire pier along and invalidate the static collision bodies.
        root = dict(object_id="root")
        commands = [dict(op="component.remove", object=root, type="Transform")]
        for actor in actors:
            key = actor["id"]
            courier = key == "root"
            slot = "courier" if courier else key
            role = 1 if courier else 2 if key == "game-gate" else 0
            transform = dict(position=actor["position"])
            if actor["scale"]:
                transform["scale"] = actor["scale"]
            commands.extend([
                dict(op="entity.create", parent=root, name="Courier" if courier else actor["name"], temp_id=slot),
                dict(op="component.add", object=dict(temp_id=slot), type="Transform", value=transform),
                dict(op="component.add", object=dict(temp_id=slot), type="Actor",
                     value=dict(shape=actor["shape"], color=actor["color"], solid=actor["solid"],
                                layer=actor["layer"], visible=actor["visible"], value=role)),
            ])
        saved = self.rpc("edit.apply", target="project", **target, expected_revision=snapshot["revision"],
                         content_generation=snapshot["content_generation"], commands=commands,
                         idempotency_key="gatehouse-stage-level")
        self.player_id = saved["allocated"]["courier"]
        self.gate_id = saved["allocated"]["game-gate"]
        module_path = self.project / "module.json"
        module = json.loads(module_path.read_text())
        module["starts"] = [dict(scene_id=target["scene_id"], object_id=self.player_id)]
        module_path.write_text(json.dumps(module, indent=2) + "\n")

    def add_hero(self):
        """Import and bind an editable animated courier to the saved Courier actor."""
        if self.template != "2d":
            return
        art = self.project / "art"
        art.mkdir()
        texture = art / "gatehouse-hero.png"
        animation = art / "gatehouse-hero.animation.json"
        texture.write_bytes(harbor_hero_atlas())
        animation.write_text(json.dumps(hero_animation(), indent=2) + "\n")
        rights = ("--license", LICENSE, "--notice", "Ichor Gatehouse · original harbor courier sprite",
                  "--distribute")
        self.launch("import", "--json", "--file", texture, "--kind", "texture",
                    "--id", "gatehouse-hero-atlas", *rights)
        published = json.loads(self.launch("import", "--json", "--file", animation,
                                           "--kind", "animation", "--id", "gatehouse-hero",
                                           *rights, "--publish"))
        scene = self.rpc("session.snapshot", target="project", project_id=self.session["project_id"],
                         scene_id=self.session["scene_id"])
        self.rpc("edit.apply", target="project", project_id=self.session["project_id"],
                 scene_id=self.session["scene_id"], expected_revision=scene["revision"],
                 content_generation=published["content_generation"],
                 idempotency_key="gatehouse-bind-hero", commands=[
                     dict(op="asset.reference", object=dict(object_id=self.player_id),
                          type="texture", asset_id="gatehouse-hero-atlas"),
                     dict(op="entity.create", parent=dict(object_id="root"),
                          temp_id="gatehouse-hero-controller", name="Gatehouse hero animation"),
                     dict(op="asset.reference", object=dict(temp_id="gatehouse-hero-controller"),
                          type="animation", asset_id="gatehouse-hero"),
                     dict(op="component.add", object=dict(temp_id="gatehouse-hero-controller"),
                          type="Reference", value=dict(target=dict(object_id=self.player_id))),
                 ])

    def sound(self):
        cue_id = "gatehouse-open"
        self.rpc("audio.save", source=cue_source(), expected_revision=0, expected_generation=0,
                 idempotency_key="gatehouse-cue-save")
        self.rpc("audio.cook", id=cue_id, expected_revision=1, expected_generation=0,
                 idempotency_key="gatehouse-cue-cook")
        self.rpc("audio.bind", id=cue_id, expected_revision=1, expected_generation=1,
                 event="gate.opened", expected_binding_revision=0, idempotency_key="gatehouse-cue-bind")
        self.rpc("audio.activate", event="gate.opened", expected_binding_revision=1,
                 expected_active_revision=0, idempotency_key="gatehouse-cue-activate")
        content = self.rpc("content.pin", project_id=self.session["project_id"])
        self.rpc("audio.link", project_id=self.session["project_id"], event="gate.opened",
                 expected_binding_revision=1, expected_content_revision=content["revision"],
                 idempotency_key="gatehouse-cue-link")

    def add_sun(self, beacon_id):
        if self.template != "3d":
            return
        target = dict(project_id=self.session["project_id"], scene_id=self.session["scene_id"])
        state = self.rpc("session.snapshot", **target)
        self.rpc("edit.apply", target="project", **target, expected_revision=state["revision"],
                 content_generation=state["content_generation"], idempotency_key="gatehouse-sun",
                 commands=[dict(op="component.add", object=dict(object_id=beacon_id), type="IchorSun@1",
                                value=dict(fields=[dict(id="direction", constraint={"Vector": {"length": 3}})],
                                           values=dict(direction=[0.35, -1.0, -0.8])))])

    def add_beacon(self):
        """Author a persistent, editable 3D harbor beacon and enamel finish."""
        if self.template != "3d":
            return None
        target = dict(project_id=self.session["project_id"], scene_id=self.session["scene_id"])
        material = dict(format="material", version=2, objects=[dict(
            object_id="beacon-enamel",
            fields=[dict(id=4, name="rgba", value=0xe8dfc6ff), dict(id=5, name="lit", value=True)],
        )])
        body = json.dumps(material, separators=(",", ":")).encode()
        content = self.rpc("content.pin", project_id=self.session["project_id"])
        imported = self.rpc("asset.import", project_id=self.session["project_id"],
                            expected_revision=content["revision"],
                            source=dict(asset_id="beacon-enamel", kind="material", path="gatehouse/beacon-enamel.material",
                                        bytes=list(body), origin=dict(license=LICENSE,
                                        notice="Ichor Gatehouse · original enamel beacon finish", distribute=True)),
                            idempotency_key="gatehouse-beacon-enamel")
        ticket = self.rpc("content.prepare", project_id=self.session["project_id"],
                          expected_revision=imported["revision"], idempotency_key="gatehouse-enamel-prepare")
        publication = self.rpc("content.publish", project_id=self.session["project_id"],
                               attempt=ticket["attempt"], idempotency_key="gatehouse-enamel-publish")
        check(publication["content_generation"], "beacon enamel publication")
        state = self.rpc("session.snapshot", **target)
        scene = self.rpc("edit.apply", target="project", **target,
                         expected_revision=state["revision"],
                         content_generation=state["content_generation"],
                         idempotency_key="gatehouse-beacon-objects", commands=[
            dict(op="entity.create", parent=dict(object_id="root"), name="Enamel Beacon", temp_id="beacon"),
            dict(op="component.add", object=dict(temp_id="beacon"), type="Transform",
                 value=dict(position=[-0.5, 0.5, 2.0], rotation=[180.0, 0.0, 0.0], scale=[1.25, 1.25, 1.25])),
            dict(op="entity.create", parent=dict(object_id="root"), name="Beacon Enamel", temp_id="enamel"),
            dict(op="asset.reference", object=dict(temp_id="enamel"), type="material", asset_id="beacon-enamel"),
            dict(op="component.add", object=dict(temp_id="beacon"), type="Reference",
                 value=dict(target=dict(temp_id="enamel"))),
        ])
        state = self.rpc("session.snapshot", **target)
        params = dict(target, target="project", expected_revision=state["revision"],
                      content_generation=state["content_generation"], catalog=state["catalog"],
                      schema=1, scope="shared", asset_id="gatehouse-beacon", source_revision=0,
                      commands=[
                          dict(op="source.create", kind="mesh", name="Enamel Harbor Beacon",
                               license=LICENSE, notice="Ichor Gatehouse · original editable beacon",
                               placements=[scene["allocated"]["beacon"]]),
                          dict(op="mesh.profile", profile=[[0.0, 0.31], [0.12, 0.34], [0.22, 0.32],
                                                           [0.3, 0.22], [1.24, 0.15], [1.31, 0.2],
                                                           [1.4, 0.26], [1.52, 0.15]],
                               segments=16, cap_bottom=True, cap_top=True),
                      ])
        plan = self.rpc("author.source.plan", **params)
        saved = self.rpc("author.source.apply", **params, digest=plan["digest"],
                         idempotency_key="gatehouse-beacon-mesh")
        check(saved["revision"] == scene["revision"] + 1, "beacon source revision")
        return scene["allocated"]["beacon"]

    def verify_scene_manifest(self, package_hash, beacon_id):
        scene_path = self.project / ".ichor" / "exports" / package_hash / "scenes.json"
        scenes = json.loads(scene_path.read_text())
        scene = next((item for item in scenes if item["scene_id"] == self.session["scene_id"]), None)
        check(scene is not None, "beacon scene manifest")
        objects = scene["objects"]
        player = next((item for item in objects if item["object_id"] == self.player_id), None)
        check(player and player["actor"]["value"] == 1 and player["actor"]["solid"], "saved courier")
        gate = next((item for item in objects if item["object_id"] == self.gate_id), None)
        check(gate and gate["actor"]["value"] == 2 and gate["actor"]["solid"], "saved gate")
        self.player_frame_id = objects.index(player) + 1
        self.gate_frame_id = objects.index(gate) + 1
        if beacon_id is None:
            return
        beacon = next((item for item in objects if item["object_id"] == beacon_id), None)
        check(beacon is not None and beacon["name"] == "Enamel Beacon" and
              beacon["asset_kind"] == "mesh" and beacon["asset_id"] == "gatehouse-beacon" and
              beacon["position"] == [-0.5, 0.5, 2.0] and beacon["rotation"] == [180.0, 0.0, 0.0] and
              beacon["scale"] == [1.25, 1.25, 1.25], "beacon manifest identity and pose")
        finish = next((item for item in objects if item["object_id"] == beacon["reference_id"]), None)
        check(finish is not None and finish["asset_kind"] == "material" and
              finish["asset_id"] == "beacon-enamel", "beacon material reference")
        self.beacon_frame_id = objects.index(beacon) + 1

    def check_enamel(self, frame):
        # The neutral sun scales all three channels together. Allow one byte
        # for quantization, and require both highlights and shadow on the mesh.
        image = base64.b64decode(frame["image_base64"], validate=True)
        check(len(image) == 4 * len(frame["ids"]), "beacon frame extents")
        samples = [image[i * 4:i * 4 + 4] for i, key in enumerate(frame["ids"])
                   if key == self.beacon_frame_id]
        check(len(samples) >= 100, "visible editable beacon")
        check(all(a == 255 and abs(g * 232 - r * 223) <= 232 and abs(b * 232 - r * 198) <= 232
                  for r, g, b, a in samples), "enamel color on the selected mesh")
        brightness = [pixel[0] for pixel in samples]
        check(max(brightness) - min(brightness) >= 64, "lit profile highlights and shadow")

    def run(self):
        capture = self.folder / f"gatehouse-{self.template}-frames.json"
        result = self.launch("play", "--actions", "jeedddd", "--record", "Gatehouse",
                             "--capture", capture)
        match = re.search(r"^Recording ([0-9a-f]{64})$", result, re.MULTILINE)
        check(match is not None, f"{self.template} recording receipt")
        replay = self.launch("replay", "--id", match[1], "--json")
        try:
            receipt = json.loads(replay)
        except ValueError:
            raise SystemExit(f"Gatehouse failed · invalid {self.template} replay reply") from None
        check(receipt.get("verified_ticks") == 7, f"{self.template} replay")
        frames = json.loads(capture.read_text())
        check(len(frames) == 7, f"{self.template} captured frames")
        check("Across!" in result and all(self.player_frame_id in frame["ids"] for frame in frames),
              f"{self.template} visible player crossing")
        check([self.gate_frame_id in frame["ids"] for frame in frames] == [True] + [False] * 6,
              f"{self.template} gate is visible until opened")
        check(len({frame["image_hash"] for frame in frames[2:]}) == 5,
              f"{self.template} visible walking steps")
        if self.template == "2d":
            shapes, positions, strides = [], [], []
            for frame in frames:
                width = frame["pin"]["settings"]["width"]
                points = [(index % width, index // width) for index, object_id in enumerate(frame["ids"])
                          if object_id == self.player_frame_id]
                check(points, "visible animated hero mask")
                left = min(x for x, _ in points)
                top = min(y for _, y in points)
                rgba = base64.b64decode(frame["image_base64"], validate=True)
                palette = {rgba[i * 4:i * 4 + 4] for i, label in enumerate(frame["ids"]) if label == self.player_frame_id}
                check({bytes.fromhex("24746fff"), bytes.fromhex("e46f59ff")} <= palette,
                      "courier coat and scarf on player pixels")
                # The brow lamp stays fixed on the face while the arm extends.
                lamp = [(i % width, i // width) for i, label in enumerate(frame["ids"])
                        if label == self.player_frame_id and rgba[i * 4:i * 4 + 4] == bytes.fromhex("ffe198ff")]
                check(lamp, "visible courier lamp")
                x, y = lamp[0]
                positions.append((x, y))
                # The boot below the idle feet alternates sides in the walk
                # cycle. Motion across subpixel boundaries cannot prove this.
                strides.append({i % width - x for i, label in enumerate(frame["ids"])
                                if label == self.player_frame_id and i // width == y + 13})
                shapes.append(frozenset((x - left, y - top) for x, y in points))
            # After the dash there are two stationary Interact ticks. Compare
            # these at the gate, before subpixel movement can change a silhouette.
            check(positions[0] == positions[1] == positions[2] and shapes[0] != shapes[1] == shapes[2],
                  "walking courier returns to a stable idle pose at the gate")
            check(strides == [{1}, set(), set(), {-1}, {1}, {-1}, {1}],
                  "two opposed walk poses and a planted idle pose")
            check(len(set(shapes[3:])) >= 2 and all(a[0] < b[0] for a, b in zip(positions[2:], positions[3:])),
                  "courier walks along the pier")
        if self.template == "3d":
            check(self.beacon_frame_id is not None, "beacon mask ID")
            beacon_x = []
            for frame in frames:
                self.check_enamel(frame)
                width = frame["pin"]["settings"]["width"]
                beacon_x.append(min(i % width for i, label in enumerate(frame["ids"])
                                    if label == self.beacon_frame_id))
            check(beacon_x[0] == beacon_x[1] == beacon_x[2] and all(
                  a > b for a, b in zip(beacon_x[2:], beacon_x[3:])), "camera passes a stationary beacon")
        # Batch all inputs together. run.audio returns the last turn only.
        mix = self.folder / f"gatehouse-{self.template}-open.wav"
        quiet = self.launch("play", "--player", self.player_id, "--actions", "e", "--audio", mix)
        check(not mix.exists() and "No game audio through tick 1" in quiet, "premature gate use")
        opened = self.launch("play", "--action-names",
                             "diagonal_dash,interact,interact,right,right,right,right", "--audio", mix)
        check(mix.is_file() and "Saved game audio through tick 7 · game cues: 1 ·" in opened,
              "one chime on first use")
        digest = hashlib.sha256(mix.read_bytes()).hexdigest()
        check(f"SHA-256 {digest}" in opened, "mix receipt")
        with wave.open(str(mix), "rb") as audio:
            check((audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) == (1, 2, 48000),
                  "mono PCM16 at 48 kHz")
            check(any(audio.readframes(audio.getnframes())), "non-silent game mix")
        print(f"{self.template.upper()} · 7 ticks replayed · {capture.name} · {mix.name}")

    def create(self):
        session = self.launch("new", "--template", self.template, "--headless", "--json")
        self.session = json.loads(session)
        self.author()
        self.stage_pier()
        self.add_hero()
        self.sound()
        beacon_id = self.add_beacon()
        self.add_sun(beacon_id)
        self.launch("build")
        packaged = self.launch("package", "--license", LICENSE, "--notice", "Ichor Gatehouse · original playable example")
        match = re.search(r"^Package ([0-9a-f]{64})$", packaged, re.MULTILINE)
        check(match is not None, "package manifest receipt")
        self.verify_scene_manifest(match[1], beacon_id)
        self.run()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="a new folder in an existing directory")
    output = parser.parse_args().output.absolute()
    check(not any(p.is_symlink() for p in output.parents), "choose a path without symlinks")
    try:
        output.mkdir(mode=0o700)
    except FileExistsError:
        raise SystemExit("Choose a new folder. The output already exists.") from None

    for template in ("2d", "3d"):
        example = Example(output, template)
        completed = False
        reserved = None
        try:
            example.project.mkdir(mode=0o700)
            reserved = example.project.lstat()
            example.create()
            completed = True
        finally:
            if example.session:
                try:
                    check(reserved is not None and example.project.exists() and
                          example.project.lstat().st_ino == reserved.st_ino,
                          "project directory changed")
                    example.launch("close")
                except (Exception, SystemExit):
                    if completed:
                        raise
    print("Open either Gatehouse project in the output folder to edit and play it.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"Gatehouse failed · {type(exc).__name__}") from None
