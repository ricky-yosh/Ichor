"""Offline accounting for the public Ichor fixtures. No client or service launches."""

import base64
import hashlib
import json
import math
import random
import re


TOKENIZER = "ascii-word-or-single-code-point-v1"
TOKEN = re.compile(r"[A-Za-z0-9_]+|[^A-Za-z0-9_]")
FIELDS = {
    "control.discover": "revision entries.id entries.version entries.params entries.result entries.errors entries.requires",
    "state.get": "object_id name position revision",
    "session.snapshot": "project_id scene_id revision content_generation cursor objects.object_id objects.name "
                        "world_id observation tick paused gameplay_ticks physics_ticks",
    "edit.apply": "transaction_id revision content_generation changed_paths cursor",
    "debug.pause": "revision observation paused tick content_generation",
    "debug.step": "revision observation paused tick gameplay_ticks physics_ticks",
    "game.run": "recording.manifest recording.count recording.capture recording.inputs_hash checkpoint.hash "
                "checkpoint.snapshot.state",
    "game.replay": "recording.manifest recording.count recording.capture recording.inputs_hash checkpoint.hash",
}
ERROR_FIELDS = ("operation next_action error.data.code error.data.details.target error.data.details.expected "
                "error.data.details.current error.data.details.changed_paths error.data.details.current_observation "
                "error.data.details.current_revision error.data.details.expected_observation")
ALLOWLIST = dict(revision="useful-leaves-v1", status="provisional", result=FIELDS, error=ERROR_FIELDS)
THRESHOLDS = dict(revision="agent-ux-proposal-v1", status="pending", minimum_runs=30,
                  source="docs/architecture/tooling/agent-ux.md",
                  read=dict(output_tokens_p95_max=1200, requests_p95_max=4, success_min=.98),
                  recovery=dict(tokens_p95_max=1000, requests_p95_max=3, diagnosed_recovered_min=.95),
                  useful_ratio=dict(p50_min=.70, p05_min=.50), diagnosis_min=.98, detail_min=.95,
                  replay=dict(launch_tokens_p95_max=2000, provenance_min=1),
                  alerts=dict(token_growth=.20, recovery_growth=.20, success_drop=.10))


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True, allow_nan=False).encode()


def units(data):
    return sum(1 for _ in TOKEN.finditer(data.decode()))


def useful(doc, method, required):
    """Count each useful scalar span once. JSON punctuation always breaks an ASCII word."""
    paths = ERROR_FIELDS.split() if "error" in doc else ["result." + key for key in FIELDS[method].split()]
    seen = set()

    def visit(item, path):
        if isinstance(item, dict):
            if path == "result.entries" and item.get("id") not in required:
                return 0
            return sum(visit(value, f"{path}.{key}" if path else key) for key, value in item.items())
        if isinstance(item, list):
            return sum(visit(value, path) for value in item)
        if item is None or not any(path == p or path.startswith(p + ".") for p in paths):
            return 0
        scalar = encode(item)
        if (path, scalar) in seen:
            return 0
        seen.add((path, scalar))
        return units(scalar[1:-1] if isinstance(item, str) else scalar)

    return visit(doc, "")


def cost(method, params, doc, required):
    # Count the public call, never its local grant, shell syntax or subprocess metadata.
    request = encode(dict(method=method, params=params))
    result = doc.get("result", {}).copy()
    inline = {}
    for key in ("ppm_base64", "wav_base64", "data_base64", "image_base64"):
        if isinstance(result.get(key), str):
            data = base64.b64decode(result[key], validate=True)
            inline[key] = dict(encoded_bytes=len(result[key]), bytes=len(data), hash=digest(data))
            result[key] = ""
    visible = dict(doc, result=result) if inline else doc
    return dict(input_tokens=units(request), output_tokens=units(encode(visible)),
                useful_tokens=useful(visible, method, required), inline_artifacts=inline)


def mapping(value):
    return value if isinstance(value, dict) else {}


def uint(value):
    return type(value) is int and 0 <= value < 2**64


def stale_project(details):
    return (uint(details.get("expected")) and details["expected"] == 0
            and uint(details.get("current")) and details["current"] == 1
            and details.get("changed_paths") == ["scene-main/root/name"])


def stale_world(details):
    before = mapping(details.get("expected_observation"))
    after = mapping(details.get("current_observation"))
    for observation in (before, after):
        if not (uint(observation.get("sequence")) and uint(observation.get("tick")) and observation["tick"] == 90):
            return False
    return (before["sequence"] < after["sequence"] and uint(details.get("expected_revision"))
            and uint(details.get("current_revision")) and details["expected_revision"] <= details["current_revision"])


def expired(details):
    return details.get("world_id") == "w4" and details.get("retry") == "session.snapshot"


def invalid_edit(details):
    errors = details.get("diagnostics")
    if not isinstance(errors, list) or len(errors) != 1:
        return False
    error = mapping(errors[0])
    index = error.get("index")
    return (uint(index) and index == 1 and error.get("path") == "commands[1].value"
            and error.get("code") == "type.invalid")


def unsupported(details):
    return (details.get("fixture_id") == "3d-drop-stack-v1" and details.get("path") == "required"
            and details.get("profile") == details.get("expected") == "si-3d-v1"
            and details.get("adapter") == details.get("lane") == details.get("current") == "ichor.xpbd"
            and details.get("requirement") == "hinge-z"
            and details.get("retry") == "physics.inspect")


def missing_generation(details):
    return details.get("code") == "content.generation" and details.get("detail") == "cg-2-" + "0" * 64


def quality_miss(details):
    # The physics adapter serializes both measurements as decimal strings.
    values = [details.get(k) for k in ("expected", "current")]
    if not all(isinstance(v, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", v) for v in values):
        return False
    limit, observed = map(float, values)
    return (details.get("fixture_id") == "3d-drop-stack-v1" and details.get("lane") == "ichor.reference"
            and details.get("path") == "max_penetration" and limit == 0 < observed < math.inf
            and details.get("job_id") == "job-1" and details.get("requirement") == "maximum penetration in metres"
            and details.get("retry") == "physics.observe")


# CLI recovery is static. Match complete authorized advice, never a substring of untrusted prose.
SNAPSHOT = ("Read session.snapshot",
            "Read session.snapshot and review changed paths, revision, generation and observation before replanning.")
DIAGNOSES = {
    ("edit.apply", "conflict.stale_revision"): ("project", stale_project, SNAPSHOT),
    ("debug.step", "conflict.stale_observation"): ("world", stale_world, SNAPSHOT),
    ("world.observe", "cursor.expired"): ("world", expired, (
        "Discard partial pages and request a fresh snapshot or first page without the old cursor.",)),
    ("edit.apply", "validation.failed"): ("project", invalid_edit, (
        "Use --endpoint PATH help METHOD to check required parameters and target.",)),
    ("physics.benchmark", "capability.unsupported"): ("project", unsupported, (
        "Use physics.inspect to check the selected backend and required features against the fixture profile.",)),
    ("content.resolve", "content.generation"): ("project", missing_generation, (
        "Compare the requested generation with content.pin. Replay requires the original generation. "
        "Report it unavailable if missing.",)),
    ("physics.benchmark", "quality.failed"): ("project", quality_miss, (
        "Use physics.observe for the reported job and compare the observed metric with its threshold and retained evidence.",)),
}


def diagnose(method, doc, expected):
    """Score only the received fields. Never return raw diagnostic values."""
    doc = mapping(doc)
    data = mapping(mapping(doc.get("error")).get("data"))
    details = mapping(data.get("details"))
    if not isinstance(method, str) or not isinstance(expected, str) or (method, expected) not in DIAGNOSES:
        return dict(code=False, operation=False, target=False, next_action=False, context=False)
    target, context, advice = DIAGNOSES[method, expected]
    operation = doc.get("operation") == method
    if method == "physics.benchmark" or "operation" in details:
        operation = operation and details.get("operation") == method
    code = data.get("code") == expected
    return dict(code=code, operation=operation, target=details.get("target") == target,
                next_action=doc.get("next_action") in advice, context=code and operation and context(details))


def totals(calls):
    measures = ("input_tokens", "output_tokens", "elapsed_ns")
    result = {name: sum(c[name] for c in calls) for name in measures}
    for phase in ("discovery", "action", "recovery"):
        selected = [c for c in calls if c["phase"] == phase]
        result[phase] = {name: sum(c[name] for c in selected) for name in measures}
        result[phase]["requests"] = len(selected)
    result.update(requests=len(calls), tokens=result["input_tokens"] + result["output_tokens"],
                  accepted_mutations=sum(c["accepted_mutation"] for c in calls),
                  resnapshots=sum(c["recovery"] and c["method"] == "session.snapshot" for c in calls),
                  retries=sum(c["retry"] for c in calls), redundant_reads=sum(c["redundant_read"] for c in calls),
                  useful_tokens=sum(c["useful_tokens"] for c in calls),
                  inline_bytes=sum(a["bytes"] for c in calls for a in c["inline_artifacts"].values()))
    if result["output_tokens"]:
        result["useful_ratio"] = result["useful_tokens"] / result["output_tokens"]
    for c in calls:
        if c["phase"] != "discovery" and c["useful_tokens"]:
            result.setdefault("first_useful_ns", c["end_ns"])
        if c["method"] == "game.run":
            result["launch_tokens"] = result["discovery"]["input_tokens"] + result["discovery"]["output_tokens"] + c["input_tokens"]
        if c.get("diagnostic"):
            result.update(recovery_ns=calls[-1]["end_ns"] - c["end_ns"], recovery_requests=result["recovery"]["requests"],
                          recovery_tokens=result["recovery"]["input_tokens"] + result["recovery"]["output_tokens"])
    return result


def percentiles(values):
    ordered = sorted(values)
    return {**{f"p{p:02}": ordered[math.ceil(len(ordered) * p / 100) - 1] for p in (5, 50, 90, 95, 99)},
            "max": ordered[-1]}


def rate(values):
    # Wilson score interval, not a guarantee about future clients.
    n, count = len(values), sum(bool(v) for v in values)
    if not n:
        return dict(count=0, n=0, rate=None, wilson95=None)
    p, z = count / n, 1.96
    center = (p + z*z/(2*n)) / (1 + z*z/n)
    margin = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return dict(count=count, n=n, rate=p, wilson95=[max(0, center-margin), min(1, center+margin)])


def summarize(runs, required_artifacts=()):
    metrics = [run["metrics"] for run in runs if run.get("calls")]
    distributions = {k: percentiles([m[k] for m in metrics if k in m])
                     for k in sorted({k for m in metrics for k, v in m.items() if isinstance(v, (float, int))})}
    rates = {s: rate([r["status"] == s for r in runs]) for s in ("succeeded", "failed", "unsupported", "incomplete")}
    rates["provenance"] = rate([
        r.get("provenance") and r.get("catalog_schema") and all(
            r.get("artifacts", {}).get(k) and r["artifacts"][k] == r["files"].get(f"{n}/{k}")
            for k in required_artifacts)
        for n, r in enumerate(runs, 1)
    ])
    diagnoses, details, recoveries = [], [], []
    for run in runs:
        for call in run["calls"]:
            if "diagnosis" not in call and "diagnostic" not in call:
                continue
            score = mapping(call.get("diagnosis"))
            diagnosed = all(score.get(k) is True for k in ("operation", "code", "target", "next_action"))
            detail = score.get("context") is True
            diagnoses.append(diagnosed)
            details.append(detail)
            # Only the two stale workflows verify recovery after an injected failure.
            if (call.get("method"), call.get("diagnostic")) in (
                    ("edit.apply", "conflict.stale_revision"), ("debug.step", "conflict.stale_observation")):
                recoveries.append(diagnosed and detail and run["status"] == "succeeded")
    rates.update(diagnosis=rate(diagnoses), detail=rate(details), diagnosed_recovered=rate(recoveries))
    return dict(distributions=distributions, rates=rates)


def measured(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def targets(report):
    """Show the declared, unapproved targets beside observations without a pass label."""
    distributions, rates = report["distributions"], report["rates"]
    observations = {}

    task = report["task"]
    if task not in ("project-read-v1", "project-stale-v1", "live-stale-v1", "game-2d-room-v1", "game-3d-arena-v1"):
        raise ValueError("unknown benchmark task")
    if report.get("thresholds", THRESHOLDS) != THRESHOLDS:
        raise ValueError("incompatible threshold registration")

    def record(metric, lane, side, limit, observed, **counts):
        # Retain missing measurements as unavailable. A short sample is a separate evidence gap.
        if not measured(observed) or observed < 0 or (side == "min" and observed > 1):
            observed = None
        row = observations[metric] = {side: limit, "observed": observed, **counts}
        if observed is not None and (observed < limit if side == "min" else observed > limit):
            row["diagnostic"] = dict(
                code="benchmark.threshold_missed", operation="benchmark.evaluate", target=task,
                metric=metric, lane=lane, threshold_revision=THRESHOLDS["revision"],
                status=THRESHOLDS["status"], next_action="Review the trial metrics and retained evidence for this lane.",
                **row)

    def percentile(metric, p, limit, side="max"):
        record(f"{metric}_{p}", "distributions", side, limit, distributions.get(metric, {}).get(p))

    def minimum(metric, fraction):
        sample = rates[metric]
        count = sample["count"]
        if type(count) is not int or count < 0:
            raise ValueError("invalid rate count")
        record(metric, "rates", "min", fraction, sample["rate"], count=count,
               required=math.ceil(report["requested"] * fraction))

    for p in ("p05", "p50"):
        percentile("useful_ratio", p, THRESHOLDS["useful_ratio"][p + "_min"], "min")
    if report["task"] == "project-read-v1":
        limits = THRESHOLDS["read"]
        percentile("output_tokens", "p95", limits["output_tokens_p95_max"])
        percentile("requests", "p95", limits["requests_p95_max"])
        minimum("succeeded", limits["success_min"])
    elif report["task"].endswith("stale-v1"):
        limits = THRESHOLDS["recovery"]
        percentile("recovery_tokens", "p95", limits["tokens_p95_max"])
        percentile("recovery_requests", "p95", limits["requests_p95_max"])
        minimum("diagnosed_recovered", limits["diagnosed_recovered_min"])
        minimum("diagnosis", THRESHOLDS["diagnosis_min"])
        minimum("detail", THRESHOLDS["detail_min"])
    else:
        percentile("launch_tokens", "p95", THRESHOLDS["replay"]["launch_tokens_p95_max"])
        minimum("provenance", THRESHOLDS["replay"]["provenance_min"])
    return observations


def compare_lane(before, after, bootstrap):
    left, right = percentiles(before), percentiles(after)
    delta = {k: right[k] - left[k] for k in ("p50", "p95", "p99")}
    result = dict(reference=left, candidate=right, delta=delta)
    if bootstrap:
        rng = random.Random(1)
        samples = {k: [] for k in delta}
        for _ in range(1000):
            a, b = [percentiles(rng.choices(xs, k=len(xs))) for xs in (before, after)]
            for k in samples:
                samples[k].append(b[k] - a[k])
        result["delta_bootstrap95"] = {k: [sorted(v)[24], sorted(v)[974]] for k, v in samples.items()}
    return result


def compare(before, after, missing):
    """Summarize independent deltas even when the available sample is only exploratory."""
    pair = before, after
    result = dict(status="incomplete", thresholds=THRESHOLDS, missing=missing,
                  reference=before["report_hash"], candidate=after["report_hash"],
                  catalogs=[before["catalog"], after["catalog"]])
    mismatch = [k for k in ("version", "task", "requested", "tokenizer", "allowlist", "thresholds",
                            "adapter", "binaries", "fixture", "profile") if before[k] != after[k]]
    for key in ("catalog_schema", "catalog_revision", "manifest_hash"):
        if len({r[key] for doc in pair for r in doc["runs"] if r.get(key)}) > 1:
            mismatch.append(key)
    if mismatch:
        return dict(result, status="incompatible", differences=mismatch)
    if not missing:
        result["status"] = "threshold_pending"
    result["lanes"], result["rates"], result["alerts"] = {}, {}, []
    for metric in ("tokens", "input_tokens", "output_tokens", "requests", "elapsed_ns", "first_useful_ns",
                   "useful_ratio", "recovery_tokens", "recovery_ns", "recovery_requests", "launch_tokens"):
        samples = [[r["metrics"][metric] for r in doc["runs"] if metric in r["metrics"]] for doc in pair]
        if all(samples):
            result["lanes"][metric] = compare_lane(*samples, bootstrap=not missing)
    for metric in ("succeeded", "failed", "incomplete", "unsupported", "diagnosis", "detail", "diagnosed_recovered", "provenance"):
        left, right = [doc["rates"][metric]["rate"] for doc in pair]
        result["rates"][metric] = dict(reference=left, candidate=right,
                                       delta=None if None in (left, right) else right - left)
    alerts = THRESHOLDS["alerts"]
    for metric, name in (("tokens", "token_growth"), ("recovery_tokens", "recovery_growth")):
        lane = result["lanes"].get(metric)
        if lane and lane["delta"]["p95"] > lane["reference"]["p95"] * alerts[name]:
            result["alerts"].append(name)
    if (result["rates"]["succeeded"]["delta"] or 0) < -alerts["success_drop"]:
        result["alerts"].append("success_drop")
    if result["rates"]["provenance"]["candidate"] != 1:
        result["alerts"].append("provenance")
    if result["rates"]["failed"]["candidate"]:
        result["alerts"].append("fixture_failure")
    return result
