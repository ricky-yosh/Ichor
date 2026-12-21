"""Construct the complete approved data model for the native PR viewer."""
import hashlib
import json

import preview
from preview import check

VERSION = "0.10.0"
COMPARATOR = "sha256:3a757034ef540d7529d4165be02353e6f441824db29157ae425151ca2fcd7eb6"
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
        configuration=dict(declared=[], files=[]), toolchain=dict(projections=VERSION),
        reproducibility="unknown", limitations=[])
    return dict(format="projections.extraction", version=0, projection=PROJECTION,
                digest=hashlib.sha256(canonical(graph)).hexdigest(), extraction=graph,
                provenance=provenance)


def expected(merge, head, left, right, groups):
    """Independent allowlist for the entire embedded document, including metadata."""
    before = extraction(merge, left)
    after = extraction(head, right)
    preview.validate(groups)
    check(any(groups))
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
                attribution=dict(status="same", differences=[], unrecorded=[]))
