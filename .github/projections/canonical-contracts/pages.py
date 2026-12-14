"""Default-branch Pages jobs. The only mutable store is a dedicated JSON file."""
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish
import reports
import viewer
from preview import check

BRANCH = "projections-state"
FILE = "/contents/reports.json"


def load(api):
    item = api("GET", f"{FILE}?ref={BRANCH}")
    check(item["type"] == "file" and item["encoding"] == "base64")
    state = json.loads(base64.b64decode(item["content"]))
    check(set(state) == {"live", "pending"})
    live, pending = state["live"], state["pending"]
    check(isinstance(live, dict))
    for key, record in live.items():
        reports.validate(key, record)
    if pending is not None:
        check(set(pending) == {"key", "records", "publisher"})
        run, attempt = pending["publisher"]
        check(publish.positive_id(run) and publish.positive_id(attempt))
        records, changed = pending["records"], pending["key"]
        check(isinstance(records, dict) and records)
        check(set(records) == set(live) | ({changed} if changed is not None else set()))
        for key, record in records.items():
            reports.validate(key, record)
            if key == changed:
                if record == live.get(key):
                    # The ID-only writer could stage a duplicate alongside
                    # another PR's expiry. All other changes must be removals.
                    check(records != live and all("merge" not in r for r in records.values()))
                else:
                    check(record["groups"] is not None)
                    check(key not in live or reports.order(record) > reports.order(live[key]))
            else:
                check(record == live[key] or record == dict(live[key], groups=None))
    return item["sha"], state


def save(api, sha, state):
    raw = json.dumps(state, sort_keys=True, separators=(",", ":")).encode()
    check(len(raw) < 900000)
    api("PUT", FILE, {"branch": BRANCH, "sha": sha, "message": "Stage Ichor report inventory",
                     "content": base64.b64encode(raw).decode()})


def resolved(api, state):
    """Recover even if a runner died between deploying and updating comments."""
    pending = state["pending"]
    if pending is None:
        return state["live"]
    run, attempt = pending["publisher"]
    listing = api("GET", f"/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100")
    jobs = listing["jobs"]
    check(len(jobs) == listing["total_count"])
    deploy, = [j for j in jobs if j["name"] == "Deploy retained reports"]
    check(deploy["status"] == "completed")
    if deploy["conclusion"] != "success":
        # Job failure alone does not prove that Pages stayed unchanged.
        # A failed guard leaves an explicit skipped publish step.
        publication = [s["conclusion"] for s in deploy.get("steps", [])
                       if s["name"] == "Publish aggregate"]
        if deploy["conclusion"] == "skipped" or (
                deploy["conclusion"] == "failure" and publication == ["skipped"]):
            return state["live"]
        raise ValueError("Inspect the Pages site and pending inventory before retrying.")
    notified = any(j["name"] == "Refresh report links" and j["conclusion"] == "success"
                   for j in jobs)
    return {k: v for k, v in pending["records"].items()
            if not notified or v["groups"] is not None}


def source(api, event):
    if "workflow_run" in event:
        return event
    value = (event.get("inputs") or {}).get("source_run")
    if not value:
        return None
    check(re.fullmatch("[1-9][0-9]{0,15}", value))
    return dict(event, workflow_run=api("GET", f"/actions/runs/{value}"))


def prepare(api, event):
    event = source(api, event)
    if event is None:
        return None
    try:
        return reports.candidate(api, event)
    except publish.Skip:
        print("No eligible comparison. Keep the artifact-only flow.")
        return False


def transition(api, publisher, incoming, now):
    sha, state = load(api)
    live = resolved(api, state)
    records = reports.plan(api, live, now, incoming)
    if incoming:
        # An unrelated PR can be due for pruning even when this run is stale.
        key = incoming[0]
        if key in live and reports.order(records[key]) == reports.order(live[key]):
            return None
    if not records:
        if state["pending"] is None:
            return None
        return sha, dict(live={}, pending=None)
    pending = dict(publisher=publisher, records=records, key=incoming[0] if incoming else None)
    return sha, dict(live=live, pending=pending)


def digest(state):
    return hashlib.sha256(viewer.canonical(state)).hexdigest()


def build(api, publisher, incoming, directory, now):
    """Read-only job. Finish the entire build before requesting any state write."""
    proposed = transition(api, publisher, incoming, now)
    if proposed is None:
        return None
    sha, state = proposed
    check(len(viewer.canonical(state)) < 900000)
    if state["pending"]:
        reports.build(directory, state["pending"]["records"])
    return dict(sha=sha, digest=digest(state), incoming=incoming,
                deploy=state["pending"] is not None)


def stage(api, publisher, plan, now):
    """Independently reconstruct the transition in the isolated state writer."""
    proposed = transition(api, publisher, plan["incoming"], now)
    check(proposed is not None)
    sha, state = proposed
    check(sha == plan["sha"] and digest(state) == plan["digest"])
    check(plan["deploy"] is (state["pending"] is not None))
    save(api, sha, state)
    return plan["deploy"]


def current_state(api, publisher, expected_digest):
    _, state = load(api)
    check(state["pending"]["publisher"] == publisher)
    check(digest(state) == expected_digest)
    return state


def guard(api, publisher, event, now, expected_digest):
    site = api("GET", "/pages")
    check(site["build_type"] == "workflow" and not site["cname"]
          and site["html_url"].rstrip("/") == reports.ROOT)
    # Approval can outlast the Pages upload. Refuse before submitting a
    # deployment so recovery can distinguish a skipped publish from a failure.
    run_id, attempt = publisher
    name = f"ichor-pages-{attempt}"
    uploads = api("GET", f"/actions/runs/{run_id}/artifacts?name={name}")
    check(uploads["total_count"] == len(uploads["artifacts"]) == 1)
    upload, = uploads["artifacts"]
    check(upload["name"] == name and upload["expired"] is False
          and now < datetime.fromisoformat(upload["expires_at"]))
    state = current_state(api, publisher, expected_digest)
    pending = state["pending"]
    key = pending["key"]
    if key is not None:
        record = pending["records"][key]
        origin = source(api, event)
        number, artifact, counts, base = publish.identify(api, origin, for_pages=True)
        run = origin["workflow_run"]
        check(record["base"] == base and run["head_sha"] == record["sha"]
              and run["id"] == record["run"] and run["run_attempt"] == record["attempt"])
        check(str(number) == key and artifact["id"] == record["artifact"]
              and list(counts) == record["counts"])
    # Recheck only new removals. An expiry already in the live inventory
    # represents a deployed removal awaiting a comment retry, even if reopened.
    for key, record in pending["records"].items():
        if record["groups"] is None and state["live"][key]["groups"] is not None:
            pr = api("GET", f"/pulls/{key}")
            check(pr["state"] == "closed" and reports.expired(pr, now))


def notify(api, publisher, now, expected_digest):
    failed = []
    for key, record in current_state(api, publisher, expected_digest)["pending"]["records"].items():
        try:
            publish.sticky(api, int(key), reports.comment(key, record, now))
        except Exception:
            failed.append(key)
    if failed:
        raise RuntimeError("Retry comment reconciliation for PRs " + ", ".join(failed))


def output(name, value):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        print(f"{name}={json.dumps(value, separators=(',', ':'))}", file=stream)


def main(job):
    # The original opt-in alone never authorizes the broader graph.
    check(os.environ.get("ICHOR_PROJECTIONS_PAGES") == "enabled"
          and os.environ.get("ICHOR_PROJECTIONS_VIEWER") == "public-contracts-v1")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    repo = event["repository"]
    check(os.environ["GITHUB_REPOSITORY"] == repo["full_name"] == reports.REPO
          and repo["id"] == reports.REPO_ID and repo["default_branch"] == "main"
          and os.environ["GITHUB_REF"] == "refs/heads/main")
    api = publish.client(reports.REPO)
    if job in ("prepare", "stage", "guard"):
        check(api("GET", "/git/ref/heads/main")["object"]["sha"] == os.environ["GITHUB_SHA"])
    publisher = [int(os.environ[k]) for k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")]
    now = datetime.now(timezone.utc)
    if job == "prepare":
        incoming = prepare(api, event)
        if incoming is not False:
            plan = build(api, publisher, incoming, sys.argv[2], now)
            if plan:
                output("plan", plan)
                output("deploy", plan["deploy"])
    elif job == "stage":
        plan = json.loads(os.environ["PLAN"])
        output("ready", stage(api, publisher, plan, now))
        if plan["deploy"]:
            output("digest", plan["digest"])
    elif job == "guard":
        guard(api, publisher, event, now, json.loads(os.environ["PLAN_DIGEST"]))
    elif job == "notify":
        notify(api, publisher, now, json.loads(os.environ["PLAN_DIGEST"]))
    else:
        raise ValueError("Unknown job")


if __name__ == "__main__":
    main(sys.argv[1])
