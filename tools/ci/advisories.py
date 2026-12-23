"""Query public advisories for workflow and Blood pins, or Ubuntu candidate libraries."""

import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from check import HEADLESS, PLAN, ROOT, require, validate_lock


def fetch(request):
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response), response.headers
        except (URLError, TimeoutError) as error:
            if attempt == 2 or isinstance(error, HTTPError) and error.code < 500:
                raise
            time.sleep(2 ** attempt)


def github(path, **params):
    url = f"https://api.github.com/{path}?" + urlencode(dict(params, per_page=100))
    while True:
        request = Request(url)
        if os.getenv("GH_TOKEN"):
            request.add_unredirected_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
        data, headers = fetch(request)
        require(isinstance(data, list), f"invalid response from GitHub {path}")
        yield from data
        # Tags use page numbers and advisories use opaque cursors.
        links = headers.get("Link", "")
        if 'rel="next"' not in links:
            return
        match = re.search(r'<(https://api[.]github[.]com/[^>]+)>; *rel="next"', links)
        require(match and match[1] != url, "invalid GitHub pagination link")
        url = match[1]


def action_pins(folder):
    import yaml  # Ubuntu python3-yaml, only for the workflow scan

    files = set((folder / "workflows").glob("*.y*ml"))
    files.update((folder / "actions").rglob("action.y*ml"))
    pins = set()
    for path in sorted(files):
        document = yaml.safe_load(path.read_text())
        jobs = document["jobs"].values() if "jobs" in document else [document["runs"]]
        for job in jobs:
            for entry in [job, *job.get("steps", [])]:
                if "uses" not in entry:
                    continue
                ref = entry["uses"]
                if ref.startswith("./"):
                    local = (folder.parent / ref).resolve()
                    require(local in files or any(path.parent == local for path in files),
                            f"unscanned local action {ref}")
                    continue
                match = re.fullmatch(r"([\w.-]+/[\w.-]+)(?:/[\w./-]+)?@([a-f0-9]{40})", ref)
                require(match, f"{path}: pin {ref} to an immutable Action commit")
                pins.add(match.groups())
    require(pins, "no external Actions found")
    return sorted(pins)


def actions(folder):
    for repo, sha in action_pins(folder):
        # GitHub's affects filter requires a package version, not a commit or floating tag.
        version = next((tag["name"].lstrip("v") for tag in github(f"repos/{repo}/tags")
                        if tag["commit"]["sha"] == sha
                        and re.fullmatch(r"v?\d+\.\d+\.\d+", tag["name"])), None)
        require(version, f"no stable release tag for {repo}@{sha}")
        package = f"{repo}@{version}"
        print(f"GitHub Actions {package} ({sha})")
        for kind in ("reviewed", "malware"):
            for item in github("advisories", ecosystem="actions", affects=package, type=kind):
                if item.get("withdrawn_at"):
                    continue
                severity = item["severity"]
                fixes = {v["first_patched_version"] for v in item["vulnerabilities"]
                         if v["package"]["name"] == repo and v.get("first_patched_version")}
                print(f"  {kind} {severity} https://github.com/advisories/{item['ghsa_id']}",
                      "fixed:", ", ".join(sorted(fixes)) or "unspecified")
                yield kind == "malware" or severity in ("high", "critical")


def osv(**query):
    print("OSV", json.dumps(query, sort_keys=True))
    while True:
        request = Request("https://api.osv.dev/v1/query", data=json.dumps(query).encode(),
                          headers={"Content-Type": "application/json"})
        data, _ = fetch(request)
        require(isinstance(data, dict) and set(data) <= {"vulns", "next_page_token"},
                "invalid OSV response")
        for item in data.get("vulns", []):
            if item.get("withdrawn"):
                continue
            priority = next((s["score"].lower() for s in item.get("severity", [])
                             if s["type"] == "Ubuntu"), "unrated")
            fixes = {event["fixed"] for affected in item.get("affected", [])
                     if all(affected["package"].get(k) == v for k, v in query.get("package", {}).items())
                     for group in affected.get("ranges", []) for event in group["events"]
                     if "fixed" in event}
            print(f"  {priority} https://osv.dev/vulnerability/{item['id']}",
                  "fixed:", ", ".join(sorted(fixes)) or "unspecified")
            # Blood has no dedicated ecosystem or authoritative severity feed.
            yield "commit" in query or priority in ("high", "critical")
        if not data.get("next_page_token"):
            return
        query["page_token"] = data["next_page_token"]


def source_package(path):
    # Ubuntu's merged /usr may differ from the spelling in the dpkg file list.
    real = Path(path).resolve(strict=True)
    for candidate in dict.fromkeys((str(real), str(real).removeprefix("/usr"), path)):
        result = subprocess.run(["dpkg-query", "-S", candidate], capture_output=True, text=True)
        if result.returncode == 0:
            owner, = result.stdout.splitlines()
            package = owner.split(": ")[0]
            name, version = subprocess.check_output(
                ["dpkg-query", "-W", "--showformat=${source:Package} ${source:Version}", package],
                text=True).split()
            return name, version
    raise ValueError(f"no Ubuntu package owns {path}")


def libraries(directory):
    release = platform.freedesktop_os_release()
    require((release["ID"], release["VERSION_ID"], platform.machine()) == ("ubuntu", "24.04", "x86_64"),
            "native scan requires Ubuntu 24.04 x86_64")
    paths = set()
    for binary in HEADLESS:
        # Use the host loader directly. Inspect transitive dependencies without running main.
        listing = subprocess.check_output(
            ["/lib64/ld-linux-x86-64.so.2", "--list", (directory / binary).resolve(strict=True)],
            text=True)
        found = set()
        for line in listing.strip().splitlines():
            if line.strip().startswith("linux-vdso.so.1 "):
                continue
            match = re.fullmatch(r"(/.+) \(0x[\da-f]+\)", line.split(" => ")[-1].strip())
            require(match, f"{binary}: unresolved library {line}")
            found.add(match[1])
        require(found, f"{binary}: no dynamic libraries found")
        paths.update(found)
    for name, version in sorted({source_package(path) for path in paths}):
        yield from osv(package={"ecosystem": "Ubuntu:24.04:LTS", "name": name}, version=version)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, metavar="BIN_DIR")
    args = parser.parse_args()
    if args.native:
        results = list(libraries(args.native))
    else:
        validate_lock((ROOT / "package.lock").read_text())
        results = list(actions(ROOT / ".github"))
        results.extend(osv(commit=PLAN["source"]))
    print(f"{len(results)} advisory matches, {sum(results)} blocking")
    return int(any(results))


if __name__ == "__main__":
    raise SystemExit(main())
