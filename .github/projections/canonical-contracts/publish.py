"""Publish the canonical-contract artifact link from a completed Actions run."""

from datetime import datetime
import json
import os
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener

WORKFLOW = ".github/workflows/contract-projection.yml"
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


def publish(api, repo, event):
    number, artifact, counts = identify(api, event)
    run_id = event["workflow_run"]["id"]
    run = event["workflow_run"]
    body = render(repo, number, run_id, artifact["id"], counts)
    # Production runs have a monotonic run_number, independent of reruns.
    if "run_number" in run:
        body += version(run["run_number"], run["run_attempt"])
    return sticky(api, number, body, lambda: identify(api, event))


VERSION = re.compile(r"\n<!-- ichor-run:(\d+)/(\d+) -->")
FOOTER = "\n\n<!-- ichor-pages -->\n"


def version(sequence, attempt):
    require(positive_id(sequence) and positive_id(attempt), "Invalid order.")
    return f"\n<!-- ichor-run:{sequence}/{attempt} -->"


def rank(body):
    match = VERSION.search(body)
    return tuple(map(int, match.groups())) if match else (0, 0)


def sticky(api, number, body, recheck=None):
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
            if rank(old) >= rank(body) and rank(old) != (0, 0):
                return "Already current."
            if FOOTER in old:
                body += FOOTER + old.split(FOOTER, 1)[1]
        elif rank(old) > rank(body):
            # Preserve a newer artifact-only result when refreshing an older page.
            body = old.split(FOOTER, 1)[0] + FOOTER + body.split(FOOTER, 1)[1]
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
                "X-GitHub-Api-Version": "2022-11-28",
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
