"""Validate a workflow_run and maintain one ordered, bot-owned PR comment."""
import json
import os
import re
from urllib.request import HTTPRedirectHandler, Request, build_opener

WORKFLOW = ".github/workflows/contract-projection.yml"
PUBLISHER = ".github/workflows/contract-projection-comment.yml"
MARKER = "<!-- ichor-canonical-contracts:v1 -->"
BOT_ID = 41898282  # github-actions[bot]
SHA = re.compile(r"[a-f0-9]{40}", re.ASCII)
REPO = "ricky-yosh/Ichor"
REPO_ID = 1486600250
VERSION = re.compile(r"\n<!-- ichor-run:(\d+)/(\d+) -->")


class Skip(Exception):
    """The run could not be matched to a current report."""


class Superseded(Skip):
    """This attempt must make no further writes."""


def require(condition, reason):
    if not condition:
        raise Skip(reason)


def positive_id(value):
    return type(value) is int and 0 < value < 2**53


def current_attempts(api, event):
    """Check the publisher attempt and latest source run for this branch and head."""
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


def identify(api, event):
    """Only an unambiguous, current same-repository comparison can write."""
    repo, run = event["repository"], event["workflow_run"]
    env = os.environ
    base = env["GITHUB_SHA"]
    require(repo["full_name"] == env["GITHUB_REPOSITORY"] == REPO
            and repo["id"] == REPO_ID and env["GITHUB_REPOSITORY_ID"] == str(REPO_ID)
            and repo["default_branch"] == "main" and env["GITHUB_REF"] == "refs/heads/main"
            and env["GITHUB_EVENT_NAME"] == "workflow_run"
            and env["GITHUB_WORKFLOW_REF"] == f"{REPO}/{PUBLISHER}@refs/heads/main"
            and env["GITHUB_WORKFLOW_SHA"] == base and SHA.fullmatch(base),
            "Not the trusted publisher.")
    head, branch = run["head_sha"], run["head_branch"]
    require(event["action"] in ("in_progress", "completed")
            and run["status"] == event["action"] and SHA.fullmatch(head) and branch
            and positive_id(run["id"]) and positive_id(run["run_attempt"])
            and positive_id(run["run_number"]), "Invalid source event.")
    workflow = api("GET", "/actions/workflows/contract-projection.yml")
    require(workflow["path"] == WORKFLOW and positive_id(workflow["id"]), "Unknown workflow.")
    current = api("GET", f"/actions/runs/{run['id']}")
    for item in (run, current):
        require(item["workflow_id"] == workflow["id"] and item["path"] == WORKFLOW
                and item["event"] == "pull_request" and item["repository"]["id"] == REPO_ID
                and (item.get("head_repository") or {}).get("id") == REPO_ID
                and all(item[k] == run[k] for k in (
                    "id", "run_number", "run_attempt", "run_started_at",
                    "head_sha", "head_branch", "status", "conclusion")),
                "Source run or attempt changed.")
    current_attempts(api, event)

    def matches(pr):
        return ((pr["head"].get("repo") or {}).get("id") == REPO_ID
                and (pr["base"].get("repo") or {}).get("id") == REPO_ID
                and pr["head"]["sha"] == head and pr["head"]["ref"] == branch)

    associated = api("GET", f"/commits/{head}/pulls?per_page=100")
    prs = [pr for pr in associated if matches(pr)]
    require(len(associated) < 100 and len(prs) == 1 and positive_id(prs[0]["number"])
            and prs[0]["base"]["ref"] == "main", "Missing or ambiguous pull request.")
    number = prs[0]["number"]

    # If GitHub omits either link we can still count the current comparison.
    # Native disclosure always requires proof of the original base in both.
    linked = True
    for item in (run, current):
        links = item["pull_requests"]
        if links == []:
            linked = False
            continue
        require(len(links) == 1 and links[0]["number"] == number and matches(links[0])
                and links[0]["base"]["ref"] == "main" and links[0]["base"]["sha"] == base,
                "Original comparison changed.")
    require(api("GET", "/git/ref/heads/main")["object"]["sha"] == base, "Main advanced.")
    live = api("GET", f"/pulls/{number}")
    require(live["number"] == number and live["state"] == "open" and matches(live)
            and live["base"]["ref"] == "main" and live["base"]["sha"] == base,
            "Pull request closed, retargeted or stale.")
    return number, base, head, linked


def rank(body):
    match = VERSION.search(body)
    return tuple(map(int, match.groups())) if match else (0, 0)


def owned_comment(api, number):
    found = None
    for page in range(1, 11):
        comments = api("GET", f"/issues/{number}/comments?per_page=100&page={page}")
        for comment in comments:
            author = comment.get("user") or {}
            if (author.get("id") == BOT_ID and author.get("login") == "github-actions[bot]"
                    and author.get("type") == "Bot"
                    and (comment.get("body") or "").startswith(MARKER + "\n")):
                require(found is None and positive_id(comment["id"]), "Ambiguous bot comments.")
                found = comment
        if len(comments) < 100:
            return found
    raise Skip("Incomplete comment list.")


STATUS = {
    "checking": "Checking this revision. No interactive report linked yet.",
    "check_failed": "The comparison did not succeed. No interactive report linked.",
    "unavailable": "Unable to verify the comparison. No interactive report linked.",
    "empty": "No canonical contract changes. No interactive report needed.",
    "off": "Native delivery is off for this PR. No interactive report linked.",
    "unlinked": "Original comparison base unconfirmed. No interactive report linked.",
    "approval": "This revision needs disclosure approval. No interactive report linked.",
    "pending": "Waiting for GitHub to confirm the interactive report.",
    "failed": "Interactive report unavailable. Rendering, delivery or verification failed.",
}


class Session:
    """Recheck the live refs, runs and sticky order at each write boundary."""

    def __init__(self, api, event):
        self.api, self.event = api, event
        self.identity = identify(api, event)
        self.number, self.base, self.head, self.linked = self.identity
        self.run = event["workflow_run"]
        self.order = self.run["run_number"], self.run["run_attempt"]

    def current(self):
        old = owned_comment(self.api, self.number)
        if old and rank(old["body"]) > self.order:
            raise Superseded("A newer comparison already owns the comment.")
        require(identify(self.api, self.event) == self.identity, "Comparison changed.")
        return old

    def comment(self, status, counts=None, artifact=None):
        url = f"https://github.com/{REPO}"
        pr = f"{url}/pull/{self.number}"
        if status == "published":
            require(positive_id(artifact), "Invalid artifact number.")
            message = (f"[Open interactive report]({pr}/artifacts/{artifact})"
                       " · PR Artifacts · Changes / Everything")
        else:
            message = STATUS[status]
        summary = ""
        if counts is not None:
            added, modified, removed = counts
            summary = (f"Added **{added}** · Modified **{modified}** · Removed **{removed}**\n\n")
        body = (f"{MARKER}\n**Canonical contract definitions in `docs/architecture/**/*.md`**"
                f" · head `{self.head[:12]}`\n\n{summary}{message}\n\n"
                f"[Files changed]({pr}/files) · [Actions run]({url}/actions/runs/{self.run['id']})"
                f"\n<!-- ichor-run:{self.order[0]}/{self.order[1]} -->")
        old = self.current()
        if old is None:
            self.api("POST", f"/issues/{self.number}/comments", {"body": body})
        elif old["body"] != body:
            self.api("PATCH", f"/issues/comments/{old['id']}", {"body": body})
        return status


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
                                         "/artifacts" in path else "2022-11-28"),
                "Content-Type": "application/json",
            },
        )
        with opener.open(request, timeout=20) as response:
            raw = response.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            raise ValueError("GitHub response exceeds the size limit.")
        return json.loads(raw)

    return api
