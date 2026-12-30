"""Recheck retained local measurements. A matching archive cannot approve a target."""
import hashlib
import json
from pathlib import Path
import re
import stat
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "PROGRESS/tools"))
from contract_definitions import parse_definitions

PLAN = json.loads((Path(__file__).parent / "manifest.json").read_bytes())
HASH = re.compile("sha256:[a-f0-9]{64}")
TIMINGS = ("playback_ns", "extract_ns", "submit_ns", "software_complete_ns")


def digest(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def files(directory):
    return {str(p.relative_to(directory)): digest(p) for p in sorted(directory.rglob("*")) if p.is_file()}


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def require_native(result, selected):
    """The delivery fixtures are unseeded. Every case must have run once."""
    count = len(selected)
    require(count > 0 and result["ok"] is True and result["exit_code"] == 0
            and result["picked"] == result["executed"] == result["passed"] == count
            and all(result[k] == 0 for k in ("failed", "skipped", "cached", "refused", "omitted")),
            f"expected {count} fresh native test executions")
    require(len(result["choices"]) == count
            and selected == {item["name"]: item["cases"] for item in result["choices"]}, "test selection drift")
    for item in result["choices"]:
        obs = item["observation"]
        require(obs["engine"] == "native" and obs["stop"] == "Complete" and obs["budget_reached"] is False
                and obs["ran"] == item["cases"] == 1 and item["cached"] is False, "missing native result")


def owners():
    paths = ["docs/architecture/delivery/qualification-design.md", "docs/architecture/performance-design.md"]
    definitions = parse_definitions((path, (ROOT / path).read_text()) for path in paths)
    if set(definitions) != set(PLAN["assertions"]):
        raise ValueError("fixture and QUAL/PERF owner IDs disagree")
    return {key: {"owner_source": path, "definition_digest": "sha256:" + hashlib.sha256(row.encode()).hexdigest()}
            for key, [(path, row)] in definitions.items()}


def distribution(values):
    ordered = sorted(values)
    middle = statistics.median(ordered)
    result = {f"p{p}": ordered[(p * len(values) - 1) // 100] for p in (50, 95, 99)}
    return dict(result, count=len(values), max=ordered[-1],
                mad=statistics.median(abs(value - middle) for value in ordered))


def valid_metric(n):
    return type(n) is int and n > 0


def measures(fixture, samples):
    policy = PLAN["sampling"]
    request = fixture["request"]
    if len(samples) != policy["warmup"] + policy["repeats"]:
        raise ValueError("wrong number of raw samples")
    for row in samples:
        expected = {key: request[key] for key in ("project_id", "content_generation", "genre", "seed")}
        expected.update(source_revision=fixture["id"], revision=request["expected_revision"],
                        backend_revision=PLAN["adapters"]["physics"], hz=PLAN["clock"]["simulation_hz"],
                        build_revision=f"ichor.playback/v1/blood-{PLAN['compiler']}")
        if (any(row["manifest"][key] != value for key, value in expected.items())
                or row["ticks"] != request["ticks"] or row["adapter"] != PLAN["adapters"]["render"]
                or not set(request["required"]).issubset(row["manifest"]["capabilities"])):
            raise ValueError("fixture, adapter or settings drift")
        if not valid_metric(row["playback_allocations"]):
            raise ValueError("missing or invalid playback allocation count")
        durations = [row[k] for k in TIMINGS] + row["physics_ns"]
        if len(row["physics_ns"]) != 8 or any(type(n) is not int or n < 0 for n in durations):
            raise ValueError("invalid CPU timings")
        if not all(HASH.fullmatch(row[key]) for key in ("checkpoint", "audio", "frame_hash")):
            raise ValueError("missing gameplay or render digest")
    kept = samples[policy["warmup"]:]
    stats = {"playback_allocations": distribution([s["playback_allocations"] for s in kept])}
    for key in TIMINGS + ("physics_ns",):
        values = [n for s in kept for n in s[key]] if key == "physics_ns" else [s[key] for s in kept]
        # A measured zero is below resolution, never a zero-cost operation.
        stats[key] = distribution(values) if all(values) else None
    for key in ("rss_after_bytes", "peak_rss_bytes"):
        values = [s[key] for s in kept]
        stats[key] = distribution(values) if all(map(valid_metric, values)) else None
    return stats


def performance(out, env, results, metrics):
    memory, parity, quality = True, True, True
    clocks = metrics["timing_lanes"] = {}
    for key in TIMINGS + ("physics_ns",):
        meta = env["timing_lanes"][key]
        expected = dict(PLAN["clock"], resolution_ns=env["resolution_ns"], device=env["device"])
        available = (meta == expected and valid_metric(meta["resolution_ns"]) and bool(meta["device"]))
        clocks[key] = dict(meta, available=available)
    clocks["gpu_completion_ns"] = {"available": False, "reason": "excluded, software adapter"}
    clocks["game_tick_ns"] = {"available": False, "reason": "playback duration includes other work"}
    for fixture in PLAN["fixtures"]:
        identity = fixture["id"]
        rows = {}
        stats = {}
        for mode in PLAN["sampling"]["modes"]:
            rows[mode] = json.loads((out / f"{identity}-{mode}.json").read_bytes())
            stats[mode] = measures(fixture, rows[mode])
            for key in TIMINGS + ("physics_ns",):
                if stats[mode][key] is None:
                    clocks[key]["available"] = False
            memory &= all(stats[mode][key] is not None for key in ("rss_after_bytes", "peak_rss_bytes"))
        reference = rows["native"][0]
        for mode, samples in rows.items():
            for sample in samples:
                tokens = ("manifest", "ticks", "checkpoint", "audio", "events")
                parity &= (all(sample[key] == reference[key] for key in tokens)
                           and sample["pending"] is False
                           and (mode == "fallback" or sample["frame_hash"] == reference["frame_hash"]))
                if mode == "trace":
                    parity &= valid_metric(sample["capture_bytes"]) and bool(HASH.fullmatch(sample["capture_hash"]))
                else:
                    parity &= sample["capture_bytes"] == 0 and sample["capture_hash"] == ""
                expected = ("neural", "spatial", "neural unavailable, using native spatial") if mode == "fallback" else (
                    "native", "native", "")
                quality &= (sample["requested"], sample["effective"], sample["fallback"]) == expected
        lane = "portable-2d" if fixture["request"]["genre"] == "roguelike" else "portable-3d"
        results[lane] = "pass" if set(fixture["events"]).issubset(reference["events"]) else "fail"
        trace, native = stats["trace"]["playback_ns"], stats["native"]["playback_ns"]
        stats["trace_minus_native_p50_ns"] = trace["p50"] - native["p50"] if trace and native else None
        metrics[identity] = stats
    results["capture-parity"] = "pass" if parity and clocks["playback_ns"]["available"] else "incomplete" if parity else "fail"
    results["spatial-fallback"] = "pass" if quality else "fail"
    results["resident-samples"] = "pass" if memory else "incomplete"
    results["raw-samples"] = "pass" if env["device"] else "incomplete"
    complete = all(clocks[key]["available"] for key in TIMINGS + ("physics_ns",))
    results["cpu-lanes"] = "pass" if complete else "incomplete"


def package_snapshot(directory):
    return target_snapshot(directory, "ichor.mac.local.1", PLAN["package_target"])


def target_snapshot(directory, package_format, target):
    names = set(PLAN["package_files"])
    entries = list(directory.iterdir())
    if names - {p.name for p in entries}:
        raise ValueError("incomplete retained package tree")
    if len(entries) != len(names) or not all(stat.S_ISREG(p.lstat().st_mode) for p in entries):
        raise AssertionError("package must contain exactly the five declared regular files")
    manifest = json.loads((directory / "manifest.json").read_bytes())
    build = manifest["build"]
    if (manifest["format"] != package_format or build["target"] != target
            or build["profile"] != PLAN["build"] or build["symbol_digest"]
            or build["content_generation"] != manifest["content_generation"]):
        raise AssertionError("wrong package or build profile")
    hashes = {p.name: (digest(p).split(":")[1], p.stat().st_size, stat.S_IMODE(p.stat().st_mode)) for p in entries}
    declared = {e["name"]: (e["hash"], e["bytes"]) for e in manifest["entries"]}
    if (len(declared) != len(manifest["entries"])
            or declared != {p: h[:2] for p, h in hashes.items() if p != "manifest.json"}
            or hashes["game"][0] != build["build_digest"] or not hashes["game"][2] & 0o100):
        raise AssertionError("payload hashes, lengths or game mode disagree")
    return manifest, hashes


def package_comparison(first, second):
    # Never normalize a differing input into a matching package. This profile
    # drops no fields and checks the runnable mode and raw bytes as well.
    def inputs(manifest):
        head = {key: manifest[key] for key in ("engine_revision", "revision", "project_snapshot",
                                                "content_generation", "roots")}
        build = {key: manifest["build"][key] for key in ("project_id", "source_digest", "toolchain",
                                                          "toolchain_digest", "target", "profile", "catalog_digest")}
        return head, build, [p["recipe"] for p in manifest["products"]]
    if inputs(first[0]) != inputs(second[0]):
        return "incomplete"
    return "pass" if first == second else "fail"


def staged_builds(log):
    builds = [item for item in log if item.get("method") == "code.build" and item["result"]]
    keys = [entry["params"]["idempotency_key"] for entry in builds]
    # The independent installed-scene journey also builds two releases.
    # They must never be counted as the reproducibility comparison.
    if keys[:2] == ["build-vault-build", "build-vault-upgrade"]:
        keys, builds = keys[2:], builds[2:]
    if keys != ["build-a", "build-repeat", "build-b"]:
        raise ValueError("three fresh compiler invocations required")
    return builds


def installed_ticks(log, a, b):
    ticks = [r for r in log if r["event"] == "tick"]
    if [r["package"] for r in ticks] != [a] * 3 + [b] * 3 + [a] * 3:
        raise ValueError("missing installed fixed-tick run")
    for index, tick in enumerate(ticks):
        stride = 2 if tick["package"] == b else 1
        step = index % 3
        action = (1, -1, 3)[step]
        before = {"tick": step, "x": (0, stride, 0)[step], "y": 0, "action": action}
        after = {"tick": step + 1, "x": (stride, 0, 0)[step], "y": int(step == 2), "action": action}
        if (tick["before"] != before or tick["after"] != after
                or any(type(v) is not int for side in ("before", "after") for v in tick[side].values())):
            raise AssertionError("installed fixed-tick result diverged")


def installation_history(log, a, b):
    """Tie the update, rollback and reinstall receipts to the same player directory."""
    rows = [row for row in log if row["event"] == "installer"]
    if not rows or a == b:
        return False
    last = rows[-1]
    home = last["args"][1]
    if (not home or last["args"] != ["uninstall", home, b] or "error" in last
            or last["result"] != {"installed": False, "saves": "retained"}
            or last["result"]["installed"] is not False):
        return False
    observed, steps = [], []
    for row in rows[:-1]:
        verb, target, *args = row["args"]
        if target != home or verb not in ("install", "use", "rollback", "uninstall"):
            continue
        receipt = row["result"]
        error = row.get("error")
        if not isinstance(receipt, dict) or error != receipt.get("code"):
            return False
        requested = args[1] if verb == "install" else args[0]
        observed.append((verb, len(row["args"]), requested, error, receipt.get("package_hash")))
        steps.append(row)
    if observed != [
        ("install", 4, a, None, a),
        ("install", 4, b, "export.hash", None),
        ("install", 4, b, "save.migration", None),
        ("install", 5, b, "save.reference", None),
        ("install", 5, b, None, b),
        ("use", 5, b, None, b),
        ("use", 5, b, "install.stale", None),
        ("rollback", 3, b, None, a),
        ("install", 4, b, None, b),
    ]:
        return False
    _, _, unmapped, invalid, mapped, spent, retry, _, reopened = steps
    return (unmapped["args"] == reopened["args"] == mapped["args"][:-1]
            and invalid["args"] == mapped["args"] and bool(mapped["args"][-1])
            and spent["args"] == retry["args"]
            and spent["args"][3] == mapped["result"]["save_hash"] != spent["result"]["save_hash"]
            and reopened["result"] == spent["result"])


def delivery(out, env, results, metrics):
    folder = out / "packages"
    log = [json.loads(line) for line in (folder / "delivery.jsonl").read_text().splitlines()]
    for index, item in enumerate(log):
        event = item["event"]
        if event == "unwind":
            ok = item["exit"] == 4 and item["removed"] is True and item["reopened"] is True
            results[event] = "pass" if ok else "fail"
        elif event == "server-stop" and index >= 1:
            stop = log[index - 1]
            ok = (item["exit"] == 0 and item["removed"] is True and stop["event"] == "rpc"
                  and stop["method"] == "server.stop" and stop["result"] is True)
            results[event] = "pass" if ok else "fail"
        elif event == "build-refused" and index >= 2:
            code = item["error"]
            assertion = {"build.toolchain": "missing-toolchain", "build.incompatible": "unsupported-module"}[code]
            failed, status = log[index - 2:index]
            ok = (failed["event"] == status["event"] == "rpc" and failed["method"] == "code.build"
                  and failed["error"] == code and failed["status"] == 1 and failed["result"] is None
                  and status["method"] == "code.status" and status["result"]["active"] is None
                  and status["result"]["candidate"] is None and item["published"] == []
                  and status["result"]["project_id"] == failed["params"]["project_id"]
                  and status["result"]["project_revision"] == failed["params"]["expected_revision"]
                  and status["result"]["source_digest"] == failed["params"]["source_digest"])
            results[assertion] = "pass" if ok else "fail"
        elif event == "no-publication" and index >= 1:
            rejected = log[index - 1]
            ok = (item["published"] == [] and rejected["event"] == "rpc" and rejected["method"] == "export.prepare"
                  and rejected["error"] == "export.build" and rejected["status"] == 1 and rejected["result"] is None)
            results[event] = "pass" if ok else "fail"
    try:
        snapshots = {key: package_snapshot(folder / key) for key in ("a", "repeat", "b")}
    except AssertionError:
        results["release-closure"] = "fail"
        raise
    builds = staged_builds(log)
    for (case, (manifest, hashes)), build in zip(snapshots.items(), builds):
        if (build["result"] != manifest["build"] or env["compiler"] != manifest["build"]["toolchain"]
                or "sha256:" + manifest["build"]["toolchain_digest"] != env["compiler_digest"]):
            raise ValueError(f"{case} stage does not belong to this compiler run")
        metrics[case] = {"package_hash": hashes["manifest.json"][0], "bytes": sum(h[1] for h in hashes.values())}
    comparison = package_comparison(snapshots["a"], snapshots["repeat"])
    results["same-inputs"] = "incomplete" if comparison == "incomplete" else "pass"
    results["same-manifest-and-files"] = comparison
    a, b = (metrics[key]["package_hash"] for key in ("a", "b"))
    try:
        installed_ticks(log, a, b)
    except AssertionError:
        results["headless-installed-ticks"] = "fail"
        raise
    results["headless-installed-ticks"] = "pass"
    if installation_history(log, a, b) and not (out / "delivery.error.json").exists():
        results["update-rollback-uninstall"] = "pass"
    for key in ("a", "b"):
        binary = (folder / key / "game").read_bytes()
        links = json.loads((out / ("links-" + key + ".json")).read_bytes())
        if (len(links) != 1 or links[0].strip().split()[0] != "/usr/lib/libSystem.B.dylib"
                or any(value in binary for value in (b"ichordev", b"ichorbench", b"pkg/verify", b"debug.enable",
                                                       b"fault.arm", b"test.trace", b"bt1_"))):
            results["release-closure"] = "fail"
            raise AssertionError(f"{key} unexpected dynamic dependency or development marker")
    if [r["package"] for r in log if r["event"] == "rejected-debug" and r["exit"] == 2] == [a, b, a]:
        results["release-closure"] = "pass"


def lifecycle(out, results):
    observed = json.loads((out / "lifecycle.json").read_bytes())
    expected = {"required-render-refusal": observed["rejected_required"] == "missing-capability:neural",
                "renderer-loss": observed["renderer_loss"] == "device-lost" and observed["invalidated"],
                "renderer-resume": observed["cancelled"] and observed["resumed"],
                "renderer-stop": observed["closed"], "audio-disconnect": observed["audio_lost"],
                "audio-resume": observed["audio_recovered"], "audio-stop": observed["audio_closed"]}
    results.update({name: "pass" if check is True else "fail" for name, check in expected.items()})


def make_report(out):
    results = {name: "incomplete" for names in PLAN["assertions"].values() for name in names}
    metrics = {}
    if any(path.is_symlink() for path in out.rglob("*")):
        raise ValueError("evidence must not contain symlinks")
    errors = {path.name: json.loads(path.read_bytes())["error"] for path in out.glob("*.error.json")}
    artifacts = files(out)
    artifacts.pop("summary.json", None)
    if "registration.json" in artifacts and "setup.error.json" not in artifacts:
        registration = json.loads((out / "registration.json").read_bytes())
        inputs = registration["procedures"]
        if (not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", registration["collector_revision"])
                or not {"workspace.blood", "package.lock", "integration/cleanup.sh"} <= inputs.keys()
                or not all(HASH.fullmatch(value) for value in inputs.values())
                or registration["profile"] != PLAN or registration["owners"] != owners()):
            raise ValueError("registration or owner definitions changed")
        if not all(HASH.fullmatch(registration["binaries"][name])
                   for name in ("ichor", "ichord", "ichor-install", "ichor-bench")):
            raise ValueError("missing executable identity")
        for check in (performance, delivery, lifecycle):
            try:
                if check == lifecycle:
                    lifecycle(out, results)
                else:
                    check(out, registration["env"], results, metrics)
            except (OSError, TypeError, KeyError, ValueError, IndexError, AssertionError) as exc:
                errors[check.__name__] = str(exc)
    outcomes = {}
    for key, assertions in PLAN["assertions"].items():
        values = {results[a] for a in assertions}
        outcomes[key] = "fail" if "fail" in values else "pass" if values == {"pass"} else "incomplete"
    return {"schema": "ichor.platform-observations/v1", "scope": PLAN["scope"], "artifacts": artifacts,
            "outcomes": outcomes, "assertions": results, "errors": errors, "metrics": metrics,
            "excluded": {lane: "unsupported" for lane in PLAN["excluded"]},
            "prerequisites": json.loads((out / "probes.json").read_bytes()) if "probes.json" in artifacts else None,
            "blockers": ["profile and release approval", "thresholds, baseline and variance pending",
                         "one adapter, no portability comparison", "driver and OS matrix", "retention and CI",
                         "independent build provenance", "physical device absence", "packaged runtime negotiation",
                         "packaged backend debug rejection", "isolated game tick timing"],
            "qualification": "failed" if "fail" in outcomes.values() else "incomplete",
            "retention_verified": False, "publication_allowed": False}


if __name__ == "__main__":
    root = Path(sys.argv[1])
    try:
        report = make_report(root)
        if report != json.loads((root / "summary.json").read_bytes()):
            raise ValueError("missing or changed evidence, rerun required")
    except (ValueError, KeyError, OSError) as exc:
        print(f"incomplete: {exc}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report["outcomes"], sort_keys=True))
    print("Target qualification:", report["qualification"])
    sys.exit(1 if report["qualification"] == "failed" else 2)
