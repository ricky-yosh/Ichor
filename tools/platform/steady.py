"""Run the isolated Linux headless repetition and interruption regression."""
import argparse
import json
import os
from pathlib import Path
import platform
import select
import shutil
import signal
import subprocess
import time

from check import HASH, PLAN, ROOT, digest, owners, save, valid_metric

HERE = Path(__file__).resolve().parent
PROFILE = json.loads((HERE / "steady.json").read_bytes())


class Regression(Exception):
    """An observed contradiction, distinct from missing evidence."""


def resident(pid):
    for line in Path(f"/proc/{pid}/smaps_rollup").read_text().splitlines():
        if line.startswith("Rss:"):
            _, value, unit = line.split()
            if unit == "kB" and int(value) > 0:
                return int(value) * 1024
    raise ValueError("live resident byte count unavailable")


def transition(child, sig, flag, code):
    child.send_signal(sig)
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        event = os.waitid(os.P_PID, child.pid, flag | os.WNOHANG)
        if event:
            if event.si_code != code or event.si_status != sig:
                raise Regression(f"unexpected {sig.name} transition")
            return event.si_status
        time.sleep(0.001)
    raise TimeoutError(f"missing {sig.name} transition")


def receive(child):
    # Exactly one line before each acknowledgement. Avoid an unbounded
    # readline if the child fails between a partial write and the barrier.
    deadline = time.monotonic() + 30
    data = bytearray()
    while len(data) < 8192:
        if not select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))[0]:
            raise TimeoutError("missing benchmark barrier")
        chunk = os.read(child.stdout.fileno(), 8192 - len(data))
        if not chunk:
            raise Regression("benchmark exited before acknowledgement")
        data.extend(chunk)
        if data.endswith(b"\n"):
            return data[:-1].decode()
    raise ValueError("oversized benchmark barrier")


def collect(bench, plan, out):
    with out.with_suffix(".stderr").open("xb") as errors, out.open("x") as log, subprocess.Popen(
        [bench, "steady", json.dumps(plan)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=errors, bufsize=0, env={"LC_ALL": "C", "TZ": "UTC"}
    ) as child:
        try:
            for index in range(1, plan["cycles"] + 1):
                for stage in PROFILE["stages"]:
                    line = receive(child)
                    record = dict(pid=child.pid, index=index, stage=stage)
                    if stage == "unloaded":
                        record["sample"] = json.loads(line)
                    elif line != stage:
                        raise Regression(f"expected {stage}, got {line!r}")
                    record["stop"] = transition(child, signal.SIGSTOP, os.WSTOPPED, os.CLD_STOPPED)
                    if stage == "unloaded":
                        record["rss_bytes"] = resident(child.pid)
                    record["resume"] = transition(child, signal.SIGCONT, os.WCONTINUED, os.CLD_CONTINUED)
                    print(json.dumps(record), file=log, flush=True)
                    child.stdin.write(b"+")
            output, _ = child.communicate(timeout=30)
            if child.returncode or output != b"complete\n":
                raise Regression("benchmark did not finish cleanly")
        finally:
            # A stopped child cannot respond to EOF. Reap this child only.
            if child.poll() is None:
                child.kill()
                child.wait()


def evaluate(records, fixture):
    expected_stages = PROFILE["stages"] * (PROFILE["warmup"] + PROFILE["repeats"])
    if [event["stage"] for event in records] != expected_stages:
        raise ValueError("incomplete interruption sequence")
    rows = []
    for event in records:
        if (not valid_metric(event["pid"]) or event["pid"] != records[0]["pid"] or event["index"] != len(rows) + 1
                or event["stop"] != signal.SIGSTOP or event["resume"] != signal.SIGCONT):
            raise ValueError("missing child stop or continuation")
        if event["stage"] == "unloaded":
            rows.append(dict(event["sample"], rss_bytes=event["rss_bytes"]))
    warmup = PROFILE["warmup"]
    request = fixture["request"]
    expected = dict(source_revision=fixture["id"], revision=request["expected_revision"],
                    backend_revision=PLAN["adapters"]["physics"], hz=60,
                    build_revision=f"ichor.playback/v1/blood-{PROFILE['compiler']}")
    for key in ("genre", "project_id", "content_generation", "seed"):
        expected[key] = request[key]
    empty = PROFILE["unloaded"]
    loaded = dict(bodies=PROFILE["fixtures"][fixture["id"]]["bodies"], voices=1, fences=1)
    for index, row in enumerate(rows, 1):
        if (row["index"] != index or any(row["manifest"][k] != v for k, v in expected.items())
                or not set(request["required"]).issubset(row["manifest"]["capabilities"])):
            raise ValueError(f"fixture drift at cycle {index}")
        if not valid_metric(row["rss_bytes"]) or not all(HASH.fullmatch(row[k]) for k in ("checkpoint", "audio", "frame")):
            raise ValueError(f"missing live RSS or digest at cycle {index}")
        if any(not isinstance(row[stage], dict) or any(type(n) is not int for n in row[stage].values())
               for stage in ("baseline", "loaded", "unloaded")):
            raise ValueError(f"invalid resource counts at cycle {index}")
        if (row["baseline"] != empty or row["loaded"] != loaded or row["unloaded"] != empty
                or any(row[k] != rows[0][k] for k in ("manifest", "checkpoint", "audio", "frame"))):
            raise Regression(f"resource counts or resumed output changed at cycle {index}")
    baseline = rows[warmup - 1]["rss_bytes"]
    limit = baseline + PROFILE["runtime_rss_allowance_bytes"]
    largest = max(row["rss_bytes"] for row in rows[warmup:])
    if largest > limit:
        raise Regression(f"post-unload RSS {largest} exceeds {limit} bytes")
    return dict(baseline_bytes=baseline, limit_bytes=limit, largest_unloaded_bytes=largest,
                repetitions=len(rows) - warmup, transitions=len(rows) * len(PROFILE["stages"]))


def register(bench, out):
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if version.split()[:2] != ["blood", PROFILE["compiler"]] or PROFILE["compiler"] != PLAN["compiler"]:
        raise ValueError(f"requires pinned Blood {PLAN['compiler']}")
    fixtures = {item["id"]: item for item in PLAN["fixtures"]}
    plans = {
        key: dict(request=dict(fixtures[key]["request"], capture=True), split_tick=spec["split_tick"],
                  cycles=PROFILE["warmup"] + PROFILE["repeats"])
        for key, spec in PROFILE["fixtures"].items()
    }
    inputs = [ROOT / "workspace.blood", ROOT / "package.lock", HERE / "manifest.json", HERE / "steady.json",
              HERE / "steady.py", HERE / "check.py", *(HERE / "bench").glob("*.blood"), *(ROOT / "engine").rglob("*.blood")]
    device = next((line for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), None)
    if not device:
        raise ValueError("missing CPU identity")
    env = dict(os=platform.platform(), compiler=version, compiler_digest=digest(Path(shutil.which("blood"))),
               python=platform.python_version(), driver="CPU software only", device=device)
    definitions = owners()
    registration = dict(profile=PROFILE, plans=plans, env=env, binary=digest(bench), adapters=PLAN["adapters"],
                        owners={key: definitions[key] for key in ("PERF-04", "QUAL-07")},
                        revision=subprocess.check_output(["git", "-C", ROOT, "rev-parse", "HEAD"], text=True).strip(),
                        sources={str(p.relative_to(ROOT)): digest(p) for p in inputs}, started_ns=time.time_ns())
    save(out / "registration.json", registration)
    return fixtures, registration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    bench = args.build.resolve() / "ichor-bench"
    report = dict(profile=PROFILE["id"], qualification="incomplete", results={})
    try:
        if f"{platform.system()} {platform.machine()}" != PROFILE["target"]:
            raise NotImplementedError("requires Linux x86_64")
        fixtures, registration = register(bench, out)
        for key, plan in registration["plans"].items():
            path = out / f"{key}.jsonl"
            collect(bench, plan, path)
            records = [json.loads(line) for line in path.read_text().splitlines()]
            report["results"][key] = evaluate(records, fixtures[key])
        if digest(bench) != registration["binary"]:
            raise ValueError("benchmark changed during run")
        report["outcome"] = "pass"
    except Regression as error:
        report.update(outcome="fail", error=str(error))
    except (PermissionError, NotImplementedError) as error:
        report.update(outcome="unsupported", error=str(error))
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        report.update(outcome="incomplete", error=str(error))
    save(out / "summary.json", report)
    print(json.dumps(report))
    return {"pass": 0, "fail": 1}.get(report["outcome"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
