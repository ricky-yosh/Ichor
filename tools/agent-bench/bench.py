"""Run a single Ichor agent workflow against a disposable local project."""

import argparse
import base64
from contextlib import contextmanager, nullcontext
import json
import os
from pathlib import Path
import platform
import select
import socket
import struct
import subprocess
import tempfile
from time import get_clock_info, perf_counter_ns

import agent_report as ux
from agent_report import digest, encode
import evidence


PROJECT = dict(project_id="p-demo", scene_id="scene-main")
WORLD = dict(target="world", world_id="w4")
GAMES = {
    "game-2d-room-v1": ("roguelike", 62, [(1, "right", True), (60, "interact", True)]),
    "game-3d-arena-v1": ("shooter", 37, [
        (1, "up", True), (1, "attack", True), (2, "attack", False), (11, "up", False),
        (11, "right", True), (36, "right", False), (36, "attack", True), (37, "restart", True)]),
}
STEPS = {
    "project-read-v1": ["state.get"],
    "project-stale-v1": ["session.snapshot", "edit.apply", "session.snapshot", "edit.apply"],
    "live-stale-v1": ["session.snapshot", "debug.pause", "debug.step", "session.snapshot", "debug.step"],
    **{name: ["game.run", "game.replay"] for name in GAMES},
}


class WorkflowError(Exception):
    def __init__(self, reason, status):
        super().__init__(reason)
        self.status = status


def check(valid, reason, status="failed"):
    if not valid:
        raise WorkflowError(reason, status)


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
    return after, log


def live(call, session):
    def pins(snapshot, key):
        return dict(WORLD, expected_revision=snapshot["revision"], expected_observation=snapshot["observation"],
                    content_generation=snapshot["content_generation"], idempotency_key=key)

    start = call("session.snapshot", WORLD)
    pause = call("debug.pause", pins(start, "pause"))
    # A command receipt has a trace ID. Compare two independent snapshot
    # reads for the unchanged-world assertion instead of stripping fields.
    before = rpc(session, "session.snapshot", WORLD)
    check(before["paused"] and before["observation"] == pause["observation"]
          and before["tick"] == start["tick"], "pause did not retain the current tick")
    rejected = call("debug.step", pins(start, "stale"), "conflict.stale_observation")
    check(rejected["details"]["current_observation"] == pause["observation"], "wrong current observation")
    fresh = call("session.snapshot", WORLD)
    check(fresh == before, "stale step changed world")
    step = call("debug.step", pins(fresh, "step"))
    after = rpc(session, "session.snapshot", WORLD)
    check(after["paused"] and after["observation"] == step["observation"]
          and all(after[name] == start[name] + 1 for name in ("tick", "gameplay_ticks", "physics_ticks")),
          "expected one paused tick")
    return after, step


def play(call, fixture, report):
    genre, ticks, controls = GAMES[fixture]
    inputs = [dict(tick=n, action=a, pressed=p) for n, a, p in controls]
    pins = dict(project_id="p-demo", expected_revision=0, content_generation="cg-1")
    result = call("game.run", dict(pins, genre=genre, seed=101, inputs=inputs, ticks=ticks, capture=genre == "shooter"))
    recording = result["recording"]
    rows = recording["ticks"]
    manifest = recording["manifest"]
    check(manifest["source_revision"] == fixture and manifest["project_id"] == pins["project_id"]
          and manifest["revision"] == 0 and manifest["content_generation"] == pins["content_generation"]
          and manifest["seed"] == 101 and manifest["hz"] == 60 and manifest["genre"] == genre
          and len(rows) == recording["count"] == ticks and recording["capture_required"] == (genre == "shooter")
          and recording["inputs"] == [dict(row, subtick=0) for row in inputs], "wrong fixture, pins or inputs")
    check(manifest["backend_revision"] and manifest["build_revision"] and manifest["initial_hash"]
          and result["checkpoint"]["hash"]
          and result["checkpoint"]["snapshot"]["manifest"] == manifest, "missing playback provenance", "incomplete")
    report["manifest_hash"] = digest(encode(manifest))
    artifacts = {"recording.json": encode(recording)}
    if genre == "roguelike":
        state = result["checkpoint"]["snapshot"]["state"]
        check(rows[59]["state"]["exit_open"] and state["room"] == 2 and state["loot"] == 1
              and not state["key"] and state["health"] < 3, "room goal missed")
    else:
        check(rows[0]["events"][0]["target"] == "pillar" and rows[35]["state"]["enemy_health"] == 0
              and rows[36]["sample"]["reset"] == "Correction", "arena goal missed")
        check(result.get("ppm_base64") and recording.get("capture"), "missing frame", "incomplete")
        frame = base64.b64decode(result["ppm_base64"], validate=True)
        check(digest(frame) == recording["capture"]["hash"], "frame hash mismatch")
        artifacts["frame.ppm"] = frame
    replay = call("game.replay", dict(pins, recording=recording))
    check(replay["recording"] == recording and replay["checkpoint"]["hash"] == result["checkpoint"]["hash"]
          and replay["ppm_base64"] == result["ppm_base64"], "replay diverged")
    report["provenance"] = {key: manifest[key] for key in (
        "source_revision", "revision", "content_generation", "seed", "hz", "build_revision", "backend_revision")}
    report["provenance"]["checkpoint"] = result["checkpoint"]["hash"]
    return artifacts


def workflow(args, client, session, report, transcript):
    writer = "debug" if args.task == "live-stale-v1" else "owner"
    grant = session / f"{writer}.grant"

    calls = report["calls"]
    start = None
    writes, reads = set(), set()

    def call(method, params, expected=None):
        nonlocal start
        payload = encode(params)
        started = perf_counter_ns()
        if start is None:
            start = started
        proc = subprocess.run([client, "--endpoint", grant, "--json", method, "-"],
                              input=payload, capture_output=True, timeout=30)
        ended = perf_counter_ns()
        doc = json.loads(proc.stdout)
        check(doc["operation"] == method and doc["id"] == doc["cli_version"] == 1, "bad CLI envelope")
        error = doc.get("error", {}).get("data", {})
        recovery = any(c["exit"] for c in calls)
        key = params.get("idempotency_key")
        read = (method, payload)
        phase = "discovery" if method == "control.discover" else "recovery" if recovery else "action"
        calls.append(dict(method=method, exit=proc.returncode, elapsed_ns=ended-started, end_ns=ended-start,
                          input_bytes=len(payload), output_bytes=len(proc.stdout), recovery=recovery, phase=phase,
                          hint=bool(doc.get("next_action")), retry=key in writes, redundant_read=read in reads,
                          accepted_mutation=bool(key) and key not in writes and proc.returncode == 0,
                          **ux.cost(method, params, doc, STEPS[args.task])))
        if key:
            writes.add(key)
            reads.clear()
        elif method in ("session.snapshot", "state.get"):
            reads.add(read)
        check(error.get("code") == expected and proc.returncode == (3 if expected else 0),
              f"{method} unexpected result (exit {proc.returncode})")
        if expected:
            calls[-1].update(diagnostic=expected, diagnosis=ux.diagnose(method, doc, expected))
        if transcript is not None:
            transcript.append(evidence.message(method, payload, proc.stdout, doc, expected))
        return error if expected else doc["result"]

    query = dict(projection=["summary", "params", "result", "errors"], max_bytes=1_048_576)
    if args.catalog == "compact":
        query["ids"] = list(dict.fromkeys(STEPS[args.task]))
    catalog = page = call("control.discover", query)
    entries = {}
    while True:
        check(page["digest"] == catalog["digest"] and page["revision"] == catalog["revision"],
              "catalog changed during discovery", "incomplete")
        for entry in page["entries"]:
            check(entry["id"] not in entries, "repeated catalog entry", "incomplete")
            entries[entry["id"]] = entry
        if not page["next"]:
            break
        check(page["entries"] and len(calls) < DISCOVERY_BUDGET, "discovery budget exhausted", "incomplete")
        page = call("control.discover", dict(query, cursor=page["next"]))
    check(all(method in entries for method in STEPS[args.task]), "required method unavailable", "unsupported")
    selected = {method: entries[method] for method in STEPS[args.task]}
    check(all({"params", "result", "errors", "version"} <= entry.keys() for entry in selected.values()),
          "missing operation schemas", "incomplete")
    report.update(catalog_revision=catalog["revision"], catalog_digest=catalog["digest"],
                  catalog_schema=digest(encode(selected)))
    if args.task in GAMES:
        return play(call, args.task, report)
    if args.task == "project-read-v1":
        outcome = call("state.get", dict(PROJECT, object_id="root"))
        snapshot = rpc(session, "session.snapshot", PROJECT)
        check(outcome == snapshot["objects"][0], "read mismatch")
    elif args.task == "project-stale-v1":
        snapshot, outcome = recover(call, session)
    else:
        snapshot, outcome = live(call, session)
    check(snapshot["project_id"] == PROJECT["project_id"] and snapshot["content_generation"] == "cg-1",
          "wrong fixture project or generation")
    report["provenance"] = dict(revision=snapshot["revision"], content_generation=snapshot["content_generation"],
                                outcome_hash=digest(encode(outcome)))
    return {}


@contextmanager
def service(server, paused_door=False):
    with tempfile.TemporaryDirectory(prefix="ux-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        session = root / "s"
        command = [server, "--session", session, "--project", root / "project.db"]
        if paused_door:
            command.append("--disposable")
        with subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL) as process:
            try:
                check(select.select([process.stdout], [], [], 20)[0] and process.stdout.readline() == b"ready\n",
                      "service did not start, check local socket access", "incomplete")
                if paused_door:
                    project = rpc(session, "session.snapshot", PROJECT)
                    target = dict(target="world", world_id="play")
                    current = rpc(session, "session.snapshot", target)
                    opened = rpc(session, "world.open", dict(
                        target, **PROJECT, expected_revision=current["revision"],
                        expected_observation=current["observation"], content_generation=current["content_generation"],
                        expected_project_revision=project["revision"], project_content_generation=project["content_generation"],
                        fixture="paused-door", idempotency_key="open-fixture"))
                    check(opened["world_id"] == WORLD["world_id"] and opened["tick"] == 90,
                          "unexpected paused-door fixture", "incomplete")
                yield session
                rpc(session, "server.stop", {})
                check(process.wait(timeout=10) == 0, "service shutdown failed")
            finally:
                if process.poll() is None:
                    process.kill()


def trial(args, client, server, report, transcript):
    with service(server, paused_door=args.task == "live-stale-v1") as session:
        return workflow(args, client, session, report, transcript)


DISCOVERY_BUDGET = 32
IO_ERRORS = (OSError, subprocess.SubprocessError, struct.error, KeyError, IndexError, TypeError, ValueError, AttributeError)


def fixture(task):
    spec = dict(id=task, revision=1, project=PROJECT, generation="cg-1", actions=STEPS[task],
                discovery_budget=DISCOVERY_BUDGET, artifacts=[], oracle="independent-snapshot-v1")
    if task == "live-stale-v1":
        spec.update(revision=2, world=WORLD, setup="paused-door", initial_tick=90, oracle="paused-tick-v1")
    if task == "project-stale-v1":
        spec.update(oracle="rename-and-journal-v1")
    if task in GAMES:
        genre, ticks, controls = GAMES[task]
        spec.update(genre=genre, ticks=ticks, controls=[list(c) for c in controls], seed=101,
                    hz=60, initial_revision=0, artifacts=["recording.json"], oracle="game.replay")
        if genre == "shooter":
            spec["artifacts"].append("frame.ppm")
    return spec


def registration(args, client, server):
    clock = get_clock_info("perf_counter")
    profile = dict(transport="local-unix", diagnostics="default", warmups=0, processes="fresh",
                   system=platform.system(), release=platform.release(), machine=platform.machine(),
                   processor=platform.processor(), cpus=os.cpu_count(), python=platform.python_version(),
                   clock=clock.implementation, resolution_s=clock.resolution)
    source = [Path(f).read_bytes() for f in (__file__, ux.__file__, evidence.__file__)]
    return dict(version=2, task=args.task, fixture=fixture(args.task), catalog=args.catalog,
                requested=args.repeat, raw_requested=bool(args.evidence), tokenizer=ux.TOKENIZER,
                adapter=digest(b"\0".join(source)), thresholds=ux.THRESHOLDS, allowlist=ux.ALLOWLIST,
                profile=profile, binaries={p.name: digest(p.read_bytes()) for p in (client, server)})


def exercise(args, client, server, report, folder):
    for n in range(1, args.repeat + 1):
        run = dict(calls=[], files={}, status="incomplete")
        report["runs"].append(run)
        transcript = [] if args.evidence else None
        try:
            artifacts = trial(args, client, server, run, transcript)
            check([c["method"] for c in run["calls"] if c["phase"] != "discovery"] == STEPS[args.task],
                  "unexpected workflow")
            check(sorted(artifacts) == sorted(report["fixture"]["artifacts"]) and all(artifacts.values()),
                  "missing artifact", "incomplete")
            run["artifacts"] = {k: digest(v) for k, v in artifacts.items()}
            if transcript is not None:
                artifacts["conversation.jsonl"] = b"".join(transcript)
            if folder is not None:
                with evidence.directory(str(n), folder, create=True) as sub:
                    for name, data in artifacts.items():
                        evidence.write(sub, name, data)
                        run["files"][f"{n}/{name}"] = digest(data)
            run["status"] = "succeeded"
        except WorkflowError as exc:
            run["status"] = exc.status
            raise
        finally:
            run["metrics"] = ux.totals(run["calls"])


def finish(report):
    runs = report["runs"]
    report.update(ux.summarize(runs, report["fixture"]["artifacts"]))
    missing = []
    if len(runs) != report["requested"]:
        missing.append("unexecuted runs")
    if any(not r.get("provenance") or not r.get("catalog_schema") or not r.get("catalog_digest")
           or "catalog_revision" not in r or (report["task"] in GAMES and not r.get("manifest_hash")) for r in runs):
        missing.append("provenance")
    if any(not r.get("calls") or "useful_ratio" not in r["metrics"] or "first_useful_ns" not in r["metrics"]
           for r in runs):
        missing.append("token or latency evidence")
    if report["task"].endswith("stale-v1") and report["rates"]["diagnosis"]["n"] != len(runs):
        missing.append("diagnosis")
    if any(not r.get("files", {}).get(f"{n}/conversation.jsonl") for n, r in enumerate(runs, 1)):
        missing.append("raw conversations")
    if any(not all(r.get("files", {}).get(f"{n}/{k}") for k in report["fixture"]["artifacts"])
           for n, r in enumerate(runs, 1)):
        missing.append("retained game artifacts")
    if report["requested"] < ux.THRESHOLDS["minimum_runs"]:
        missing.append("provisional sample size")
    report.update(missing=missing, qualification="incomplete" if missing else "threshold_pending")
    report["observations"] = ux.targets(report)


def compare_files(paths):
    reports, missing = [], []
    for label, path in zip(("reference", "candidate"), paths):
        with evidence.directory(path.parent) as folder:
            doc = json.loads(evidence.read(folder, path.name))
            check(doc["version"] == 2 and doc["fixture"] == fixture(doc["task"])
                  and doc["catalog"] in ("compact", "full") and type(doc["requested"]) is int and doc["requested"] > 0
                  and doc["tokenizer"] == ux.TOKENIZER and doc["thresholds"] == ux.THRESHOLDS
                  and doc["allowlist"] == ux.ALLOWLIST, "unknown fixture or accounting revision", "incompatible")
            registration = {k: doc[k] for k in ("version", "task", "fixture", "catalog", "requested", "raw_requested",
                                                "tokenizer", "adapter", "thresholds", "allowlist", "profile", "binaries")}
            check(digest(encode(registration)) == doc["registration"], "registration mismatch", "incompatible")
            for run in doc["runs"]:
                run["metrics"] = ux.totals(run["calls"])
                if run["status"] == "succeeded":
                    check([c["method"] for c in run["calls"] if c["phase"] != "discovery"] == STEPS[doc["task"]]
                          and run["metrics"]["discovery"]["requests"] > 0, "missing fixture calls", "incomplete")
            finish(doc)
            for gap in sorted(set(doc["missing"] + evidence.gaps(folder, doc))):
                missing.append(f"{label}: {gap}")
            doc["report_hash"] = digest(encode(doc))
            reports.append(doc)
    return ux.compare(*reports, missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=STEPS, default="project-stale-v1", help="default: %(default)s")
    parser.add_argument("--catalog", choices=("compact", "full"), default="compact", help="select task methods or all")
    parser.add_argument("--repeat", type=int, default=1, help="fresh projects to run (default: 1)")
    parser.add_argument("--bin-dir", type=Path, default=os.environ.get("ICHOR_BIN_DIR", "build"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="new directory for game recordings and any captured frame")
    mode.add_argument("--evidence", type=Path, help="new private directory including raw public fixture conversations")
    mode.add_argument("--compare", nargs=2, type=Path, metavar=("REFERENCE", "CANDIDATE"), help="compare saved reports offline")
    args = parser.parse_args()
    if args.repeat < 1 or (args.out and args.task not in GAMES):
        parser.error("--repeat must be positive and --out requires a game task")
    result = dict(status="incomplete", qualification="incomplete", runs=[])
    try:
        if args.compare:
            result = compare_files(args.compare)
        else:
            debug = args.task == "live-stale-v1"
            client = args.bin_dir.resolve() / ("ichor-debug" if debug else "ichor")
            server = args.bin_dir.resolve() / ("ichord-dev" if debug else "ichord")
            spec = registration(args, client, server)
            result.update(spec, registration=digest(encode(spec)))
            output = args.out or args.evidence
            with evidence.directory(output, create=True) if output else nullcontext() as folder:
                if args.evidence:
                    evidence.write(folder, "registration.json", encode(spec))
                try:
                    exercise(args, client, server, result, folder)
                    result.update(status="succeeded")
                except WorkflowError as exc:
                    result.update(status=exc.status, reason=str(exc))
                except IO_ERRORS as exc:
                    result.update(status="incomplete", reason=type(exc).__name__)
                finish(result)
                if args.evidence:
                    evidence.write(folder, "report.json", encode(result))
    except WorkflowError as exc:
        result.update(status=exc.status, reason=str(exc))
    except IO_ERRORS as exc:
        result.update(status="incomplete", qualification="incomplete", reason=type(exc).__name__)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("succeeded", "threshold_pending") else 1


if __name__ == "__main__":
    raise SystemExit(main())
