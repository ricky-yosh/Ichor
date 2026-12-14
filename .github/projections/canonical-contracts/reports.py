"""Pure retention rules and the trusted bridge to the existing sticky comment."""
from datetime import datetime, timedelta
from pathlib import Path
import re

import preview
import publish

REPO = "ricky-yosh/Ichor"
REPO_ID = 1486600250
ROOT = "https://ricky-yosh.github.io/Ichor"
KEYS = {"base", "sha", "sequence", "run", "attempt", "artifact", "expires", "groups", "counts"}


def validate(number, record):
    preview.check(re.fullmatch("[1-9][0-9]{0,9}", number) and set(record) == KEYS)
    preview.check(preview.SHA.fullmatch(record["sha"]) and preview.SHA.fullmatch(record["base"]))
    for key in ("sequence", "run", "attempt", "artifact"):
        preview.check(publish.positive_id(record[key]))
    preview.check(datetime.fromisoformat(record["expires"]).tzinfo is not None)
    counts = record["counts"]
    preview.check(len(counts) == 3 and all(type(n) is int and 0 <= n <= 1000 for n in counts))
    if record["groups"] is not None:
        preview.validate(record["groups"])
        preview.check(list(map(len, record["groups"])) == counts)


def candidate(api, event):
    repo = event["repository"]
    preview.check(repo["full_name"] == REPO and repo["id"] == REPO_ID
                  and repo["default_branch"] == "main")
    number, artifact, counts, base = publish.identify(api, event, for_pages=True)
    run = event["workflow_run"]
    groups = preview.compare(base, run["head_sha"], counts)
    key = str(number)
    record = dict(base=base, sequence=run["run_number"], sha=run["head_sha"],
                  run=run["id"], attempt=run["run_attempt"],
                  artifact=artifact["id"], expires=artifact["expires_at"],
                  counts=list(counts), groups=groups)
    validate(key, record)
    return key, record


def order(record):
    # A rerun of an older workflow run cannot outrank a newer run.
    return record["sequence"], record["attempt"]


def expired(pr, now):
    return now >= datetime.fromisoformat(pr["closed_at"]) + timedelta(days=30)


def plan(api, records, now, incoming=None):
    result = {}
    for key, record in records.items():
        validate(key, record)
        pr = api("GET", f"/pulls/{key}")
        preview.check(pr["number"] == int(key) and pr["base"]["repo"]["id"] == REPO_ID)
        if pr["state"] == "closed":
            if expired(pr, now):
                # Retain only the information needed to retry the expiry comment.
                record = dict(record, groups=None)
        else:
            preview.check(pr["state"] == "open")
        result[key] = record
    if incoming:
        key, record = incoming
        validate(key, record)
        # Only retention can create an expiry, never a comparison.
        preview.check(record["groups"] is not None)
        if key not in result or order(record) > order(result[key]):
            result[key] = record
    return result


def build(directory, records):
    path = Path(directory)
    path.mkdir()  # Never mix a previous build or source files into the site.
    (path / "index.html").write_text("<!doctype html><title>Ichor</title>See the report link on your PR.")
    for key, record in records.items():
        validate(key, record)
        if record["groups"] is not None:
            dest = path / "projections" / f"pr-{key}"
            dest.mkdir(parents=True)
            (dest / "index.html").write_text(preview.render(record["groups"]), encoding="utf-8")


def comment(key, record, now):
    validate(key, record)
    body = publish.render(REPO, record["run"], record["artifact"], record["counts"])
    if now >= datetime.fromisoformat(record["expires"]):
        body = re.sub(r"\[HTML and JSON artifact\]\([^)]+\)", "Artifact expired", body)
    label = ("Interactive report expired" if record["groups"] is None else
             f"[Open interactive report]({ROOT}/projections/pr-{key}/)")
    return (body + publish.version(*order(record)) + publish.FOOTER
            + f"{label} · Report head `{record['sha'][:12]}`")
