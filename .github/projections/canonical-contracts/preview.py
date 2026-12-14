"""Read canonical Git blobs and preserve the original ID-only view for legacy records."""
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "PROGRESS/tools"))
from contract_definitions import parse_definitions, INDEXES

STATUSES = ("Added", "Modified", "Removed")
SCOPE = "Ichor canonical architecture contract definitions (docs/architecture Markdown)"
SHA = re.compile("[0-9a-f]{40}")
FAMILIES = frozenset("""
AG-DEBUG AG-DIAG AG-DISC AG-EDIT AG-JOB AG-READ AG-UX CONTENT
E2E-ASSET E2E-CODE E2E-PROD E2E-RUN E2E-UI ECS-CHANGE ECS-COMP ECS-EVENT
ECS-ID ECS-MUT ECS-OBS ECS-OWN ECS-QUERY ECS-REL ECS-SCHED ECS-SNAP ECS-WORLD
EXE-BACKEND EXE-BARRIER EXE-CONCUR EXE-DET EXE-OBS EXE-PLUGIN EXE-SCHED EXE-TIME
EXPORT GUI-CMD GUI-EVENT GUI-LAYOUT GUI-UX PERF PHYS-CAP PHYS-EVENT PHYS-HANDLE
PHYS-OBS PHYS-SNAPSHOT PHYS-TRANSFORM QUAL RENDER-AA RENDER-CAPTURE RENDER-COORD
RENDER-GRAPH RENDER-HEADLESS RENDER-LIFETIME RENDER-SHADER RENDER-SNAP SES-ATOMIC
SES-CATALOG SES-CHECKPOINT SES-CONFLICT SES-CONVERGE SES-CURSOR SES-DEBUG SES-DISC
SES-EVENT SES-OBS SES-PREVIEW SES-READ SES-REDACT SES-REDO SES-RESUME SES-RETRY
SES-SCOPE SES-TYPE SES-UNDO SES-UNDO-REF SES-VERIFY SUPPORT SVC-ANIM SVC-AUDIO
SVC-INPUT SVC-NET SVC-SCRIPT SVC-UI VER-ART VER-OBS VER-REPLAY VER-RUN VER-VIS
""".split())


def check(ok):
    if not ok:
        raise ValueError("Invalid preview data")


def validate(groups):
    check(type(groups) is list and len(groups) == 3)
    seen = set()
    for group in groups:
        check(type(group) is list and len(group) <= 1000)
        for key in group:
            check(isinstance(key, str) and len(key) <= 80 and key not in seen)
            prefix, _, number = key.rpartition("-")
            check(prefix in FAMILIES and re.fullmatch("[0-9]{2,3}", number))
            seen.add(key)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args],
                                   timeout=30, stderr=subprocess.DEVNULL)


def ensure_commit(sha):
    """A retained head may no longer be reachable from a branch after a force push."""
    check(SHA.fullmatch(sha))
    try:
        git("cat-file", "-e", sha + "^{commit}")
    except subprocess.CalledProcessError:
        # Only used by the trusted read-only job, with its fixed Ichor origin.
        git("fetch", "--no-recurse-submodules", "--no-tags", "--no-write-fetch-head",
            "origin", sha)


def snapshot(sha):
    check(SHA.fullmatch(sha))
    # No checkout, clean/smudge filters, submodules or code from either revision.
    tree = git("ls-tree", "--full-tree", "-rlz", sha, "--", "docs/architecture/")
    docs = []
    total = 0
    for entry in tree.split(b"\0")[:-1]:
        info, name = entry.split(b"\t", 1)
        path = name.decode()
        if not path.endswith(".md") or path in INDEXES:
            continue
        mode, kind, oid, size = info.split()
        check(mode in (b"100644", b"100755") and kind == b"blob")
        total += int(size)
        check(int(size) <= 1048576 and total <= 16777216 and len(docs) < 500)
        text = git("cat-file", "blob", oid.decode()).decode()
        docs.append((path, text.replace("\r\n", "\n").replace("\r", "\n")))
    result = parse_definitions(docs)
    check(0 < len(result) <= 1000 and all(len(v) == 1 for v in result.values()))
    return result


def compare(base, head, counts):
    check(SHA.fullmatch(base) and SHA.fullmatch(head))
    merge = git("merge-base", base, head).decode().strip()
    before, after = snapshot(merge), snapshot(head)
    groups = [sorted(after.keys() - before.keys()),
              sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
              sorted(before.keys() - after.keys())]
    validate(groups)
    check(tuple(map(len, groups)) == tuple(counts))
    return merge, before, after, groups


def render(groups):
    validate(groups)
    sections = []
    for title, ids in zip(STATUSES, groups):
        rows = "".join(f"<li>{key}</li>" for key in ids)
        sections.append(f"<details open><summary>{title} · {len(ids)}</summary>"
                        f"<ul>{rows}</ul></details>")
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Ichor · Contract changes</title>
<style>
body{{max-width:54rem;margin:6vh auto;padding:0 5%;font:1rem/1.6 system-ui;color:#172538;background:#f5f7fa}}
details{{margin:1rem 0;background:white;border:1px solid #cbd4de;border-radius:.6rem}}
summary{{cursor:pointer;padding:1rem;font-weight:650;color:#074f59}}
li{{font:1rem/2 monospace}}ul{{columns:16rem;list-style:none}}
</style>
<main><small>ICHOR / PROJECTIONS</small><h1>Contract changes</h1>
<p>{SCOPE}. Merge base to head. Documentation only.</p>
<p>Expand a group to review its IDs. Use the PR artifact for full definitions.</p>
{''.join(sections)}</main></html>"""
