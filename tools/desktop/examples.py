"""Make editable example projects and separate player packages with the release CLI."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess


CLI = Path(__file__).resolve().parents[2] / "build/ichor"
LICENSE = "Apache-2.0"


def score(vault):
    """Each entry holds an event and a phrase of MIDI pitches, chords and rests."""
    yield "player.step", [50, 41] if vault else [40, 32], 6, "triangle", 20, 120
    yield "fire", [75, 58, 45, 33] if vault else [83, 76, 61, 49, 34], 4, "triangle", 38, 120
    yield "pickup", [71, 78, 83], 10, "sine", 31, 120
    yield "damage", [43, 35], 16, "triangle", 31, 120
    yield "victory", [(55, 67), 71, 74, 78, (57, 81), 0, (62, 74, 78), 0], 23, "sine", 40, 120
    if vault:
        yield "gate.opened", [48, 52, 55, 60], 15, "triangle", 21, 120
        yield "music", [
            (45, 69), 76, 72, 71, (41, 65), 72, 69, 0, (43, 67), 74, 71, 69, (40, 64), 71, 68, 0,
            (45, 69), 72, 76, 81, (50, 77), 76, 72, 71, (40, 68), 71, 76, 71, (45, 69, 76), 0, 0, 0,
        ], 48, "sine", 30, 100
    else:
        yield "blocked", [50, 38], 9, "triangle", 31, 120
        yield "music", [
            (38, 62), 69, 76, 0, (45, 69), 71, 74, 76, (47, 78), 0, 76, 74, (43, 71), 69, 67, 62,
            (38, 66), 69, 73, 74, (42, 78), 81, 0, 78, (43, 79), 78, 74, 71, (45, 73), 69, (38, 62, 69), 0,
        ], 48, "triangle", 29, 127


def build_example(folder, name, template):
    project = folder / "Projects" / name

    def launch(verb, *options):
        return subprocess.check_output([CLI, verb, project, *options], stdin=subprocess.DEVNULL,
                                       text=True, timeout=180)

    def rpc(method, **params):
        # A process error must never print a grant path or the full request.
        result = subprocess.run([CLI, "--endpoint", session["endpoint"], "--json", method, json.dumps(params)],
                                capture_output=True, stdin=subprocess.DEVNULL)
        if result.returncode:
            raise RuntimeError(f"{name} · {method} failed (exit {result.returncode})")
        return json.loads(result.stdout)["result"]

    session = json.loads(launch("new", "--template", template, "--headless", "--json"))
    try:
        for event, phrase, length, wave, velocity, tempo in score(template == "roguelike"):
            cue = template + "-" + event.replace(".", "-")
            notes = []
            for i, chord in enumerate(phrase):
                for j, pitch in enumerate(chord if isinstance(chord, tuple) else [chord]):
                    if pitch:
                        notes.append(dict(id=f"n{i}-{j}", start=i * length, length=length,
                                          pitch=pitch, velocity=velocity, wave=wave))
            rights = dict(license=LICENSE, attribution=f"Ichor · {name} · {event}",
                          reviewer="Ichor example builder", modify=True, distribute=True)
            source = dict(id=cue, revision=1, tempo=tempo, rights=rights, notes=notes)
            rpc("audio.save", source=source, expected_revision=0, expected_generation=0,
                idempotency_key="save-" + cue)
            rpc("audio.cook", id=cue, expected_revision=1, expected_generation=0,
                idempotency_key="publish-" + cue)
            rpc("audio.bind", id=cue, expected_revision=1, expected_generation=1, event=event,
                expected_binding_revision=0, idempotency_key="bind-" + cue)
            rpc("audio.activate", event=event, expected_binding_revision=1, expected_active_revision=0,
                idempotency_key="activate-" + cue)
            content = rpc("content.pin", project_id=session["project_id"])
            rpc("audio.link", project_id=session["project_id"], event=event, expected_binding_revision=1,
                expected_content_revision=content["revision"], idempotency_key="link-" + cue)
        receipt = launch("package", "--license", LICENSE, "--notice", f"Ichor · {name} · original playable example")
        digest = re.search(r"^Package ([0-9a-f]{64})$", receipt, re.MULTILINE)[1]
    finally:
        launch("close")

    games = folder / "Playtests"
    shutil.copytree(project / ".ichor/exports" / digest, games / name)
    (games / (name + ".txt")).write_text(digest + "\n")
    print(f"{name}  {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="a new folder in an existing directory")
    output = parser.parse_args().output.resolve()
    output.mkdir(mode=0o700)
    build_example(output, "Lantern Vault", "roguelike")
    build_example(output, "Signal Ridge", "shooter")
