"""AG-UX-003 negative cases. Emit only verified case names, never wire data."""

import json
import math
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/agent-bench"))

import agent_report as ux
from bench import IO_ERRORS, PROJECT, WORLD, WorkflowError, check, rpc, service


def client(binary, session, passed):
    def call(method, params, expected=None, exit_code=0):
        proc = subprocess.run([binary, "--endpoint", session / "owner.grant", "--json", method, "-"],
                              input=ux.encode(params), capture_output=True, timeout=60)
        doc = json.loads(proc.stdout)
        check(proc.returncode == exit_code and doc["operation"] == method and doc["cli_version"] == doc["id"] == 1,
              f"{method} unexpected envelope or exit {proc.returncode}")
        if expected is None:
            return doc["result"]
        score = ux.diagnose(method, doc, expected)
        for field in ("code", "operation", "target", "next_action", "context"):
            check(score[field] is True, f"{expected} missing or incorrect {field}")
        passed.append(expected)
        return doc["error"]["data"]["details"]
    return call


def cursor(call, session):
    def advance(method, state, key):
        return rpc(session, method, dict(WORLD, expected_revision=state["revision"],
                   expected_observation=state["observation"], content_generation=state["content_generation"],
                   idempotency_key=key), "debug")

    first = advance("debug.pause", rpc(session, "session.snapshot", WORLD), "pause")
    last = first
    for index in range(33):
        last = advance("debug.step", last, f"step-{index}")
    before = rpc(session, "session.snapshot", WORLD)
    check(before["tick"] == 123 and before["observation"] == last["observation"], "wrong retention boundary")
    call("world.observe", dict(WORLD, after=first["observation"]), "cursor.expired", 5)
    fresh = call("session.snapshot", WORLD)
    check(fresh == before, "expired read changed world")
    page = call("world.observe", dict(WORLD, after=fresh["observation"]))
    check(page["items"] == [] and page["observation"] == fresh["observation"], "cursor did not resume")


def content(call, session):
    project = dict(project_id=PROJECT["project_id"])
    pin = rpc(session, "content.pin", project)
    missing = "cg-2-" + "0" * 64
    query = dict(project, content_generation=missing, asset_id="red", kind="texture")
    details = call("content.resolve", query, "content.generation", 5)
    check(details["detail"] == missing, "wrong missing generation")
    check(call("content.pin", project) == pin and pin["content_generation"] != missing, "active generation changed")


def physics(call, session):
    scope = dict(project_id=PROJECT["project_id"], expected_revision=0, content_generation="cg-1",
                 fixture_id="3d-drop-stack-v1")
    request = dict(scope, expected_observation=0, ticks=24)
    jobs = rpc(session, "job.changes", {})
    unsupported = dict(request, idempotency_key="unsupported", backend="ichor.xpbd", required=["hinge-z"])
    call("physics.benchmark", unsupported, "capability.unsupported", 5)
    check(rpc(session, "job.changes", {}) == jobs, "unsupported request changed jobs")
    inspected = call("physics.inspect", dict(scope, required=["hinge-z"]))
    backend = inspected["manifest"]["backend"]
    check(backend["id"] == "ichor.reference" and "hinge-z" in backend["features"], "missing supported adapter")

    # A failed measurement must retain its job and artifact, unlike an unsupported request.
    details = call("physics.benchmark", dict(request, idempotency_key="quality", max_penetration=0.0),
                   "quality.failed", 1)
    report = call("physics.observe", dict(job_id=details["job_id"]))
    summary = report["summary"]
    check(report["job"]["job_id"] == details["job_id"] and report["job"]["artifact"]["bytes"] > 0
          and summary["quality"] == "failed" and summary["ticks"] == request["ticks"]
          and summary["backend"] == details["lane"] and summary["fixture_id"] == scope["fixture_id"]
          and float(details["expected"]) == 0 and math.isclose(float(details["current"]), summary["max_penetration"]),
          "threshold or retained measurement mismatch")


def validation(call, session, binary, before):
    log = dict(PROJECT, after_sequence=0)
    original = rpc(session, "transaction.list", log)
    rename = dict(op="entity.rename", object=dict(object_id="root"), name="Door")
    move = dict(op="component.set", object=dict(object_id="root"), type="Transform", field="position", value=[1, 2])
    request = dict(PROJECT, target="project", expected_revision=before["revision"],
                   content_generation=before["content_generation"], commands=[rename, move])
    details = call("edit.apply", dict(request, idempotency_key="invalid"), "validation.failed", 2)
    error = details["diagnostics"][0]
    check(error["index"] == 1 and error["path"] == "commands[1].value" and error["code"] == "type.invalid",
          "wrong malformed command")
    check(rpc(session, "session.snapshot", PROJECT) == before and rpc(session, "transaction.list", log) == original,
          "invalid edit changed scene or journal")
    guide = subprocess.run([binary, "--endpoint", session / "owner.grant", "help", "edit.apply"],
                           capture_output=True, timeout=30)
    check(guide.returncode == 0 and b"commands" in guide.stdout, "edit help unavailable")
    receipt = call("edit.apply", dict(request, commands=[rename, dict(move, value=[1, 2, 3])], idempotency_key="fixed"))
    after = rpc(session, "session.snapshot", PROJECT)
    root = after["objects"][0]
    check(after["revision"] == receipt["revision"] == before["revision"] + 1
          and root["name"] == "Door" and root["position"] == [1, 2, 3]
          and len(rpc(session, "transaction.list", log)["events"]) == 1, "corrected edit did not commit once")


def main(folder):
    passed = []
    binary = folder / "ichor"
    with service(folder / "ichord-dev", paused_door=True) as session:
        call = client(binary, session, passed)
        before = rpc(session, "session.snapshot", PROJECT)
        for case in (cursor, content, physics):
            case(call, session)
            check(rpc(session, "session.snapshot", PROJECT) == before, f"{case.__name__} changed project")
        validation(call, session, binary, before)
    print(json.dumps(passed))


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]).resolve())
    except WorkflowError as exc:
        raise SystemExit(str(exc)) from None
    except IO_ERRORS as exc:
        raise SystemExit(type(exc).__name__) from None
