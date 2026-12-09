# Ichor progress

**Design and tracking baseline — not implementation evidence.** Start here when working on Ichor. At `1d82dd3`, the architecture has 223 proposed acceptance contracts and no executed engine tests, approved target profile, or available Blood toolchain evidence. The product goal remains a full, general-purpose 2D/3D code-first Blood engine; the milestone order is a path to evidence, not a feature cut or deadline.

## Where to look

| Need | Canonical location |
| --- | --- |
| What capabilities exist and which requirements/tests cover them | [Capability registry](capabilities.json) · [baseline matrix](matrix.md) |
| What implementation work depends on what | [Milestone dependency map](milestones.md) |
| Which architecture choices are approved; what Blood must establish | [Decision and probe index](decisions.md) |
| How to report implemented/verified/blocked work and qualify a release | [Evidence and maintenance workflow](evidence.md) |
| Why this tracking model instead of a manual feature checklist | [Research and alternatives](research.md) |

## One source of truth per concern

- Product scope and actual contract text stay in [architecture and decisions](../docs/README.md). A `CAP-*` requirement identifies a capability and its primary contract-owner document/prefix; it does not copy the assertions.
- The [registry](capabilities.json) is the one maintained requirements-to-contract routing table. The prefix selector is scoped to its owner file's contract definitions (not mentions/examples). Its expected count is a deliberate drift check. New or moved IDs must be reviewed and mapped exactly once; cross-domain fixtures may reference the same IDs without counting additional owner contracts.
- Milestones refer to capabilities and progressively scoped fixture gates, not independently maintained feature percentages or dates.
- Decisions remain in [accepted decisions](../docs/decisions-made/README.md) and [decision queue](../docs/architecture/decision-queue.md); Blood probes remain in [research](../docs/research/blood.md).
- Future implementation, fixture manifests and immutable runner records are evidence sources. Generate status from records for the exact profile and build, never manually mark a whole capability passing.

### Baseline status

All 30 capability requirements are `planned`; the 223 checks are specified/unimplemented. No fixture manifest, runner result or verified profile is registered here. Implementation eligibility is blocked by absent B-01/toolchain evidence and unresolved dependent choices (design preparation can proceed); unresolved evidence is a blocker for dependent work, not a failed engine test. No percentage or release date is implied.

## Traceability and future automation

The registry schema is intentionally small: `id`, `name`, repo-relative `contract_source`, literal `contract_prefix`, `expected_count`, and `primary_milestone` per row. The baseline version and count are explicit. To generate a report, a future tool would:

1. Parse the canonical contract definition rows/bullets in each owner document; the shared service table defines its IDs within the assertion column. Do not count prose references, code examples, probes (B-01–08), or historical inventory tables as definitions.
2. Match the owner path and literal prefix; reject nonexistent paths, duplicate definition IDs, zero/different expected counts, orphaned or multiply owned IDs, unknown milestone IDs, and drift versus the full canonical inventory.
3. Join every resolved contract ID to its registered fixture/profile and immutable evidence record; derive status/freshness/blocker from the exact tuple. Missing evidence remains planned/implemented but unverified; never infer a pass from a label or source commit.
4. Emit a human-readable capability/profile matrix and milestone readiness, with contract ID drill-down, trace to owner file, latest compatible records and explicit incomplete/unsupported/blocked reasons. Preserve raw evidence and link to exact artifacts.

The initial [matrix](matrix.md) is a generated, static review snapshot from the registry, not a second editable ledger. Change the registry/owner definitions, regenerate the matrix and validate counts together. The production report generator, evidence store and CI runner are deferred until implementation; these docs do not create them.

For work outside the mapped contracts (including navigation/AI, procedural authoring, streaming and release service policies), consult the [unresolved capability gaps](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces). Register new requirements and owner contracts after scope review rather than equating 223 mapped checks with complete engine coverage.

## Working with this directory

Humans and agents update the relevant canonical owner document, decision or fixture, then the registry only when its routing/count changes. Use the evidence workflow for actual runs and keep historical results retrievable. Review the changed scope, prerequisite and oracle before accepting a promotion. Never use PROGRESS as a duplicate backlog, a replacement for an ADR, or a place to invent passing evidence.

### Reproduce the baseline traceability check and matrix

This documentation-only recipe runs from the repository root with Python 3. It checks the current owner definitions and writes the derived baseline matrix (no runtime/CI evidence is created). The parser reflects the current Markdown definition conventions; if a format changes, review the parser and count change together.

```python
import collections, json, re
from pathlib import Path

data = json.loads(Path("PROGRESS/capabilities.json").read_text())
rows = data["capabilities"]
definitions = collections.defaultdict(list)
owners = collections.defaultdict(list)
indexes = {"contract-audit.md", "audit-verdict.md", "decision-queue.md",
           "agent-contract-map.md", "canvas-contract-map.md", "end-to-end-audit.md"}
pattern = r"(?:\|\s*|-\s+)`?((?:E2E|[A-Z]+)(?:-[A-Z]+)*-\d+)\b"
for path in Path("docs/architecture").rglob("*.md"):
    if path.name in indexes:
        continue
    for line in path.read_text().splitlines():
        match = re.match(pattern, line)
        if path.name == "service-contracts.md" and not match:
            match = re.search(r"`(SVC-[A-Z]+-\d+)`:", line)
        if match and not match[1].startswith("B-"):
            definitions[match[1]].append(path.as_posix())

assert len({row["id"] for row in rows}) == len(rows)
for row in rows:
    selected = [key for key, paths in definitions.items()
                if row["contract_source"] in paths
                and key.startswith(row["contract_prefix"])]
    assert len(selected) == row["expected_count"] > 0, row["id"]
    for key in selected:
        owners[key].append(row["id"])
assert set(owners) == set(definitions)
assert all(len(paths) == 1 for paths in definitions.values())
assert all(len(capabilities) == 1 for capabilities in owners.values())
assert len(owners) == data["expected_contract_count"]

# Regenerate the initial planned-only snapshot; once actual evidence exists,
# use the implementation's evidence-aware report generator instead.
assert data["default_lifecycle"] == "planned"
lines = ["# Capability and readiness matrix", "",
         "**Generated baseline view from [capabilities.json](capabilities.json), "
         "not an editable status ledger.** All requirements below are planned; "
         "no qualified target profile or execution evidence exists. The primary "
         "milestone is the main integration/verification checkpoint, not a "
         "prerequisite for beginning work on the capability.", "",
         "| Requirement | Capability | Contract owner / selector | Planned checks | Primary milestone | Status |",
         "| --- | --- | --- | ---: | --- | --- |"]
for row in rows:
    lines.append(f"| {row['id']} | {row['name']} | "
                 f"[Owner](../{row['contract_source']}) · "
                 f"`{row['contract_prefix']}*` | {row['expected_count']} | "
                 f"{row['primary_milestone']} | planned |")
lines += [f"| **Total** | **{len(rows)} requirements** | Canonical owner definitions | "
          f"**{len(owners)}** | — | **0 verified** |", "",
          "Per-profile readiness will be derived from [evidence](evidence.md). "
          "Unmapped product scope remains explicitly open in the "
          "[workflow gaps](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces)."]
Path("PROGRESS/matrix.md").write_text("\n".join(lines) + "\n")
print(f"{len(rows)} requirements, {len(owners)} uniquely mapped contract definitions")
```

This recipe does not validate engine behavior. The initial review also checked that all nine milestone IDs resolve, their incoming edges form an acyclic graph, and every registry row identifies an existing primary milestone.
