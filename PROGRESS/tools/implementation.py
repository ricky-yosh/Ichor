"""Check the implementation ledger against registry IDs and local test declarations."""
from collections import Counter
import json
from pathlib import Path
import re
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[2]
HEADER = "| Contract IDs | Mapping | Code | Test declaration | Remaining work |"
SURFACES = ("backend", "CLI", "GUI")


class Mapping(NamedTuple):
    state: str
    code: str
    name: str
    test: str
    primary: tuple
    related: dict


def supplemental(gap):
    """Only explicitly labelled test links in the final cell route another surface."""
    paths = {}
    for labels, path in re.findall(r"\[([^\[\]]+?) · [^\]]+\]\(\.\./([^)]+)\)", gap):
        lanes = labels.split(", ")
        if (lanes != [s for s in SURFACES if s in lanes] or paths.keys() & set(lanes)
                or not re.fullmatch(r"[a-z0-9_/-]+_tests\.blood", path) or Path(path).is_absolute()):
            raise ValueError(f"invalid supplemental test: {labels} {path}")
        paths.update(dict.fromkeys(lanes, path))
    return paths


def reference(cell):
    link = re.fullmatch(r"\[([^\]]+)\]\(\.\./([a-z0-9_/-]+\.(?:blood|py))\)", cell)
    if not link or Path(link[2]).is_absolute():
        raise ValueError(f"invalid repository reference {cell}")
    return link[1], link[2]


def mappings(document, capabilities):
    """Check routing even in a documentation-only checkout used by the renderer."""
    groups = {key: row["group"] for row in capabilities
              if row["kind"] == "contracted" for key in row["contract_ids"]}
    sections = set()
    group = None
    entries = {}
    for line in document.splitlines():
        if line.startswith("## "):
            group = line[3:]
            if group in sections or group not in groups.values():
                raise ValueError(f"invalid implementation group {group}")
            sections.add(group)
        if not line.startswith("|") or line in (HEADER, "| --- | --- | --- | --- | --- |"):
            continue
        ids, mapping, code, test, gap = (field.strip() for field in line.strip("|").split("|"))
        match = re.fullmatch(r"pending|recorded(?: \(([^()]+)\))?", mapping)
        if not match or not gap.strip(" —-"):
            raise ValueError(f"invalid mapping or missing gap for {ids}")
        state = mapping.split()[0]
        subset = tuple(match[1].split(", ")) if match[1] else ()
        related = supplemental(gap)
        label, path = reference(code)
        name, case = reference(test)
        dev_tool = group == "CAP-AGENT-UX" and path.startswith("tools/agent-bench/") and path.endswith(".py")
        if label != path or not (path.endswith(".blood") or dev_tool) or path.endswith(("_tests.blood", "package.blood")):
            raise ValueError(f"invalid implementation path {path}")
        if not (case.endswith("_tests.blood") or case.endswith(".py") and name.startswith("test_")):
            raise ValueError(f"invalid test path {case}")
        for key in ids.split(", "):
            if key in entries or key not in groups or groups[key] != group:
                raise ValueError(f"duplicate or misrouted contract {key} in {group}")
            entries[key] = Mapping(state, path, name, case, subset, related)
    missing = groups.keys() - entries.keys()
    if missing:
        raise ValueError(f"missing implementation entries {sorted(missing)}")
    return entries


def surface_routes(data, entries):
    """The owner scopes the check. The ledger identifies what the named test covers."""
    def validated(key, scope):
        if not isinstance(scope, list) or scope != [s for s in SURFACES if s in scope]:
            raise ValueError(f"invalid surface scope for {key}")
        return scope

    groups = {g["id"]: validated(g["id"], g["surfaces"]) for g in data["groups"]}
    routes = {}
    for row in data["capabilities"]:
        if row["kind"] != "contracted":
            if "surfaces" in row:
                raise ValueError(f"uncontracted candidate has surface assignments: {row['id']}")
            continue
        key, = row["contract_ids"]
        scope = validated(key, row.get("surfaces", groups[row["group"]]))
        entry = entries[key]
        subset = entry.primary
        if subset != tuple(s for s in scope if s in subset):
            raise ValueError(f"invalid test surfaces for {key}")
        if entry.state == "recorded" and len(scope) > 1 and not subset:
            raise ValueError(f"name the tested surfaces for {key}")
        covered = subset or (scope if entry.state == "recorded" else ())
        if entry.related.keys() - set(scope) or entry.related.keys() & set(covered):
            raise ValueError(f"invalid supplemental surfaces for {key}")
        routes[key] = {s: s in covered for s in scope}
    return routes


def check_files(root, entries):
    for key, (_, path, name, case, *routing) in entries.items():
        related = routing[1] if routing else {}
        for relative in (path, case, *related.values()):
            file = root / relative
            if not file.is_file() or not file.resolve().is_relative_to(root.resolve()):
                raise ValueError(f"{key} missing local file {relative}")
        body = (root / case).read_text(encoding="utf-8")
        if case.endswith(".blood"):
            expected = rf'^test "{re.escape(name)}" \{{'
        else:
            expected = rf"^    def {re.escape(name)}\(self\):"
        if len(re.findall(expected, body, re.M)) != 1:
            raise ValueError(f"{key} missing or ambiguous test {name} in {case}")


if __name__ == "__main__":
    progress = ROOT / "PROGRESS"
    data = json.loads((progress / "capabilities.json").read_text(encoding="utf-8"))
    entries = mappings((progress / "implementation.md").read_text(encoding="utf-8"), data["capabilities"])
    surface_routes(data, entries)
    check_files(ROOT, entries)
    counts = Counter(row[0] for row in entries.values())
    print(f"{len(entries)} ID mappings, {counts['recorded']} recorded, {counts['pending']} pending. No tests executed.")
