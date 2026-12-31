"""Create an editable 2D explorer project with animated idle and walk poses."""

import argparse
import base64
import json
from pathlib import Path
import re
import struct
import subprocess
import zlib


ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "build/ichor"
SOURCE = ROOT / "docs/examples/actor-motion.blood"
SYSTEMS = [{"id": "actor-motion", "reads": ["actors", "motion"],
            "writes": ["actors", "motion", "events", "hud"]}]


def check(ok, message):
    if not ok:
        raise SystemExit(f"Actor motion failed · {message}")


def cli(action, *args):
    result = subprocess.run([CLI, *args], capture_output=True, stdin=subprocess.DEVNULL, timeout=180)
    check(result.returncode == 0, f"{action} (exit {result.returncode})")
    return result.stdout.decode(errors="replace")


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


def explorer_atlas():
    """Encode three 16×16 RGBA poses into a transparent PNG using stdlib."""
    colors = {
        "o": (23, 35, 49, 255), "h": (246, 185, 72, 255),
        "v": (59, 104, 129, 255), "s": (227, 174, 125, 255),
        "b": (43, 105, 111, 255), "t": (82, 171, 157, 255),
        "p": (147, 91, 55, 255), "l": (190, 218, 199, 255),
        "d": (91, 123, 139, 255),
    }
    frames = []
    for pose in range(3):
        canvas = [["_" for _ in range(16)] for _ in range(16)]

        def rect(x0, y0, x1, y1, color):
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    canvas[y][x] = color

        # Explorer helmet, visor, face and padded jacket.
        rect(5, 2, 10, 2, "o"); rect(4, 3, 11, 5, "o")
        rect(5, 3, 10, 4, "h"); rect(6, 5, 10, 6, "s")
        rect(7, 5, 10, 5, "v"); rect(5, 7, 10, 10, "o")
        rect(6, 7, 9, 9, "b"); canvas[8][7] = "l"
        rect(3, 7, 4, 9, "o"); canvas[8][3] = "p"

        # Opposed arm and leg swings make two clear silhouettes. The palette
        # stays fixed across the walk cycle so shape, not color cycling, sells
        # the motion.
        arms = ((5, 8), (10, 8)) if pose == 1 else (
            ((4, 9), (11, 9)) if pose == 2 else ((5, 9), (10, 9)))
        for x, y in arms:
            rect(x, y, x + 1, y + 1, "o")
            canvas[y][x] = "t"

        legs = ((6, 10, 6, 13), (9, 10, 9, 13)) if pose == 0 else (
            ((4, 10, 4, 13), (9, 10, 10, 12)) if pose == 1 else
            ((5, 10, 6, 12), (11, 10, 11, 13)))
        for x0, y0, x1, y1 in legs:
            rect(x0, y0, x1, y1, "o")
            rect(x0, y0, x1, y1 - 1, "d")
            canvas[y1][x1] = "h"
        frames.append(canvas)

    rows = []
    for y in range(16):
        row = bytearray([0])  # PNG filter: None
        for frame in frames:
            for x in range(16):
                pixel = frame[y][x]
                row.extend(colors[pixel] if pixel != "_" else (0, 0, 0, 0))
        rows.append(row)
    ihdr = struct.pack(">IIBBBBB", 48, 16, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) +
            png_chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + png_chunk(b"IEND", b""))


def animation_asset():
    return {
        "format": "ichor.animation/1",
        "atlas": {"columns": 3, "rows": 1},
        "graph": {
            "id": "explorer", "version": 1, "is_3d": False,
            "rig": [{"name": "body", "parent": 0}],
            "clips": [
                {"id": "idle", "version": 1, "looping": True,
                 "keys": [{"tick": 0, "local": [{}], "sprite": 0},
                          {"tick": 12, "local": [{}], "sprite": 0}]},
                {"id": "walk", "version": 1, "looping": True,
                 "keys": [{"tick": 0, "local": [{}], "sprite": 1},
                          {"tick": 1, "local": [{}], "sprite": 2},
                          {"tick": 2, "local": [{}], "sprite": 1}]},
            ],
            "nodes": [{"Sample": {"clip": 0}}, {"Sample": {"clip": 1}},
                      {"Blend": {"low": 0, "high": 1}}],
        },
    }


class Example:
    def __init__(self, output):
        self.output = output
        self.project = output / "Explorer"
        self.session = None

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
            raise SystemExit(f"Actor motion failed · invalid {method} reply") from None

    def create(self):
        self.session = json.loads(self.launch("new", "--template", "2d", "--headless", "--json"))
        art = self.project / "art"
        art.mkdir()
        texture = art / "explorer.png"
        clip = art / "explorer.animation.json"
        texture.write_bytes(explorer_atlas())
        clip.write_text(json.dumps(animation_asset(), indent=2) + "\n")

        rights = ("--license", "CC0", "--notice", "Original Ichor pixel explorer", "--distribute")
        self.launch("import", "--json", "--file", texture, "--kind", "texture", "--id", "explorer-atlas", *rights)
        published = json.loads(self.launch("import", "--json", "--file", clip, "--kind", "animation",
                                           "--id", "explorer", *rights, "--publish"))
        scene = self.rpc("session.snapshot", target="project", project_id=self.session["project_id"],
                         scene_id=self.session["scene_id"])
        self.rpc("edit.apply", target="project", project_id=self.session["project_id"],
                 scene_id=self.session["scene_id"], expected_revision=scene["revision"],
                 content_generation=published["content_generation"], idempotency_key="bind-explorer",
                 commands=[
                     {"op": "asset.reference", "object": {"object_id": "root"},
                      "type": "texture", "asset_id": "explorer-atlas"},
                     {"op": "entity.create", "parent": {"object_id": "root"},
                      "temp_id": "explorer-controller", "name": "Explorer animation"},
                     {"op": "asset.reference", "object": {"temp_id": "explorer-controller"},
                      "type": "animation", "asset_id": "explorer"},
                     {"op": "component.add", "object": {"temp_id": "explorer-controller"},
                      "type": "Reference", "value": {"target": {"object_id": "root"}}},
                 ])

        source = self.project / "src/game.blood"
        source.write_text(SOURCE.read_text())
        module_path = self.project / "module.json"
        module = json.loads(module_path.read_text())
        module["game"]["systems"] = SYSTEMS
        module_path.write_text(json.dumps(module, indent=2) + "\n")
        self.launch("build")

    def play_and_check(self):
        capture = self.output / "explorer-frames.json"
        result = self.launch("play", "--actions", ".dd.", "--record", "Explorer walk", "--capture", capture)
        match = re.search(r"^Recording ([0-9a-f]{64})$", result, re.MULTILINE)
        check(match is not None, "recording receipt")
        frames = json.loads(capture.read_text())
        check(len(frames) == 4, "captured four game ticks")
        shapes = []
        for frame in frames:
            ids = frame["ids"]
            rgba = base64.b64decode(frame["image_base64"])
            check(len(rgba) == len(ids) * 4, "frame pixel and pick extents")
            width = frame["pin"]["settings"]["width"]
            points = [(i % width, i // width) for i, object_id in enumerate(ids) if object_id == 1]
            check(bool(points), "explorer visible in captured frame")
            left = min(x for x, _ in points)
            top = min(y for _, y in points)
            shapes.append(frozenset((x - left, y - top) for x, y in points))
        check(shapes[0] != shapes[1] and shapes[1] != shapes[2] and shapes[2] != shapes[3],
              "idle and alternating walk silhouettes")
        replay = json.loads(self.launch("replay", "--id", match[1], "--json"))
        check(replay.get("verified_ticks") == 4, "four-tick deterministic replay")
        print(f"Explorer · idle/walk poses captured · replayed {replay['verified_ticks']} ticks")

    def run(self):
        self.create()
        self.play_and_check()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="a new folder in an existing directory")
    output = parser.parse_args().output.absolute()
    check(not any(path.is_symlink() for path in output.parents), "choose a path without symlinks")
    try:
        output.mkdir(mode=0o700)
    except FileExistsError:
        raise SystemExit("Choose a new folder. The output already exists.") from None

    example = Example(output)
    try:
        example.project.mkdir(mode=0o700)
        example.run()
    finally:
        if example.session:
            example.launch("close")
    print(f"Open {example.project} to edit the game, atlas, clips, and scene binding.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"Actor motion failed · {type(exc).__name__}") from None
