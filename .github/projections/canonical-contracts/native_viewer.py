"""Build a native PR artifact only from checked, complete contract snapshots."""
import base64
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zlib

import preview
from preview import check
import viewer

VERSION = "0.10.0"
BINARY = "58562e00e2127f7aae81c19183ca7df70cdc10d8fc790d417f1bcb47e324fb33"
SHELL = "ab7b5842c6195de1b8c0f5e5622f0808364c0a681a4b8e6fa918814c5b3f23bd"
COMPARATOR = "sha256:3a757034ef540d7529d4165be02353e6f441824db29157ae425151ca2fcd7eb6"
MAX_HTML = 6 * 1024 * 1024  # Leave room for the API response in our bounded client.


def comparison(base, head, counts=None):
    """Review locally or corroborate the source run's counts on trusted main."""
    check(preview.SHA.fullmatch(base) and preview.SHA.fullmatch(head))
    [merge] = preview.git("merge-base", "--all", base, head).decode().splitlines()
    left, right = preview.snapshot(merge), preview.snapshot(head)
    groups = [sorted(right.keys() - left.keys()),
              sorted(k for k in left.keys() & right.keys() if left[k] != right[k]),
              sorted(left.keys() - right.keys())]
    check(any(groups) and (counts is None or tuple(map(len, groups)) == counts))
    # Reuse the public field, ID and owner policy on BOTH sides. No partial graphs.
    document = viewer.expected(merge, head, left, right, groups)
    for side in ("before", "after"):
        document[side]["provenance"]["toolchain"]["projections"] = VERSION
    document["comparator"]["digest"] = COMPARATOR
    del document["notices"]  # v0.10.0 does not embed paths to the saved extractions.
    return document


def summary(document, before, after):
    """Reconstruct the script-free fallback from validated identifiers only."""
    changes = document["comparison"]["changes"]
    steps = document["comparison"]["steps"]
    digest = document["before"]["provenance"]["definitionDigest"]
    statuses = {c["id"]: c["status"] for c in changes}
    counts = [f"{n} {status}" for status in ("added", "removed", "modified")
              if (n := list(statuses.values()).count(status))]
    n, k = len(changes), len(steps)
    lines = ["Ichor canonical contract changes (projection canonical-contracts)",
             f"Comparing commit {before} with commit {after}.",
             f"Comparator: default. Definition: {digest}.",
             f"{n} change{'s' if n != 1 else ''} in {k} step{'s' if k != 1 else ''}: "
             + ", ".join(counts) + "."]
    for i, step in enumerate(steps, 1):
        lines += ["", f"Step {i} of {k} ({step['kind']})"]
        lines.extend(f"  {statuses[key].capitalize()} entity {key}" for key in step["changes"])
    return ("\n".join(lines) + "\n").encode()


def verify(html, document):
    """Pin all scripts and markup. Only three independently checked fields vary."""
    check(0 < len(html) <= MAX_HTML)
    before, after = (document[s]["provenance"]["revision"]["commit"][:12]
                     for s in ("before", "after"))
    commits = f"comparing commit {before} with commit {after}.".encode()
    check(b"(projection canonical-contracts), " + commits
          + f"\nMade with Projections {VERSION}.".encode() in html)
    fallback = summary(document, before, after)
    data = re.search(rb'<script type="application/json" id="projections-export">'
                     rb'\{"details":"panel","document":"([A-Za-z0-9+/=]+)"', html)
    check(data and b"<pre>" + fallback + b"</pre>" in html)
    shell = html
    for field in (commits, fallback, data[1]):
        check(shell.count(field) == 1)
        shell = shell.replace(field, b"")
    check(hashlib.sha256(shell).hexdigest() == SHELL)
    compressed = base64.b64decode(data[1], validate=True)
    check(compressed[:10] == bytes.fromhex("1f8b08000000000002ff"))
    stream = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = stream.decompress(compressed, 2097153)
    check(len(raw) <= 2097152 and stream.eof and not stream.unused_data)
    check(raw == viewer.canonical(document))


def render(document):
    binary = Path(os.environ["ICHOR_NATIVE_BIN"]).resolve(strict=True)
    with binary.open("rb") as stream:
        check(hashlib.file_digest(stream, "sha256").hexdigest() == BINARY)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        for side in ("before", "after"):
            (path / f"{side}.json").write_bytes(viewer.canonical(document[side]))
        # No repository, token, custom renderer, network browser or variable PNGs.
        # The upstream text fallback stays available when scripts are disabled.
        result = subprocess.run(
            [str(binary), "compare", "--before-extraction", "before.json",
             "--after-extraction", "after.json", "--pr-artifact", "report.html", "--json"],
            cwd=tmp, env={"HOME": tmp, "TMPDIR": tmp, "PATH": "/usr/bin:/bin",
                          "PROJECTIONS_BROWSER": str(path / "no-browser")},
            stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=60)
        check(result.stdout == viewer.canonical(document) + b"\n")
        with (path / "report.html").open("rb") as stream:
            html = stream.read(MAX_HTML + 1)
    verify(html, document)
    return html
