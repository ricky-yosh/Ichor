"""Default-branch bridge from a reviewed Projections page to one PR artifact."""
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_viewer
import publish
from publish import PUBLISHER, Superseded, require
from reports import REPO, REPO_ID
from viewer import canonical

NAME = "ichor.canonical-contracts"
REVIEW = "ICHOR_PROJECTIONS_NATIVE_REVIEW"


def digest(value):
    return hashlib.sha256(value).hexdigest()


def approval(number, base, head, html):
    """An approval cannot travel to a different PR, revision or byte of HTML."""
    content = digest(canonical([REPO_ID, number, base, head, digest(html)]))
    return f"pr{number}-{head}-{content}"


def review(number, base, head, directory):
    """Local only. Inspect both complete sides, including the removed definitions."""
    require("GITHUB_ACTIONS" not in os.environ and publish.positive_id(number),
            "Local review requires a positive PR number.")
    document = native_viewer.comparison(base, head)
    html = native_viewer.render(document)
    directory.mkdir(mode=0o700)
    (directory / "comparison.json").write_bytes(canonical(document))
    (directory / "report.html").write_bytes(html)
    print(approval(number, base, head, html))


def context(event):
    repo = event["repository"]
    require(repo["full_name"] == os.environ["GITHUB_REPOSITORY"] == REPO
            and repo["id"] == REPO_ID and str(REPO_ID) == os.environ["GITHUB_REPOSITORY_ID"]
            and repo["default_branch"] == "main" and event["action"] == "completed"
            and publish.positive_id(event["workflow_run"].get("run_number"))
            and os.environ["GITHUB_EVENT_NAME"] == "workflow_run"
            and os.environ["GITHUB_REF"] == "refs/heads/main"
            and os.environ["GITHUB_WORKFLOW_REF"] == f"{REPO}/{PUBLISHER}@refs/heads/main"
            and os.environ["GITHUB_WORKFLOW_SHA"] == os.environ["GITHUB_SHA"],
            "Not the trusted publisher.")


def source(api, event):
    """Corroborate the source run, original comparison and both live refs."""
    context(event)
    run = event["workflow_run"]
    number, artifact, counts, base = publish.identify(api, event, for_pages=True)
    head = run["head_sha"]
    require(len(run["pull_requests"]) == 1 and run["path"] == publish.WORKFLOW
            and publish.positive_id(run["run_number"]) and any(counts)
            and base == os.environ["GITHUB_SHA"]
            and os.environ[REVIEW].startswith(f"pr{number}-{head}-"),
            "No reviewed comparison for this source.")
    publisher, attempt = publish.current_attempts(api, event)
    require(api("GET", "/git/ref/heads/main")["object"]["sha"] == base,
            "Publisher revision moved.")
    pr = api("GET", f"/pulls/{number}")
    require(pr["state"] == "open" and pr["number"] == number
            and pr["base"]["repo"]["id"] == pr["head"]["repo"]["id"] == REPO_ID
            and pr["base"]["ref"] == "main" and pr["base"]["sha"] == base
            and pr["head"]["ref"] == run["head_branch"] and pr["head"]["sha"] == head,
            "Comparison has moved.")
    return dict(number=number, base=base, head=head, run=run["id"], attempt=run["run_attempt"],
                sequence=run["run_number"], artifact=artifact["id"], counts=counts,
                publisher=publisher, retry=attempt)


def receipt(identity, html):
    if (not 0 < len(html) <= native_viewer.MAX_HTML
            or approval(identity["number"], identity["base"], identity["head"], html)
            != os.environ[REVIEW]):
        raise ValueError("Missing disclosure approval or different HTML.")
    return digest(canonical([identity, digest(html)]))


def prepare(api, event, path):
    identity = source(api, event)
    document = native_viewer.comparison(identity["base"], identity["head"], identity["counts"])
    html = native_viewer.render(document)
    ticket = receipt(identity, html)
    require(source(api, event) == identity, "Comparison changed while rendering.")
    with path.open("xb") as stream:
        stream.write(html)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="ascii") as output:
        print(f"receipt={ticket}", file=output)


def attach(api, event, path, number, artifact, counts):
    """The write job only reads the approved, same-attempt handoff as bytes."""
    if not path.is_file() or path.is_symlink():
        raise ValueError("Missing native page.")
    with path.open("rb") as stream:
        html = stream.read(native_viewer.MAX_HTML + 1)
    identity = source(api, event)
    require((number, artifact, counts) ==
            (identity["number"], identity["artifact"], identity["counts"]),
            "Source report changed.")
    if receipt(identity, html) != os.environ["NATIVE_RECEIPT"]:
        raise ValueError("Unbound native report.")
    payload = dict(type="embedded_html", body=html.decode("utf-8"), commit_oid=identity["head"])
    # PUT by exact name can update only the authenticated creator's artifact.
    # Do not accept an arbitrary URL, follow redirects or retry an ambiguous write.
    result = api("PUT", f"/pulls/{number}/artifacts/{NAME}", payload)
    require(source(api, event) == identity, "Pull request changed during publication.")
    if not (isinstance(result, dict) and result.get("name") == NAME
            and publish.positive_id(result.get("number")) and publish.positive_id(result.get("id"))
            and isinstance(result.get("creator"), dict) and result["creator"].get("id") == publish.BOT_ID
            and result["creator"].get("login") == "github-actions[bot]"
            and all(result.get(k) == v for k, v in payload.items())):
        raise ValueError("Unconfirmed native artifact.")
    url = f"https://github.com/{REPO}/pull/{number}/artifacts/{result['number']}"
    return (f"[Open interactive report]({url}) · PR Artifacts · head `{identity['head'][:12]}`"
            " · Changes / Everything. Files changed opens the current diff. "
            "The HTML and JSON artifact is the ZIP fallback.")


def main():
    if sys.argv[1] == "review":
        _, _, number, base, head, destination = sys.argv
        return review(int(number), base, head, Path(destination))
    _, mode, filename = sys.argv
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    context(event)
    api = publish.client(REPO)
    if mode == "prepare":
        return prepare(api, event, Path(filename))
    require(mode == "publish", "Unknown publisher mode.")

    def add(number, artifact, counts):
        try:
            return attach(api, event, Path(filename), number, artifact, counts)
        except Superseded:
            raise
        except (OSError, HTTPException, ValueError, KeyError, TypeError, publish.Skip):
            # Keep the independently validated ZIP link. Never print submitted
            # HTML, GitHub error bodies, raw payloads or a speculative link.
            print("::warning::Native report unavailable. Checking the ZIP fallback.")
            return ""

    live = os.environ.get(REVIEW) and re.fullmatch("[a-f0-9]{64}", os.getenv("NATIVE_RECEIPT", ""))
    print(publish.publish(api, REPO, event, attach=add if live else None))


if __name__ == "__main__":
    try:
        main()
    except publish.Skip as error:
        print(f"Skipped. {error}")
