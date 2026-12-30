"""Create and check an editable Harborlight cinematic in a new private folder."""

import argparse
import base64
import hashlib
import io
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import wave


CLI = Path(__file__).resolve().parents[2] / "build/ichor"
LICENSE = "Apache-2.0"


def check(ok, message):
    if not ok:
        raise SystemExit(f"Harborlight failed · {message}")


def cli(action, *args, payload=b""):
    # Keep grant paths, command arguments and raw diagnostics out of failures.
    result = subprocess.run([CLI, *args], capture_output=True, input=payload, timeout=180)
    check(result.returncode == 0, f"{action} (exit {result.returncode})")
    return result.stdout


class Project:
    def __init__(self, session):
        self.endpoint = session["endpoint"]
        self.scope = dict(project_id=session["project_id"])
        self.scene = dict(**self.scope, scene_id=session["scene_id"])

    def invoke(self, method, **params):
        payload = json.dumps(params, separators=(",", ":")).encode()
        reply = json.loads(cli(method, "--endpoint", self.endpoint, "--json", method, "-", payload=payload))
        check("result" in reply, method)
        return reply["result"]

    def target(self):
        state = self.invoke("session.snapshot", **self.scene)
        return dict(**self.scene, target="project", expected_revision=state["revision"],
                    content_generation=state["content_generation"]), state["catalog"]

    def publish(self, revision):
        ticket = self.invoke("content.prepare", **self.scope, expected_revision=revision)
        result = self.invoke("content.publish", **self.scope, attempt=ticket["attempt"])
        return result["content_generation"]


# Each mesh face samples one swatch of the same unlit palette material.
colors = ("19283d 29435b 416787 627e99 d58181 f59b73 ffc78c fff1bd "
          "287488 46a1a6 8ddac7 e44b39 f47c45 f7e7ce 973e48 172132").split()


class Mesh:
    def __init__(self):
        self.lines = [f"vt {(i+.5)/len(colors)} 0.5" for i in range(len(colors))]
        self.count = 0

    def face(self, c, z, *points):
        check(len(points) in (3, 4), "mesh face size")
        turns = [(b[0]-a[0])*(d[1]-b[1])-(b[1]-a[1])*(d[0]-b[0])
                 for a, b, d in zip(points, points[1:]+points[:1], points[2:]+points[:2])]
        check(min(turns) > 0 or max(turns) < 0, "mesh face winding")
        corners = []
        for x, y in points:
            self.lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
            self.count += 1
            corners.append(f"{self.count}/{c+1}")
        self.lines.append("f " + " ".join(corners))

    def rect(self, c, z, x, y, w, h):
        self.face(c, z, (x, y), (x+w, y), (x+w, y+h), (x, y+h))

    def obj(self):
        return "\n".join(self.lines) + "\n"


def coast():
    m = Mesh()
    for i, c in enumerate((3, 4, 5, 6)):
        y, h = [(-24, 16), (-8, 4), (-4, 3), (-1, 8)][i]
        m.rect(c, 18, -40, y, 80, h)

    # Sun and distant headlands
    def rim(k):
        a = k * math.pi / 10
        return -6 + 2.45 * math.cos(a), -3.1 + 2.45 * math.sin(a)

    for i in range(20):
        m.face(7, 17, (-6, -3.1), rim(i), rim(i+1))
    for x, y, w in [(-19, -5, 13), (-10, -2, 9), (-1, -.6, 8), (11, -2.4, 10), (21, -5, 9)]:
        m.face(3, 15, (x-w, 3), (x, y), (x+w, 3))
    for x, y, w in [(-13, -2, 9), (-6, .25, 5), (12, -2.1, 9), (5, .2, 5)]:
        m.face(2, 14, (x-w, 3), (x, y), (x+w, 3))
    m.rect(8, 12, -30, 1.5, 60, 20)
    m.rect(1, 11.9, -30, 5.8, 60, 15)
    for i in range(24):
        x, y = (i*7.1)%24-12, 1.8+(i%7)*.85
        m.rect([9, 10, 2][i%3], 11.8, x, y, .7+i%4, .08+.04*(i%2))
    for i in range(9):
        m.rect(6, 11.6, -5+(i%3)*.52, 1.7+i*.37, 2.3-i*.19, .12)

    # Beacon, cornice, lantern room, alternating tower bands
    m.face(0, 10.6, (1, 2.1), (4, .45), (8, -.65), (14, 2.1))
    m.face(15, 10.5, (5, 2.2), (11, -1), (19, 2.2))
    for i in range(4):
        y = -4.2+1.3*i
        a, b = .7+i*.09, .79+i*.09
        m.face([13, 11][i%2], 10, (5-a, y), (5+a, y), (5+b, y+1.3), (5-b, y+1.3))
    m.rect(0, 9.97, 4.79, -3.8, .42, .72)
    m.rect(0, 9.97, 4.74, -1.32, .52, 1.1)
    m.rect(15, 9.94, 3.84, -4.5, 2.32, .31)
    m.rect(0, 10, 4.26, -5.68, 1.48, 1.2)
    m.rect(7, 9.98, 4.41, -5.54, 1.18, .96)
    m.rect(12, 9.96, 4.93, -5.55, .14, 1)
    m.face(14, 10, (3.9, -5.68), (5, -6.46), (6.1, -5.68))
    m.rect(15, 10.1, 4.94, -6.85, .12, .65)
    for x, y, s in [(-.9, -4, .6), (.6, -5, .37), (1.7, -4.4, .28)]:
        for sign in (-1, 1):
            m.face(0, 11, (x, y), (x+sign*s, y-.42*s), (x, y-.2*s))
    return m.obj()


def sail():
    m = Mesh()
    m.rect(10, 7.1, -2.4, 2.36, 4, .12)
    m.rect(9, 7.1, -2.8, 2.63, 3.4, .11)
    m.face(15, 7, (-1.94, 1.64), (2.04, 1.48), (1.23, 2.28), (-1.54, 2.28))
    m.face(11, 6.98, (-1.94, 1.64), (2.04, 1.48), (1.83, 1.69), (-1.83, 1.84))
    m.rect(0, 7.04, -.32, -2.62, .11, 4.44)
    m.face(11, 7, (-.3, -2.59), (-1.18, -2.33), (-.3, -2.08))
    m.face(13, 7, (-.4, -1.94), (-.4, 1.25), (-1.92, 1.33))
    m.face(12, 7, (-.1, -2.23), (1.72, 1.21), (-.1, 1.26))
    m.face(11, 6.97, (-.1, -1.18), (1.14, .16), (1.72, 1.21), (-.1, -.48))
    return m.obj()


def hit():
    # The short impulse in integration/cinema_tests.blood.
    wav = struct.pack("<4sI8sIHHIIHH4sIh", b"RIFF", 676, b"WAVEfmt ", 16, 1, 1,
                      48000, 96000, 2, 16, b"data", 640, 4096) + bytes(638)
    rights = dict(license=LICENSE, attribution="Ichor Harborlight impulse",
                  reviewer="Ichor example builder", modify=True, distribute=True)
    take = dict(id="test", origin="hit.wav", rights=rights, wav_base64=base64.b64encode(wav).decode(),
                digest="6d9ac037e5e5cfe79e3794f7badf2109b7b68bfb87125e892399d12956ed39bb")
    return dict(id="hit", revision=1, rights=rights, takes=[take],
                layers=[dict(id="impact", take="test", offset=0, trim_end=0)])


def assets():
    yield "palette", "texture", "ppm", "P3 16 1 255 " + " ".join(map(str, bytes.fromhex("".join(colors))))
    paint = dict(object_id="surface", assets=[dict(asset_id="palette", kind="texture")],
                 fields=[dict(id=5, name="lit", value=False), dict(id=6, name="casts", value=False)])
    yield "ink", "material", "material", dict(format="material", version=2, objects=[paint])
    yield "coast", "mesh", "obj", coast()
    yield "sail", "mesh", "obj", sail()
    keys = [dict(tick=t, local=[dict(translation=dict(x=x))]) for t, x in [(0, -4), (359, 1)]]
    graph = dict(id="tide", version=1, is_3d=True, rig=[dict(name="keel", parent=0)],
                 clips=[dict(id="cross", version=1, looping=False, keys=keys)], nodes=[{"Sample": dict(clip=0)}])
    yield "tide", "animation", "animation", dict(format="ichor.animation/1", graph=graph)
    yield "hit", "cue", "cue", hit()


def setup():
    for name, pos in [("Ink", None), ("Coast", [0, 0, 0]), ("Sail", [-4, 0, 0]),
                      ("Deck", [-2, 0, 3]), ("Beacon", [4, -2, 5])]:
        key = name.lower()
        obj = dict(temp_id=key)
        yield dict(op="entity.create", parent=dict(object_id="root"), name=name, temp_id=key)
        if pos:
            yield dict(op="component.add", object=obj, type="Transform", value=dict(position=pos))
        if key in ("ink", "coast", "sail"):
            yield dict(op="asset.reference", object=obj, type="material" if key == "ink" else "mesh", asset_id=key)
            if key != "ink":
                yield dict(op="component.add", object=obj, type="Reference", value=dict(target=dict(temp_id="ink")))


def sequence(ids, pins):
    return [
        dict(op="source.create", kind="cinema", name="Harborlight", placements=["root"],
             license=LICENSE, notice="Ichor Harborlight"),
        dict(op="cinema.create", trigger="arrival", duration=360,
             shots=[dict(id="A", camera="root", start=0, end=360)]),
        dict(op="cinema.shot.split", shot="A", tick=96, id="B", camera=ids["deck"]),
        dict(op="cinema.shot.split", shot="B", tick=240, id="C", camera=ids["beacon"]),
        dict(op="cinema.track.add", id="Passage", kind="animation", joint="keel",
             channel="position", actor=ids["sail"]),
        dict(op="cinema.track.add", id="Foley", kind="foley"),
        dict(op="cinema.clip.add", track="Passage",
             clip=dict(id="cross", asset_id="tide", start=0, end=360, source_in=0, length=360)),
        dict(op="cinema.clip.add", track="Foley",
             clip=dict(id="click", asset_id="hit", start=115337, end=115657, source_in=0, length=320)),
        dict(op="source.dependencies", dependencies=pins),
    ]


def create(project):
    call = project.invoke
    initial, _ = project.target()
    rev = call("content.pin", **project.scope)["revision"]
    check(initial["expected_revision"] == rev == 0, "expected a fresh project")
    pins = []
    for asset, kind, ext, data in assets():
        body = data if isinstance(data, str) else json.dumps(data, separators=(",", ":"))
        source = dict(asset_id=asset, kind=kind, path=f"harbor/{asset}.{ext}", bytes=list(body.encode()),
                      origin=dict(license=LICENSE, distribute=True, notice="Ichor Harborlight " + asset))
        receipt = call("asset.import", **project.scope, expected_revision=rev, source=source,
                       idempotency_key="hl-" + asset)
        rev = receipt["revision"]
        if kind in ("cue", "animation"):
            pins.append(dict(asset_id=asset, source_revision=rev, digest=receipt["source_hash"]))

    generation = project.publish(rev)
    target, _ = project.target()
    check(generation == target["content_generation"] and target["expected_revision"] == 0, "asset publication")
    scene = call("edit.apply", **target, idempotency_key="hl-scene", commands=list(setup()))
    target, catalog = project.target()
    check(target["expected_revision"] == scene["revision"], "scene revision")
    params = dict(**target, catalog=catalog, schema=1, scope="shared", asset_id="harborlight",
                  source_revision=0, commands=sequence(scene["allocated"], pins))
    plan = call("author.source.plan", **params)
    saved = call("author.source.apply", **params, digest=plan["digest"], idempotency_key="hl-sequence")
    data = call("author.source.inspect", **project.scope, asset_id="harborlight")["data"]
    check(len(data["shots"]) == 3 and len(data["tracks"]) == 2, "saved sequence")
    revision = saved["revision"]
    staged = call("project.stage", **project.scope, expected_revision=revision, expected_content_revision=rev,
                  license=LICENSE, notice="Ichor Harborlight scene", idempotency_key="hl-stage")
    return revision, project.publish(staged["content_revision"])


def observe(project, revision, generation):
    call = project.invoke
    before = call("session.snapshot", **project.scene)
    query = dict(**project.scene, expected_revision=revision, content_generation=generation, asset_id="harborlight")
    hashes = {}
    for i, t in enumerate([0, 95, 96, 144, 239, 240, 359, 144], 1):
        req = dict(**query, tick=t, request_id=i, capture=True)
        sample = call("cinema.sample", **req)
        frame, image = sample["frame"], sample["image"]
        shot = "A" if t < 96 else "B" if t < 240 else "C"
        check(sample["query"] == req and frame["shot"] == shot and frame["tick"] == t and frame["cut"],
              f"shot at tick {t}")
        pose = frame["poses"][0]
        check(pose["source_tick"] == t and abs(pose["value"][0] - (-4 + 5*t/359)) < .001, f"sail at tick {t}")
        pixels = base64.b64decode(image["image_base64"], validate=True)
        check((image["width"], image["height"], len(pixels)) == (384, 216, 384*216*4), f"frame size at tick {t}")
        digest = "sha256:" + hashlib.sha256(pixels).hexdigest()
        check(image["image_hash"] == hashes.setdefault(t, digest) == digest, f"frame hash at tick {t}")
        unique = len(set(struct.iter_unpack("4B", pixels)))
        check(unique >= 6, f"palette at tick {t}")
        print(f"Tick {t:3} · shot {shot} · sail {pose['value'][0]:.3f} · {unique} colors · {digest}")
    check(len({hashes[t] for t in (0, 95, 96, 144, 239, 240)}) == 6, "expected six distinct frames")
    result = call("cinema.sample", **query, tick=144, request_id=9, audio_ticks=1)
    with wave.open(io.BytesIO(base64.b64decode(result["audio"]["wav_base64"], validate=True)), "rb") as stream:
        check((stream.getframerate(), stream.getnchannels(), stream.getsampwidth(), stream.getnframes())
              == (48000, 1, 2, 800), "Foley format")
        check(stream.readframes(800) == bytes(274) + struct.pack("<h", 4096) + bytes(1324), "Foley sample 115337")
    check(before == call("session.snapshot", **project.scene), "sampling changed the scene")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new folder in an existing directory")
    output = parser.parse_args().output.absolute()
    check(not any(p.is_symlink() for p in output.parents), "choose a path without symlinks")
    try:
        output.mkdir(mode=0o700)
    except FileExistsError:
        raise SystemExit("Choose a new folder. The output already exists.") from None
    folder = output / "Harborlight"
    folder.mkdir(mode=0o700)
    reserved = folder.lstat()
    completed = False
    try:
        session = cli("new", "new", folder, "--headless", "--json")
        project = Project(json.loads(session))
        observe(project, *create(project))
        completed = True
    finally:
        # Startup can fail after launching the service. Preserve the first error.
        try:
            check(os.path.samestat(reserved, folder.lstat()), "project directory changed")
            cli("close", "close", folder)
        except (Exception, SystemExit):
            if completed:
                raise
    print("Harborlight checked and closed. Open the Harborlight project inside your output folder.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"Harborlight failed · {type(exc).__name__}") from None
