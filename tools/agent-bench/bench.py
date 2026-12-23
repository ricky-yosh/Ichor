"""Run a single Ichor agent workflow against a disposable local project."""

import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
import select
import socket
import struct
import subprocess
import tempfile
from time import perf_counter_ns


PROJECT = dict(project_id="p-demo", scene_id="scene-main")
WORLD = dict(target="world", world_id="w4")
GAMES = {
    "game-2d-room-v1": ("roguelike", 62, [(1, "right", True), (60, "interact", True)]),
    "game-3d-arena-v1": ("shooter", 37, [
        (1, "up", True), (1, "attack", True), (2, "attack", False), (11, "up", False),
        (11, "right", True), (36, "right", False), (36, "attack", True), (37, "restart", True)]),
}
METHODS = {
    "project-read-v1": ["state.get"],
    "project-stale-v1": ["session.snapshot", "edit.apply"],
    "live-stale-v1": ["session.snapshot", "debug.pause", "debug.step"],
    **{name: ["game.run", "game.replay"] for name in GAMES},
}


class WorkflowError(Exception):
    def __init__(self, reason, status):
        super().__init__(reason)
        self.status = status


def check(valid, reason, status="failed"):
    if not valid:
        raise WorkflowError(reason, status)


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()


def units(data):
    return len(re.findall(r"[A-Za-z0-9_]+|[^A-Za-z0-9_]", data.decode()))


def rpc(session, method, params, writer="owner"):
    """Independent setup and observation, excluded from measured client calls."""
    data = encode(dict(jsonrpc="2.0", id=1, method=method, params=params))
    with socket.socket(socket.AF_UNIX) as peer:
        peer.settimeout(20)
        peer.connect(str(session / "rpc.sock"))
        peer.sendall((session / f"{writer}.grant").read_bytes() + struct.pack(">I", len(data)) + data)
        with peer.makefile("rb") as stream:
            size, = struct.unpack(">I", stream.read(4))
            check(0 < size <= 16_777_216, "invalid observation size")
            reply = json.loads(stream.read(size))
            check(reply["id"] == 1 and "error" not in reply, f"{method} observation failed")
            return reply["result"]


def recover(call, session):
    def rename(snap, name):
        return dict(PROJECT, target="project", expected_revision=snap["revision"],
                    content_generation=snap["content_generation"], idempotency_key=name,
                    commands=[dict(op="entity.rename", object=dict(object_id="root"), name=name)])

    snap = call("session.snapshot", PROJECT)
    rpc(session, "edit.apply", rename(snap, "Other"), "b")
    before = rpc(session, "session.snapshot", PROJECT)
    error = call("edit.apply", rename(snap, "Stale"), "conflict.stale_revision")
    details = error["details"]
    check(details["expected"] == 0 and details["current"] == 1
          and details["changed_paths"] == ["scene-main/root/name"], "inaccurate stale diagnostic")
    fresh = call("session.snapshot", PROJECT)
    check(fresh == before and fresh["objects"][0]["name"] == "Other", "rejection changed scene")
    receipt = call("edit.apply", rename(fresh, "Door"))
    after = rpc(session, "session.snapshot", PROJECT)
    log = rpc(session, "transaction.list", dict(PROJECT, after_sequence=0))
    check(after["revision"] == receipt["revision"] == len(log["events"]) == 2
          and receipt["transaction_id"] == log["events"][-1]["transaction_id"]
          and after["cursor"] == receipt["cursor"] == log["cursor"]
          and after["objects"][0]["name"] == "Door", "commit or journal mismatch")


def live(call, session):
    def pins(snapshot, key):
        return dict(WORLD, expected_revision=snapshot["revision"], expected_observation=snapshot["observation"],
                    content_generation=snapshot["content_generation"], idempotency_key=key)

    start = call("session.snapshot", WORLD)
    pause = call("debug.pause", pins(start, "pause"))
    call("debug.step", pins(start, "stale"), "conflict.stale_observation")
    fresh = call("session.snapshot", WORLD)
    check(pause["paused"] and fresh == pause and start["tick"] == pause["tick"], "stale step changed world")
    step = call("debug.step", pins(fresh, "step"))
    after = rpc(session, "session.snapshot", WORLD)
    check(after["paused"] and after["observation"] == step["observation"]
          and all(after[name] == start[name] + 1 for name in ("tick", "gameplay_ticks", "physics_ticks")),
          "expected one paused tick")


def play(call, fixture, out):
    genre, ticks, controls = GAMES[fixture]
    inputs = [dict(tick=n, action=a, pressed=p) for n, a, p in controls]
    pins = dict(project_id="p-demo", expected_revision=0, content_generation="cg-1")
    result = call("game.run", dict(pins, genre=genre, seed=101, inputs=inputs, ticks=ticks, capture=genre == "shooter"))
    recording = result["recording"]
    rows = recording["ticks"]
    check(recording["manifest"]["source_revision"] == fixture and len(rows) == ticks, "wrong fixture or duration")
    artifacts = {"recording.json": encode(recording)}
    if genre == "roguelike":
        state = result["checkpoint"]["snapshot"]["state"]
        check(rows[59]["state"]["exit_open"] and state["room"] == 2 and state["loot"] == 1
              and not state["key"] and state["health"] < 3, "room goal missed")
    else:
        check(rows[0]["events"][0]["target"] == "pillar" and rows[35]["state"]["enemy_health"] == 0
              and rows[36]["sample"]["reset"] == "Correction", "arena goal missed")
        frame = base64.b64decode(result["ppm_base64"], validate=True)
        check(digest(frame) == recording["capture"]["hash"], "frame hash mismatch")
        artifacts["frame.ppm"] = frame
    replay = call("game.replay", dict(pins, recording=recording))
    check(replay["recording"] == recording and replay["checkpoint"]["hash"] == result["checkpoint"]["hash"]
          and replay["ppm_base64"] == result["ppm_base64"], "replay diverged")
    if out:
        out.mkdir(mode=0o700)
        for name, data in artifacts.items():
            with os.fdopen(os.open(out / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as file:
                file.write(data)
    return {name: digest(data) for name, data in artifacts.items()}


def workflow(args, client, session, report, out):
    writer = "debug" if args.task == "live-stale-v1" else "owner"
    grant = session / f"{writer}.grant"

    def call(method, params, expected=None):
        payload = encode(params)
        started = perf_counter_ns()
        proc = subprocess.run([client, "--endpoint", grant, "--json", method, "-"],
                              input=payload, capture_output=True, timeout=30)
        elapsed = perf_counter_ns() - started
        doc = json.loads(proc.stdout)
        check(doc["operation"] == method and doc["id"] == doc["cli_version"] == 1, "bad CLI envelope")
        error = doc.get("error", {}).get("data", {})
        report["calls"].append(dict(method=method, exit=proc.returncode, elapsed_ns=elapsed,
                                    input_bytes=len(payload), output_bytes=len(proc.stdout),
                                    input_units=units(payload), output_units=units(proc.stdout),
                                    recovery=any(c["exit"] for c in report["calls"]),
                                    hint=bool(doc.get("next_action"))))
        check(error.get("code") == expected and proc.returncode == (3 if expected else 0),
              f"{method} unexpected result (exit {proc.returncode})")
        if expected:
            report["calls"][-1]["diagnostic"] = expected
            return error
        return doc["result"]

    query = dict(projection=["summary", "params", "result", "errors"], max_bytes=1_048_576)
    if args.catalog == "compact":
        query["ids"] = METHODS[args.task]
    catalog = call("control.discover", query)
    entries = {e["id"]: e for e in catalog["entries"]}
    check(not catalog["next"], "catalog truncated, use --catalog compact", "incomplete")
    check(all(method in entries for method in METHODS[args.task]), "required method unavailable", "unsupported")
    report["catalog_revision"] = catalog["revision"]
    if args.task == "project-read-v1":
        root = call("state.get", dict(PROJECT, object_id="root"))
        check(root == rpc(session, "session.snapshot", PROJECT)["objects"][0], "read mismatch")
    elif args.task == "project-stale-v1":
        recover(call, session)
    elif args.task == "live-stale-v1":
        live(call, session)
    else:
        report["artifacts"] = play(call, args.task, out)


def trial(args, client, server, report, out):
    with tempfile.TemporaryDirectory(prefix="ux-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        session = root / "s"
        command = [server, "--session", session, "--project", root / "project.db"]
        if args.task == "live-stale-v1":
            command.append("--disposable")
        with subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL) as process:
            try:
                check(select.select([process.stdout], [], [], 20)[0] and process.stdout.readline() == b"ready\n",
                      "service did not start, check local socket access", "incomplete")
                workflow(args, client, session, report, out)
                rpc(session, "server.stop", {})
                check(process.wait(timeout=10) == 0, "service shutdown failed")
            finally:
                if process.poll() is None:
                    process.kill()


def summarize(runs):
    distributions = {}
    for key in ("elapsed_ns", "input_units", "output_units"):
        totals = sorted(sum(c[key] for c in run["calls"]) for run in runs)
        distributions[key] = {f"p{p}": totals[math.ceil(len(totals) * p / 100) - 1] for p in (50, 90, 95, 99)}
        distributions[key]["max"] = totals[-1]
    return distributions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=METHODS, default="project-stale-v1", help="default: %(default)s")
    parser.add_argument("--catalog", choices=("compact", "full"), default="compact", help="select task methods or all")
    parser.add_argument("--repeat", type=int, default=1, help="fresh projects to run (default: 1)")
    parser.add_argument("--out", type=Path, help="new directory for game recordings and any captured frame")
    parser.add_argument("--bin-dir", type=Path, default=os.environ.get("ICHOR_BIN_DIR", "build"))
    args = parser.parse_args()
    if args.repeat < 1 or (args.out and args.task not in GAMES):
        parser.error("--repeat must be positive and --out requires a game task")
    debug = args.task == "live-stale-v1"
    client = args.bin_dir.resolve() / ("ichor-debug" if debug else "ichor")
    server = args.bin_dir.resolve() / ("ichord-dev" if debug else "ichord")
    result = dict(version=1, task=args.task, catalog=args.catalog, requested=args.repeat,
                  tokenizer="ascii-word-or-single-code-point-v1", thresholds=None, runs=[])
    try:
        result["binaries"] = {p.name: digest(p.read_bytes()) for p in (client, server)}
        if args.out:
            args.out.mkdir(mode=0o700)
        for index in range(args.repeat):
            run = {"calls": []}
            result["runs"].append(run)
            trial(args, client, server, run, args.out / str(index + 1) if args.out else None)
        result.update(status="succeeded", distributions=summarize(result["runs"]))
    except (OSError, subprocess.SubprocessError, struct.error, KeyError, IndexError, TypeError, ValueError) as exc:
        result.update(status="incomplete", reason=type(exc).__name__)
    except WorkflowError as exc:
        result.update(status=exc.status, reason=str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
