"""Validate the design source map in a checkout, including shallow clones."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from design import ALIASES, RETIRED, catalog


ROOT = Path(__file__).resolve().parents[2]
COLUMNS = "original bytes sha256 edition routes canonical disposition reason".split()


def inventory(root):
    source = root / "docs/design/provenance.tsv"
    with source.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != COLUMNS:
            raise ValueError("invalid provenance columns")
        return list(reader)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def validate(root, rows):
    routes = defaultdict(set)
    for key, (_, paths) in catalog(root / "docs/design").items():
        for name in paths:
            routes["docs/design/" + name].add(key)
    for diagram in (root / "docs/architecture/tooling/mockups").glob("*.svg"):
        routes[diagram.relative_to(root).as_posix()].add("diagram")
    seen, retired, retained, hashes = set(), set(), {}, {}
    declared = defaultdict(set)
    for row in rows:
        if set(row) != set(COLUMNS) or not all(row.values()):
            raise ValueError("incomplete provenance row")
        original, name, role = (row[k] for k in ("original", "canonical", "disposition"))
        keys = set(row["routes"].split(","))
        if (original in seen or not original.startswith(("docs/design/", "docs/architecture/tooling/mockups/"))
                or ".." in Path(original).parts or "\\" in original or Path(original).as_posix() != original
                or not re.fullmatch("[0-9a-f]{64}", row["sha256"]) or int(row["bytes"]) <= 0):
            raise ValueError(f"invalid or duplicate source: {original}")
        seen.add(original)
        if role == "superseded":
            if name != "-" or len(keys) != 1 or not keys <= RETIRED - retired:
                raise ValueError(f"invalid retirement: {original}")
            retired.update(keys)
            continue
        if name not in routes or not keys <= routes[name]:
            raise ValueError(f"unrouted media: {original}")
        fingerprint = (int(row["bytes"]), row["sha256"])
        if name not in hashes:
            path = root / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"unsafe media: {name}")
            hashes[name] = (path.stat().st_size, digest(path))
        if hashes[name] != fingerprint:
            raise ValueError(f"size or hash mismatch: {original}")
        if role == "duplicate":
            continue
        if declared[name].intersection(keys):
            raise ValueError(f"duplicate route: {original}")
        declared[name].update(keys)
        if role == "alias":
            if len(keys) != 1 or ALIASES.get(row["routes"]) not in routes[name]:
                raise ValueError(f"unapproved alias: {original}")
            continue
        expected = ("historical" if keys == {"diagram"} else "shared" if len(keys) > 1
                    else "alternative" if "/alternatives/" in name else "primary")
        if role != expected or name in retained:
            raise ValueError(f"wrong disposition: {original}")
        retained[name] = fingerprint
    if declared != routes or retired != RETIRED or set(retained) != routes.keys():
        raise ValueError("incomplete media coverage")
    if len(set(retained.values())) != len(retained):
        raise ValueError("duplicate physical media")
    return sorted(retained)


def decode(path):
    if path.suffix == ".svg":
        if ET.parse(path).getroot().tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"invalid diagram: {path}")
        return 0
    metadata = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,nb_frames,duration", "-of", "json", str(path)])
    stream, = json.loads(metadata)["streams"]
    if min(stream["width"], stream["height"]) <= 0:
        raise ValueError(f"missing dimensions: {path}")
    movie = path.suffix == ".mp4"
    if movie:
        duration = float(stream["duration"])
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError(f"invalid duration: {path}")
    trace = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "2", "-i", str(path),
        "-map", "0:v:0", "-fps_mode", "passthrough", "-progress", "pipe:1", "-f", "null", "-"])
    frames = int(re.findall(rb"^frame=(\d+)$", trace, re.M)[-1])
    if frames < 1 or frames != (int(stream["nb_frames"]) if movie else 1):
        raise ValueError(f"incomplete decode: {path}")
    return frames if movie else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decode", action="store_true", help="also decode stills and clips with ffprobe/ffmpeg")
    args = parser.parse_args()
    originals = inventory(ROOT)
    files = validate(ROOT, originals)
    print(len(originals), "sources,", len(files), "distinct files,", dict(Counter(Path(p).suffix for p in files)))
    if args.decode:
        print(sum(decode(ROOT / p) for p in files), "video frames. Stills decoded and SVG roots parsed.")
