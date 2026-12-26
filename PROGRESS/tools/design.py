"""Join the editor catalog to the matrix. Only the catalog owns media paths."""
from collections import defaultdict
from pathlib import Path
import re


STILLS = {".png", ".jpg", ".jpeg"}
DESIGN_ID = r"(?:[RS]?[0-9]{2}|(?:UI|UX)-[0-9]{3})"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
# Only these explicitly scoped routes can reuse another ID's primary file.
ALIASES = {"UI-100": "UI-071", "UI-096": "UI-103"}
RETIRED = {"UI-093", "UI-094"}
PAIRS = {"r01-r02", "25-26", "33-34", "44-45", "50-51"}


def valid_asset(directory, path, key, video, alternative):
    """No escaped links, ambiguous prefixes, symlinks or inferred UI/UX pairs."""
    if not re.fullmatch(r"(?:[a-z0-9-]+/)+[a-z0-9-]+\.[a-z0-9]+", path):
        return False
    file = directory / path
    if (file.resolve() != file or not file.is_file() or not file.stat().st_size
            or ("alternatives" in Path(path).parts[:-1]) != alternative):
        return False
    if video:
        if not path.startswith("ux-videos/") or file.suffix != ".mp4":
            return False
    elif not path.startswith("ui-images/") or file.suffix not in STILLS:
        return False
    if key.startswith(("UX-", "UI-")):
        owner = key if alternative else ALIASES.get(key, key)
        return file.name.startswith(owner.lower() + "-")
    if video:
        if key == "R03":
            return file.name.startswith("s01-")
        for pair in PAIRS:
            if key.lower() in pair.split("-"):
                return file.name.startswith(pair + "-")
        if re.match(r"[rs]?[0-9]{2}-[rs]?[0-9]{2}-", file.name):
            return False
    return file.name.startswith(key.lower() + "-")


def catalog(directory):
    if directory.absolute() != directory.resolve():
        raise ValueError("unsafe design directory")
    directory = directory.resolve()
    assets = set()
    for p in directory.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"unsafe design symlink: {p.name}")
        if p.is_file() and p.suffix.lower() in STILLS | {".mp4"}:
            assets.add(p.relative_to(directory).as_posix())
    items = {}
    index = (directory / "README.md").read_text(encoding="utf-8")
    pages = {p.name for p in directory.glob("catalog-*.md")}
    if pages != set(re.findall(r"\]\((catalog-[a-z0-9-]+\.md)\)", index)):
        raise ValueError("missing or unlinked design catalog page")
    documents = [index] + [(directory / p).read_text(encoding="utf-8") for p in sorted(pages)]
    for document in documents:
        for line in document.splitlines():
            if not line.startswith(("| [", "| UI-", "| UX-")):
                continue
            cells = [s.strip() for s in line.strip("|").split("|")]
            first = LINK.fullmatch(cells[0])
            match = re.fullmatch(f"({DESIGN_ID}) (.+)", first[1] if first else cells[0])
            if not match or match[1] in items:
                raise ValueError(f"invalid or duplicate design ID: {cells[0]}")
            key, title = match.groups()
            independent = key.startswith(("UI-", "UX-"))
            if independent:
                if len(cells) != 3 or cells[2] != f"[scope](../../PROGRESS/matrix.md#design-{key.lower()})":
                    raise ValueError(f"missing or wrong matrix route for {key}")
            elif len(cells) != 2:
                raise ValueError(f"invalid design columns for {key}")
            if key in RETIRED:
                if first or not cells[1].startswith("Superseded") or LINK.search(cells[1]):
                    raise ValueError(f"retired design has active media: {key}")
                items[key] = (title, [])
                continue
            if not first:
                raise ValueError(f"missing design asset for {key}")
            paths = [first[2]]
            if independent:
                # A second link is a distinct revision of this very study.
                extra = LINK.findall(cells[1])
                if extra and (len(extra) != 1 or extra[0][0] != "alternative"):
                    raise ValueError(f"invalid alternative for {key}")
                paths.extend(p for _, p in extra)
            elif not key.startswith("S") and cells[1] != "—":
                clip = LINK.fullmatch(cells[1])
                if not clip:
                    raise ValueError(f"invalid clip for {key}")
                paths.append(clip[2])
            for i, path in enumerate(paths):
                video = key.startswith(("S", "UX-")) or (not independent and i == 1)
                if not valid_asset(directory, path, key, video, independent and i == 1):
                    raise ValueError(f"invalid design asset for {key}: {path}")
            items[key] = (title, paths)
    for key, owner in ALIASES.items():
        if key in items and (owner not in items or items[key][1][0] != items[owner][1][0]):
            raise ValueError(f"unresolved design alias for {key}")
    used = {p for _, paths in items.values() for p in paths}
    if not items or used != assets:
        raise ValueError(f"empty catalog or unlisted design assets: {sorted(assets - used)}")
    return items


def studio_links(ledger, items):
    """Join the recovered v3 tables by explicit clip ID, never by matching numbers."""
    clips = re.findall(r"^\d+:\d\d \| UX-(\d+) \| ", ledger, re.M)
    stills = re.findall(r"^(\d+) \| UX-(\d+) \| ", ledger, re.M)
    motion = [f"UX-{int(n):03}" for n in clips]
    atlas = [(f"UI-{int(n):03}", f"UX-{int(m):03}") for n, m in stills]
    # Include both logical uses of a shared primary. Earlier alternatives stay separate.
    for keys, suffix in ((motion, "-v3.mp4"), ([a for a, _ in atlas], "-v3.jpg")):
        primaries = {key for key, (_, paths) in items.items() if paths and paths[0].endswith(suffix)}
        if not keys or len(keys) != len(set(keys)) or set(keys) != primaries:
            raise ValueError(f"v3 ledger and catalog disagree for {suffix}")
    links = defaultdict(list)
    for still, clip in atlas:
        if clip not in motion:
            raise ValueError(f"unknown v3 source for {still}: {clip}")
        links[still].append(clip)
        links[clip].append(still)
    return links


def design_index(root, data, gates):
    items = catalog(root / "docs/design")
    studio = studio_links((root / "docs/design/sea-glass-v3.md").read_text(encoding="utf-8"), items)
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
        elif basis not in ({"Proposed"} if gap else {"Explore", "Review", "Proposed", "Conflict", "Evidence pending", "Superseded"}):
            raise ValueError(f"unknown design basis: {basis}")
        if not gap and (row["id"] in RETIRED) != (row["basis"] == "Superseded"):
            raise ValueError(f"invalid retirement: {row}")
        if row["basis"] not in {"Explore", "Superseded", "Conflict", "Evidence pending"} and not checks.intersection(related):
            raise ValueError(f"missing contract for {row}")
        owners = " · ".join(f"[{k}](#{k.lower()})" for k in related) or "No contract"
        return f"{basis} | {owners} | {note} |"

    records = {r["id"]: r for r in data["design_references"]}
    if len(records) != len(data["design_references"]) or records.keys() != items.keys():
        raise ValueError(f"duplicate or mismatched design IDs: {sorted(records.keys() ^ items.keys())}")
    media = {p for _, paths in items.values() for p in paths}
    counts = (f"{len(items)} IDs, {sum(p.endswith('.png') for p in media)} PNGs, "
              f"{sum(p.endswith(('.jpg', '.jpeg')) for p in media)} JPEGs and "
              f"{sum(p.endswith('.mp4') for p in media)} MP4s")

    def shortcuts(selected):
        return " ".join(f"[{key}](#design-{key.lower()})" for key in selected) or "none"

    review = shortcuts(k for k, r in records.items() if r["basis"] in {"Review", "Conflict", "Evidence pending"})
    unmatched = shortcuts(k for k, r in records.items() if not r["related"] and k not in RETIRED)
    lines = ["## Design references", "",
             f"[Catalog](../docs/design/README.md) · {counts}. Each clip is counted once, including shared transitions. "
             "Use the catalog for timings. In Design IDs, **none** calls out an editor check without a reference. "
             "The [missing states](#design-gaps) can also affect partially illustrated workflows.", "",
             "The [v3 ledger](../docs/design/sea-glass-v3.md#atlas-replacements) links stills to source clips in both directions. "
             "These links trace intent, including variants. Check [visual limits](../docs/design/revisions.md#revision-rulings) before comparison.", "",
             "**D-…** links the approved behavior only. **Proposed** points to a planned check. "
             "**Explore** has no approved requirement for the depicted tool or interaction. "
             "**Review** flags a scope or authority question. Related IDs can cover just the underlying operation. "
             "**GAP-…** remains an uncontracted candidate. "
             "**Conflict** or **Evidence pending** limits the comparison. **Superseded** points to a replacement. "
             "Alternatives document differences and carry no additional approval. "
             "No image or clip grants approval or [proves behavior](evidence.md#ui-acceptance).", "",
             f"- **Scope questions** · {review}",
             f"- **No related contract or candidate** · {unmatched}", "",
             "| State or interaction | Media | Basis | Related IDs | Scope and limits |",
             "| --- | --- | --- | --- | --- |"]
    def label(key, path):
        kind = Path(path).suffix[1:].upper()
        if "/alternatives/" in path:
            return f"alternative {kind}"
        return f"shared {kind}" if key in ALIASES else kind

    for key, (title, paths) in items.items():
        record = records[key]
        files = " · ".join(f"[{label(key, p)}](../docs/design/{p})" for p in paths) or "Retired"
        if key in studio:
            files += " · " + ("from " if key.startswith("UI-") else "stills ") + shortcuts(studio[key])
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
