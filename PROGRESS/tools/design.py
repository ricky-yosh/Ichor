"""Join the editor catalog to the matrix. Only the catalog owns media paths."""
from collections import defaultdict
from pathlib import Path
import re


def catalog(directory):
    assets = {p.relative_to(directory).as_posix() for p in directory.rglob("*")
              if p.is_file() and p.suffix.lower() in {".png", ".mp4"}}
    used = set()
    items = {}
    for line in (directory / "README.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ["):
            continue
        first, second = (s.strip() for s in line.strip("|").split("|"))
        match = re.fullmatch(r"\[([RS]?\d{2}) ([^\]]+)\]\(([^)]+)\)", first)
        if not match or match[1] in items:
            raise ValueError(f"invalid or duplicate design ID: {first}")
        key, title, path = match.groups()
        paths = [path]
        if not key.startswith("S") and second != "—":
            clip = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", second)
            if not clip:
                raise ValueError(f"invalid clip for {key}")
            paths.append(clip[1])
        for i, path in enumerate(paths):
            video = i == 1 or key.startswith("S")
            folder, extension = ("ux-videos/", ".mp4") if video else ("ui-images/", ".png")
            # R03 uses the shared S01 transition. A paired clip can carry two screen IDs.
            expected = "S01" if video and key == "R03" else key
            prefix = re.match(r"([rs]?\d{2})(?:-([rs]?\d{2}))?-", Path(path).name)
            if (path not in assets or not path.startswith(folder) or not path.endswith(extension)
                    or not prefix or expected.lower() not in prefix.groups()
                    or not (directory / path).resolve().is_relative_to(directory.resolve())
                    or not (directory / path).stat().st_size):
                raise ValueError(f"invalid design asset for {key}: {path}")
            used.add(path)
        items[key] = (title, paths)
    if not items or used != assets:
        raise ValueError(f"empty catalog or unlisted design assets: {sorted(assets - used)}")
    return items


def design_index(root, data, gates):
    items = catalog(root / "docs/design")
    links = defaultdict(list)
    checks = {k for row in data["capabilities"] for k in row["contract_ids"]}
    candidates = {row["id"] for row in data["capabilities"] if row["kind"] == "uncontracted"}
    decisions = {d["id"]: d["source"] for d in gates["accepted_decisions"]
                 if d["status"] == "accepted-direction"}

    def describe(row, gap=False):
        fields = {"basis", "related", "boundary"} if gap else {"id", "basis", "related", "boundary"}
        if set(row) != fields:
            raise ValueError(f"unexpected design fields: {row}")
        basis, related, note = row["basis"], row["related"], row["boundary"]
        if (not isinstance(related, list) or len(set(related)) != len(related)
                or set(related) - checks - candidates or not note.strip() or re.search(r"[|\r\n]", note)):
            raise ValueError(f"invalid design routing: {row}")
        if basis in decisions:
            basis = f"[{basis}](../{decisions[basis]})"
        elif basis not in ({"Proposed"} if gap else {"Explore", "Review", "Proposed"}):
            raise ValueError(f"unknown design basis: {basis}")
        if row["basis"] != "Explore" and not checks.intersection(related):
            raise ValueError(f"missing contract for {row}")
        owners = " · ".join(f"[{k}](#{k.lower()})" for k in related) or "No contract"
        return f"{basis} | {owners} | {note} |"

    records = {r["id"]: r for r in data["design_references"]}
    if len(records) != len(data["design_references"]) or records.keys() != items.keys():
        raise ValueError(f"duplicate or mismatched design IDs: {sorted(records.keys() ^ items.keys())}")
    media = {p for _, paths in items.values() for p in paths}
    counts = f"{len(items)} IDs, {sum(p.endswith('.png') for p in media)} PNGs and {sum(p.endswith('.mp4') for p in media)} MP4s"

    def shortcuts(selected):
        return " ".join(f"[{key}](#design-{key.lower()})" for key in selected) or "none"

    review = shortcuts(k for k, r in records.items() if r["basis"] == "Review")
    unmatched = shortcuts(k for k, r in records.items() if not r["related"])
    lines = ["## Design references", "",
             f"[Catalog](../docs/design/README.md) · {counts}. Each clip is counted once, including shared transitions. "
             "Use the catalog for timings. In Design IDs, **none** calls out an editor check without a reference. "
             "The [missing states](#design-gaps) can also affect partially illustrated workflows.", "",
             "**D-…** links the approved behavior only. **Proposed** points to a planned check. "
             "**Explore** has no approved requirement for the depicted tool or interaction. "
             "**Review** flags a scope or authority question. Related IDs can cover just the underlying operation. "
             "**GAP-…** remains an uncontracted candidate. "
             "[Final appearance is open](../docs/decisions-made/native-storage-and-ui.md). "
             "No image or clip grants approval or [proves behavior](evidence.md#ui-acceptance).", "",
             f"- **Scope questions** · {review}",
             f"- **No related contract or candidate** · {unmatched}", "",
             "| State or interaction | Media | Basis | Related IDs | Scope and limits |",
             "| --- | --- | --- | --- | --- |"]
    for key, (title, paths) in items.items():
        record = records[key]
        files = " · ".join(f"[{Path(p).suffix[1:].upper()}](../docs/design/{p})" for p in paths)
        lines.append(f'| <a name="design-{key.lower()}"></a>**{key}** {title} | {files} | {describe(record)}')
        for owner in record["related"]:
            links[owner].append(f"[{key}](#design-{key.lower()})")
    lines.extend(["", "## Design gaps", "",
                  "These states lack a dedicated comparison even when another part of the workflow has a clip. "
                  "Keep the owner check. Use [the decision queue](../docs/architecture/decision-queue.md) for open choices.", "",
                  "| Basis | Related IDs | Missing state or transition |", "| --- | --- | --- |"])
    for row in data["unillustrated"]:
        lines.append(f"| {describe(row, gap=True)}")
        for owner in row["related"]:
            if "[missing states](#design-gaps)" not in links[owner]:
                links[owner].append("[missing states](#design-gaps)")
    return links, lines + [""]
