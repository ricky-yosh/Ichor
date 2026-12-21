"""Default-branch bridge from a reviewed Projections page to one PR artifact."""
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_viewer
import publish
from publish import REPO, REPO_ID, require
import preview
import viewer

NAME = "ichor.canonical-contracts"
REVIEW = "ICHOR_PROJECTIONS_NATIVE_REVIEW"


def digest(value):
    return hashlib.sha256(value).hexdigest()


def approval(number, base, head, html):
    """An approval cannot travel to a different PR, revision or byte of HTML."""
    content = digest(viewer.canonical([REPO_ID, number, base, head, digest(html)]))
    return f"pr{number}-{head}-{content}"


def review(number, base, head, directory):
    """Local only. Inspect both complete sides, including the removed definitions."""
    require("GITHUB_ACTIONS" not in os.environ and publish.positive_id(number),
            "Local review requires a positive PR number.")
    document = native_viewer.comparison(base, head)
    html = native_viewer.render(document)
    directory.mkdir(mode=0o700)
    (directory / "comparison.json").write_bytes(viewer.canonical(document))
    (directory / "report.html").write_bytes(html)
    print(approval(number, base, head, html))


ERRORS = (OSError, HTTPException, ValueError, KeyError, TypeError, RecursionError,
          subprocess.SubprocessError, zlib.error)


def artifact_name(head):
    # PUT is an upsert. A PR can advance between the final check and GitHub's
    # write. Never give two heads the same destination.
    return f"{NAME}.{head}"


def owned(item, name):
    actor = item["creator"]
    if not (item["name"] == name and item["type"] == "embedded_html"
            and publish.positive_id(item["number"]) and publish.positive_id(item["id"])
            and actor["id"] == publish.BOT_ID and actor["login"] == "github-actions[bot]"
            and (item.get("updated_by_actor") or actor)["id"] == publish.BOT_ID):
        raise ValueError("Unconfirmed artifact owner or identity.")
    return item["number"]


def lookup(api, route, name, selection):
    """Lists include full bodies. Bound each request and reject ambiguous names."""
    found = None
    for page in range(1, 101):
        items = api("GET", f"{route}?commit_oid={selection}&per_page=1&page={page}")
        if type(items) is not list or len(items) > 1:
            raise ValueError("Invalid artifact listing.")
        if not items:
            return found
        [item] = items
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            raise ValueError("Invalid artifact name.")
        if item["name"].casefold() == name:
            if found is not None:
                raise ValueError("Ambiguous native artifact.")
            owned(item, name)
            found = item
    raise ValueError("Incomplete artifact listing.")


def matches(item, payload):
    return item is not None and all(item.get(k) == v for k, v in payload.items())


def deliver(session, route, name, payload, previous):
    """Never replace an existing report or retry an ambiguous PUT."""
    if previous is not None:
        # A prior attempt might have completed only the artifact write.
        if not matches(previous, payload):
            raise ValueError("Different content already exists for this head.")
        result = previous
    else:
        if lookup(session.api, route, name, "all") is not None:
            raise ValueError("Native artifact changed before publication.")
        session.current()
        result = session.api("PUT", f"{route}/{name}", payload)
        owned(result, name)
        if not matches(result, payload):
            raise ValueError("Unconfirmed native write.")
    # GitHub may also return a version with no commit association.
    current = lookup(session.api, route, name, "current")
    if (not matches(current, payload) or current["id"] != result["id"]
            or current["number"] != result["number"]):
        raise ValueError("Native readback failed.")
    return current["number"]


def publish_report(api, event):
    session = publish.Session(api, event)
    if event["action"] == "in_progress":
        return session.comment("checking")
    if session.run["conclusion"] != "success":
        return session.comment("check_failed")

    # Counts are independent of rendering, disclosure and PR-supplied outputs.
    try:
        snapshots = preview.compare(session.base, session.head)
    except ERRORS:
        return session.comment("unavailable")
    counts = tuple(map(len, snapshots[-1]))
    grant = os.getenv(REVIEW, "")
    if not any(counts):
        return session.comment("empty", counts)
    if not grant.startswith(f"pr{session.number}-"):
        return session.comment("off", counts)
    if not session.linked:
        return session.comment("unlinked", counts)
    if not re.fullmatch(f"pr{session.number}-{session.head}-[a-f0-9]{{64}}", grant):
        return session.comment("approval", counts)

    try:
        document = viewer.expected(*snapshots)
        html = native_viewer.render(document)
    except ERRORS:
        return session.comment("failed", counts)
    if approval(session.number, session.base, session.head, html) != grant:
        return session.comment("approval", counts)

    route = f"/pulls/{session.number}/artifacts"
    name = artifact_name(session.head)
    try:
        payload = dict(type="embedded_html", body=html.decode("utf-8"), commit_oid=session.head)
        previous = lookup(api, route, name, "all")
    except ERRORS:
        return session.comment("failed", counts)

    # Do not retry an ambiguous comment POST as a delivery failure.
    if previous is None:
        session.comment("pending", counts)
    try:
        artifact = deliver(session, route, name, payload, previous)
    except ERRORS:
        # No submitted HTML, API error details or speculative links in output.
        return session.comment("failed", counts)
    return session.comment("published", counts, artifact)


def main():
    if sys.argv[1] == "review":
        _, _, number, base, head, destination = sys.argv
        return review(int(number), base, head, Path(destination))
    require(sys.argv[1:] == ["publish"], "Unknown publisher mode.")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    print(publish_report(publish.client(REPO), event))


if __name__ == "__main__":
    try:
        main()
    except publish.Skip as error:
        print(f"Skipped. {error}")
