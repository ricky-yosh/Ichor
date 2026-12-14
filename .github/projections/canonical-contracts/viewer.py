"""Build the upstream graph viewer using only the public contract inventory."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zlib

import preview
from preview import check

# Projections 0.5.0 linux-amd64. The shell includes the Ichor title and all scripts.
BINARY_SHA256 = "10a70abe6e93da11cfcf962b85ef47d0c66a97b707838c57f0158e4fc46dd6c1"
SHELL_SHA256 = "fd28f2e503fa730e4b8255f6db3a54bcf12871178a71b5a465f2f395d797f609"
COMPARATOR = "sha256:5730233fafc52ccbbc338b4fe93a4c3068cfd002f03d12593ea65b8282120636"
PROJECTION = dict(id="canonical-contracts", title="Ichor canonical contract changes", renderer="graph")


# Approval covers these owner files, independently of the PR's registry or paths.
OWNERS = frozenset("docs/architecture/" + p for p in """
delivery/asset-workflow.md
delivery/content-design.md
delivery/distribution.md
delivery/qualification-design.md
game-development-workflows.md
performance-design.md
presentation/rendering-design.md
runtime/code-workflow.md
runtime/ecs-design.md
runtime/execution-design.md
service-contracts.md
simulation/integration-workflow.md
simulation/physics.md
tooling/agent-authoring.md
tooling/agent-debug.md
tooling/agent-discovery.md
tooling/agent-interface.md
tooling/agent-ux.md
tooling/canvas-events.md
tooling/canvas-experience.md
tooling/canvas-layout.md
tooling/copy-diagnostics.md
tooling/frontend-integration.md
tooling/reactive-canvas.md
tooling/session-design.md
tooling/verification-design.md
""".split())


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def extraction(sha, definitions):
    """Reconstruct each entity from the parser's single owner and exact definition."""
    check(preview.SHA.fullmatch(sha) and 0 < len(definitions) <= 1000)
    preview.validate([list(definitions), [], []])
    entities = []
    for key, entries in sorted(definitions.items()):
        [(owner, text)] = entries
        check(owner in OWNERS and isinstance(text, str) and 0 < len(text) <= 8192)
        check(all(c.isprintable() or c == "\n" for c in text))
        check(preview.parse_definitions([(owner, text)]) == {key: [(owner, text)]})
        entities.append(dict(id=key, kind="contract", label=key,
                             data=dict(owner=owner, definition=text)))
    graph = dict(schema="graph/v0", protocolVersion=0, entities=entities, relationships=[])
    check(len(canonical(graph)) <= 512 * 1024)
    definition = dict(PROJECTION, extractor="public-contracts")
    provenance = dict(
        revision=dict(kind="commit", commit=sha, ref=sha, dirty=False),
        definition=definition,
        definitionDigest="sha256:" + hashlib.sha256(canonical(definition)).hexdigest(),
        extractor=dict(id=definition["extractor"], version="1"),
        configuration=dict(declared=[], files=[]), toolchain=dict(projections="0.5.0"),
        reproducibility="unknown", limitations=[])
    return dict(format="projections.extraction", version=0, projection=PROJECTION,
                digest=hashlib.sha256(canonical(graph)).hexdigest(), extraction=graph,
                provenance=provenance)


def expected(merge, head, left, right, groups):
    """Independent allowlist for the entire embedded document, including metadata."""
    before = extraction(merge, left)
    after = extraction(head, right)
    preview.validate(groups)
    added, modified, removed = groups
    changes = []
    for ids, status in zip(groups, ("added", "modified", "removed")):
        for key in ids:
            changes.append(dict(id=key, collection="entities", status=status,
                                before=[] if status == "added" else [key],
                                after=[] if status == "removed" else [key],
                                correspondence="exact" if status == "modified" else "none"))
    phases = (("remove", removed), ("restructure", modified), ("add", added))
    steps = [dict(kind=kind, changes=sorted(ids)) for kind, ids in phases if ids]
    return dict(format="projections.comparison", version=0, before=before, after=after,
                comparator=dict(id="default", digest=COMPARATOR),
                comparison=dict(protocolVersion=0, order=dict(reverse="mirror"),
                                changes=sorted(changes, key=lambda c: c["id"]), steps=steps),
                attribution=dict(status="same", differences=[], unrecorded=[]),
                notices=[f"Compared saved extractions: before is before.json (extracted from commit "
                         f"{merge[:12]}), after is after.json (extracted from commit {head[:12]})."])


def embedded(html):
    """Exclude only the paired nonce and gzip data when checking the viewer pin."""
    check(len(html) <= 8 * 1024 * 1024)
    nonce = re.search(rb"nonce-([a-f0-9]{32})'", html)
    payload = re.search(rb'<script type="application/json" id="projections-export">\{"document":"([A-Za-z0-9+/=]+)"', html)
    check(nonce and payload and html.count(nonce[1]) == 2 and html.count(payload[1]) == 1)
    check(b'<script type="module" nonce="' + nonce[1] + b'">' in html)
    shell = html.replace(payload[1], b"").replace(nonce[1], b"")
    check(hashlib.sha256(shell).hexdigest() == SHELL_SHA256)
    data = base64.b64decode(payload[1], validate=True)
    # v0.5.0 emits one member with no optional name, comment or trailing data.
    check(data[:10] == bytes.fromhex("1f8b08000000000002ff"))
    stream = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = stream.decompress(data, 2097153)
    check(len(raw) <= 2097152 and stream.eof and not stream.unused_data)
    return raw


def render(merge, head, left, right, groups):
    document = expected(merge, head, left, right, groups)
    binary = Path(os.environ["ICHOR_PROJECTIONS_BIN"]).resolve(strict=True)
    with binary.open("rb") as stream:
        check(hashlib.file_digest(stream, "sha256").hexdigest() == BINARY_SHA256)
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        for side in ("before", "after"):
            (directory / f"{side}.json").write_bytes(canonical(document[side]))
        subprocess.run(
            [str(binary), "compare", "--before-extraction", "before.json",
             "--after-extraction", "after.json", "--html", "index.html", "--json"],
            env={"HOME": tmp, "TMPDIR": tmp, "PATH": "/usr/bin:/bin"}, cwd=tmp,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            check=True, timeout=30)
        html = (directory / "index.html").read_bytes()
    check(embedded(html) == canonical(document))
    return html
