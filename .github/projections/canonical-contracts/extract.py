"""Extract canonical definitions from the examined revision, not this script's."""
import json
import sys
from pathlib import Path, PurePosixPath

# Runner executes this approved definition's code for both revisions.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "PROGRESS/tools"))
from contract_definitions import INDEXES, parse_definitions


def extract(request):
    if request["protocolVersion"] != 0:
        raise ValueError("unsupported Projections extractor protocol")
    repository = request["repository"]
    root = Path(repository["root"]).resolve()
    manifest = Path(repository["files"]["file"])
    files = json.loads(manifest.read_text(encoding="utf-8"))

    def documents():
        for relative in files:
            if (not relative.startswith("docs/architecture/")
                    or not relative.endswith(".md") or relative in INDEXES):
                continue
            path = PurePosixPath(relative)
            if path.as_posix() != relative or any(part == ".." for part in path.parts):
                raise ValueError("invalid architecture source path")
            candidate = root.joinpath(*path.parts)
            if candidate.resolve(strict=True) != candidate or not candidate.is_file():
                raise ValueError("architecture source must be a regular file, not a symlink")
            with candidate.open("rb") as source:
                contents = source.read(1048577)
            if len(contents) > 1048576:
                raise ValueError("architecture source exceeds 1 MiB")
            # Match Path.read_text's universal newline handling.
            yield relative, contents.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")

    definitions = parse_definitions(documents())
    if not definitions:
        raise ValueError("no canonical definitions found")
    entities = []
    for contract_id, entries in sorted(definitions.items()):
        if len(entries) != 1:
            raise ValueError(f"duplicate canonical contract: {contract_id}")
        owner, definition = entries[0]
        entities.append({
            "id": contract_id,
            "kind": "contract",
            "label": contract_id,
            "data": {"owner": owner, "definition": definition},
            "evidence": [{"kind": "file", "source": owner}],
        })
    return {"protocolVersion": 0, "schema": "graph/v0",
            "entities": entities, "relationships": []}


if __name__ == "__main__":
    json.dump(extract(json.load(sys.stdin)), sys.stdout, ensure_ascii=True, sort_keys=True)
    print()
