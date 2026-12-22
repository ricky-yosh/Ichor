"""Count canonical changes from immutable Git blobs before disclosure checks."""
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "PROGRESS/tools"))
from contract_definitions import parse_definitions, INDEXES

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
                                   env={"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1"},
                                   timeout=30, stderr=subprocess.DEVNULL)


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


def compare(base, head):
    """Return the same merge-base and head inputs for counts and the optional viewer."""
    check(SHA.fullmatch(base) and SHA.fullmatch(head))
    [merge] = git("merge-base", "--all", base, head).decode().splitlines()
    before, after = snapshot(merge), snapshot(head)
    groups = [sorted(after.keys() - before.keys()),
              sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
              sorted(before.keys() - after.keys())]
    return merge, head, before, after, groups
