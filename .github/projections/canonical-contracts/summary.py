"""Render fixed Markdown and bounded artifact counts from a saved comparison."""
import json
import re
import sys
from pathlib import Path

CONTRACT_ID = re.compile(r"(?:E2E|[A-Z]+)(?:-[A-Z]+)*-\d+", re.ASCII)
MAX_REPORT_BYTES = 4 * 1024 * 1024


def contract_changes(document):
    if document["format"] != "projections.comparison" or document["version"] != 0:
        raise ValueError("unsupported saved comparison")
    changes = {status: set() for status in ("added", "modified", "removed")}
    for change in document["comparison"]["changes"]:
        contract_id = change["id"]
        status = change["status"]
        if (change["collection"] != "entities" or status not in changes
                or not CONTRACT_ID.fullmatch(contract_id) or len(contract_id) > 80):
            raise ValueError("unexpected canonical contract change")
        changes[status].add(contract_id)

    return changes


def summarize(document):
    changes = contract_changes(document)
    lines = [
        "## Ichor canonical contract changes",
        "",
        "Comparison: pull request merge base to head. Documentation only; no runtime verification.",
        "",
    ]
    for status, ids in changes.items():
        entries = sorted(ids)
        line = f"- {status.capitalize()}: {len(entries)}"
        if entries:
            line += " — " + ", ".join(f"`{entry}`" for entry in entries[:20])
            if len(entries) > 20:
                line += " (first 20; see artifact for all)"
        lines.append(line)
    return "\n".join(lines)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if path.stat().st_size > MAX_REPORT_BYTES:
        raise SystemExit("comparison exceeds the 4 MiB artifact budget")
    document = json.loads(path.read_text(encoding="utf-8"))
    print(summarize(document))
    if len(sys.argv) == 3:
        added, modified, removed = map(len, contract_changes(document).values())
        Path(sys.argv[2]).write_text(
            f"a{added}-m{modified}-r{removed}\n", encoding="ascii"
        )
