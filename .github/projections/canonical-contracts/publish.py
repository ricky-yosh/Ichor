"""Publish the canonical-contract artifact link from a completed Actions run."""

from datetime import datetime
import json
import os
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener

WORKFLOW = ".github/workflows/contract-projection.yml"
PUBLISHER = ".github/workflows/contract-projection-comment.yml"
MARKER = "<!-- ichor-canonical-contracts:v1 -->"
BOT_ID = 41898282  # github-actions[bot]
SHA = re.compile(r"[a-f0-9]{40}", re.ASCII)
REPORT = re.compile(
    r"ichor-canonical-contracts-v1-pr([1-9][0-9]{0,9})-try([1-9][0-9]{0,9})"
    r"-a(0|[1-9][0-9]{0,5})-m(0|[1-9][0-9]{0,5})-r(0|[1-9][0-9]{0,5})",
    re.ASCII,
)


class Skip(Exception):
    """The run could not be matched to a current report."""


class Superseded(Skip):
    """This attempt must not write even a ZIP-only comment."""


def require(condition, reason):
    if not condition:
        raise Skip(reason)


def positive_id(value):
    return type(value) is int and 0 < value < 2**53


def render(repo, number, run_id, artifact_id, counts):
    added, modified, removed = counts
    summary = f"Added **{added}** · Modified **{modified}** · Removed **{removed}**."
    if not any(counts):
        summary = "No canonical contract changes. " + summary
    run_url = f"https://github.com/{repo}/actions/runs/{run_id}"
    return (
        f"{MARKER}\n**Canonical architecture contract definitions in `docs/architecture/*.md` (recursive)** · {summary}\n\n"
        f"[Files changed](https://github.com/{repo}/pull/{number}/files) · "
        f"[HTML and JSON artifact]({run_url}/artifacts/{artifact_id}) · "
        f"[Actions run]({run_url})"
    )


def identify(api, event, *, for_pages=False):
    run = event["workflow_run"]
    repo_id = event["repository"]["id"]
    run_id, attempt, sha = run["id"], run["run_attempt"], run["head_sha"]
    branch = run["head_branch"]
    started = datetime.fromisoformat(run["run_started_at"])
    require(positive_id(repo_id) and positive_id(run_id) and positive_id(attempt)
            and isinstance(sha, str) and SHA.fullmatch(sha) and branch,
            "Invalid run identifiers.")
    run_path = f"/actions/runs/{run_id}"
    workflow = api("GET", "/actions/workflows/contract-projection.yml")

    def valid_run(candidate):
        return (candidate["id"] == run_id and candidate["run_attempt"] == attempt
                and candidate["workflow_id"] == workflow["id"]
                and candidate["repository"]["id"] == repo_id
                and (candidate.get("head_repository") or {}).get("id") == repo_id
                and candidate["event"] == "pull_request"
                and candidate["status"] == "completed" and candidate["conclusion"] == "success"
                and candidate["head_sha"] == sha and candidate["head_branch"] == branch
                and candidate["run_started_at"] == run["run_started_at"])

    require(workflow["path"] == WORKFLOW and valid_run(run), "Ineligible source run.")
    listing = api("GET", f"{run_path}/artifacts?per_page=100")
    artifacts = listing["artifacts"]
    require(listing["total_count"] == len(artifacts) <= 100, "Incomplete artifact list.")
    reports = [
        (artifact, match)
        for artifact in artifacts
        if (match := REPORT.fullmatch(artifact["name"])) and int(match[2]) == attempt
    ]
    require(len(reports) == 1, "Missing or ambiguous report for this attempt.")
    artifact, match = reports[0]
    number = int(match[1])
    require(positive_id(artifact["id"]) and artifact["expired"] is False
            and 0 < artifact["size_in_bytes"] <= 21 * 1024 * 1024
            and datetime.fromisoformat(artifact["created_at"]) >= started,
            "Unavailable or oversized report.")

    def matching_head(pr):
        head, base = pr["head"], pr["base"]
        return ((head.get("repo") or {}).get("id") == repo_id
                and (base.get("repo") or {}).get("id") == repo_id
                and head["ref"] == branch and head["sha"] == sha)

    # GitHub sometimes omits pull_requests on a run. Corroborate the artifact's
    # PR number with GitHub's commit association and require a unique match.
    associated = api("GET", f"/commits/{sha}/pulls?per_page=100")
    matches = [pr for pr in associated if matching_head(pr)]
    default_branch = event["repository"]["default_branch"]

    def consistent_link(candidate):
        linked = candidate["pull_requests"]
        return not linked or (
            len(linked) == 1 and linked[0]["number"] == number and matching_head(linked[0])
            and linked[0]["base"]["ref"] == default_branch
        )

    require(len(associated) < 100 and len(matches) == 1 and matches[0]["number"] == number
            and matches[0]["base"]["ref"] == default_branch and consistent_link(run),
            "Missing or ambiguous pull request association.")

    latest_run = api("GET", run_path)
    require(valid_run(latest_run) and consistent_link(latest_run),
            "Source run attempt or pull request association is no longer current.")
    pr = api("GET", f"/pulls/{number}")
    require(pr["number"] == number and pr["state"] == "open" and matching_head(pr)
            and pr["base"]["ref"] == default_branch,
            "Pull request is closed, retargeted or stale.")
    result = (number, artifact, tuple(map(int, match.groups()[2:])))
    if for_pages:
        links = latest_run["pull_requests"]
        require(len(links) == 1 and latest_run["run_number"] == run["run_number"],
                "Artifact only. Cannot establish the original comparison base.")
        base = links[0]["base"]["sha"]
        require(SHA.fullmatch(base) and (not run["pull_requests"] or
                run["pull_requests"][0]["base"]["sha"] == base),
                "Artifact only. Original comparison base changed.")
        return (*result, base)
    return result


def current_attempts(api, event):
    """The native upload and the ZIP writer must independently reject stale jobs."""
    run = event["workflow_run"]
    head = run["head_sha"]
    publisher, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    if not all(re.fullmatch("[1-9][0-9]{0,15}", v) and positive_id(int(v))
               for v in (publisher, attempt)):
        raise Superseded("Invalid publisher identifiers.")
    current = api("GET", f"/actions/runs/{publisher}")
    if not (current["id"] == int(publisher) and current["run_attempt"] == int(attempt)
            and current["event"] == "workflow_run" and current["path"] == PUBLISHER
            and current["status"] == "in_progress" and current["head_sha"] == os.environ["GITHUB_SHA"]
            and current["repository"]["id"] == event["repository"]["id"]
            and current["head_branch"] == event["repository"]["default_branch"]):
        raise Superseded("Publisher attempt is no longer current.")
    # A superseded run can still be successful and have the same head, even
    # when the newer writer died between the artifact and comment requests.
    listing = api("GET", "/actions/workflows/contract-projection.yml/runs"
                         f"?event=pull_request&head_sha={head}&per_page=100")
    runs = listing["workflow_runs"]
    if not (len(runs) == listing["total_count"] <= 100
            and all(r.get("head_sha") == head and r.get("head_branch")
                    and positive_id((r.get("head_repository") or {}).get("id"))
                    and positive_id(r.get("run_number")) for r in runs)):
        raise Superseded("Incomplete source run listing.")
    # Different PR branches (and forks) can point at the same commit.
    same = [r for r in runs if r["head_branch"] == run["head_branch"]
            and r["head_repository"]["id"] == run["head_repository"]["id"]]
    latest = [(r["id"], r["run_number"], r["run_attempt"]) for r in same
              if r["run_number"] >= run["run_number"]]
    if latest != [(run["id"], run["run_number"], run["run_attempt"])]:
        raise Superseded("Missing or superseded source run.")
    return publisher, attempt


def publish(api, repo, event, *, attach=None):
    number, artifact, counts = identify(api, event)
    run_id = event["workflow_run"]["id"]
    run = event["workflow_run"]
    body = render(repo, number, run_id, artifact["id"], counts)
    # Production runs have a monotonic run_number, independent of reruns.
    if "run_number" in run:
        body += version(run["run_number"], run["run_attempt"])

    def recheck():
        current, item, values = identify(api, event)
        require((current, item["id"], values) == (number, artifact["id"], counts),
                "Report identity changed.")
        if "run_number" in run:
            current_attempts(api, event)

    prepared = (lambda: attach(number, artifact["id"], counts)) if attach else None
    return sticky(api, number, body, recheck, attach=prepared)


VERSION = re.compile(r"\n<!-- ichor-run:(\d+)/(\d+) -->")
FOOTER = "\n\n<!-- ichor-pages -->\n"
NATIVE = "\n\n<!-- ichor-native -->\n"


def version(sequence, attempt):
    require(positive_id(sequence) and positive_id(attempt), "Invalid order.")
    return f"\n<!-- ichor-run:{sequence}/{attempt} -->"


def rank(body):
    match = VERSION.search(body)
    return tuple(map(int, match.groups())) if match else (0, 0)


def sticky(api, number, body, recheck=None, *, attach=None):
    issue_path = f"/issues/{number}/comments"
    owned = []
    for page in range(1, 11):
        comments = api("GET", f"{issue_path}?per_page=100&page={page}")
        for comment in comments:
            author = comment.get("user") or {}
            if (author.get("id") == BOT_ID and author.get("login") == "github-actions[bot]"
                    and author.get("type") == "Bot"
                    and (comment.get("body") or "").startswith(MARKER + "\n")):
                owned.append(comment)
        if len(comments) < 100:
            break
    else:
        raise Skip("Incomplete comment list.")
    require(len(owned) <= 1, "Ambiguous bot comments.")

    if recheck:
        recheck()
    if owned:
        comment = owned[0]
        require(positive_id(comment["id"]), "Invalid bot comment ID.")
        old = comment["body"]
        if recheck:
            # A retry can upgrade its ZIP-only result. Check order *before*
            # writing the native artifact, including on a same-head rerun.
            upgrade = attach is not None and NATIVE not in old
            if rank(old) != (0, 0) and (rank(old) > rank(body)
                                       or (rank(old) == rank(body) and not upgrade)):
                return "Already current."
            if FOOTER in old:
                body += FOOTER + old.split(FOOTER, 1)[1]
        elif rank(old) > rank(body):
            # Preserve a newer artifact-only result when refreshing an older page.
            body = old.split(FOOTER, 1)[0] + FOOTER + body.split(FOOTER, 1)[1]
        elif rank(old) == rank(body) and NATIVE in old:
            # Pages may refresh the ZIP expiry and its own footer for this run.
            link = old.split(NATIVE, 1)[1].split(FOOTER, 1)[0]
            body = body.replace(FOOTER, NATIVE + link + FOOTER, 1)

    if attach:
        link = attach()
        recheck()
        if link:
            summary, separator, footer = body.partition(FOOTER)
            body = summary + NATIVE + link + separator + footer
    if FOOTER in body:
        # Keep the existing Pages destination distinct while a native link is present.
        summary, footer = body.split(FOOTER, 1)
        if NATIVE in summary:
            footer = footer.replace("[Open interactive report](", "[Pages fallback](", 1)
        else:
            footer = footer.replace("[Pages fallback](", "[Open interactive report](", 1)
        body = summary + FOOTER + footer
    if owned:
        if comment["body"] == body:
            return "Already current."
        api("PATCH", f"/issues/comments/{comment['id']}", {"body": body})
        return "Updated the bot comment."

    api("POST", issue_path, {"body": body})
    return "Created the bot comment."


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo), "Invalid repository.")
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        event = json.load(file)
    require(event["repository"]["full_name"] == repo, "Repository mismatch.")

    require(positive_id(event["workflow_run"].get("run_number")), "Missing source order.")
    print(publish(client(repo), repo, event))


def client(repo):
    # API calls have no reason to follow redirects with the write credential.
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = build_opener(NoRedirect())

    def api(method, path, data=None):
        request = Request(
            f"https://api.github.com/repos/{repo}{path}",
            method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={
                "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": ("2026-03-10" if path.startswith("/pulls/") and
                                         "/artifacts/" in path else "2022-11-28"),
                "Content-Type": "application/json",
            },
        )
        with opener.open(request, timeout=20) as response:
            raw = response.read(8 * 1024 * 1024 + 1)
        require(len(raw) <= 8 * 1024 * 1024, "GitHub response exceeds the size limit.")
        return json.loads(raw)

    return api


if __name__ == "__main__":
    try:
        main()
    except Skip as error:
        print(f"Skipped. {error}")
        sys.exit(0)
