# Ichor progress

**Design and tracking baseline — not implementation evidence.** Start here when working on Ichor. At `1d82dd3`, the architecture has 223 proposed acceptance contracts and no executed engine tests, approved target profile, or available Blood toolchain evidence. The product goal remains a full, general-purpose 2D/3D code-first Blood engine; the milestone order is a path to evidence, not a feature cut or deadline.

## Where to look

| Need | Canonical location |
| --- | --- |
| Which decisions are missing, stale or still open | [Repository readiness audit](readiness-audit.md) |
| What capabilities exist and which requirements/tests cover them | [Capability registry](capabilities.json) · [baseline matrix](matrix.md) |
| What to measure before promoting an uncontracted candidate | [Scope and profile review](scope-review.md) |
| What implementation work depends on what | [Milestone dependency map](milestones.md) · [gate registry](gates.json) |
| How the first audition differs from full sound authoring | [Sound plan and Blood gates](sound-design.md) |
| Which architecture choices are approved; what Blood must establish | [Decision and probe index](decisions.md) |
| How to report implemented/verified/blocked work and qualify a release | [Evidence and maintenance workflow](evidence.md) |
| What was independently audited and what remains | [Coverage audit](coverage.md) |
| Why this tracking model instead of a manual feature checklist | [Research and alternatives](research.md) |

## One source of truth per concern

- Product scope and actual contract text stay in [architecture and decisions](../docs/README.md). A `CAP-*` requirement identifies a capability and its primary contract-owner document and exact ID; it does not copy the assertions.
- The [registry](capabilities.json) routes each contracted leaf to one explicit ID in its owner file. Additional scope and profile-evidence candidates own no contract IDs and require review before promotion. Map new or moved IDs exactly once. Cross-domain fixtures can reuse an ID without counting it again.
- Milestones refer to capabilities and progressively scoped fixture gates, not independently maintained feature percentages or dates.
- Decisions remain in [accepted decisions](../docs/decisions-made/README.md) and [decision queue](../docs/architecture/decision-queue.md); Blood probes remain in [research](../docs/research/blood.md).
- Future implementation, fixture manifests and immutable runner records are evidence sources. Generate status from records for the exact profile and build, never manually mark a whole capability passing.

### Baseline status

The [generated matrix](matrix.md) reports current counts. All contract leaves
are planned. No fixture manifest, runner result or verified profile is
registered. M0 design review can proceed. M1 needs an accessible toolchain
and B-01 evidence to exit. [Later stages](milestones.md) depend on the
decisions and probes needed by each profile.

## Traceability and future automation

Schema v2 separates non-counting groups, exact contractual leaves, and uncontracted design scope candidates. The architecture remains the authoritative assertion text. A scope candidate records a documented design/research area with no dedicated acceptance contract, not an approved feature or a completed implementation. Its milestone is indicative, not an approved dependency.

The renderer validates unique IDs, owner paths, scope sources, milestone references, and the full canonical inventory. It emits a definition digest and matrix, which are reproducible at the checkout containing this registry and renderer. The baseline commit identifies the architecture corpus, not the revision introducing the tracking tools.

For future evidence, join the exact contract ID to registered fixture/profile and immutable result; derive status, freshness and blockers from the exact tuple. Never infer a pass from a source commit or research document.

## Working with this directory

Humans and agents update the relevant canonical owner document, decision or fixture, then the registry only when its routing/count changes. Use the evidence workflow for actual runs and keep historical results retrievable. Review the changed scope, prerequisite and oracle before accepting a promotion. Never use PROGRESS as a duplicate backlog, a replacement for an ADR, or a place to invent passing evidence.

### Reproduce the inventory and matrix

From the repository root:

```sh
python PROGRESS/tools/render.py
python PROGRESS/tools/render.py --check
```

The documentation-only renderer does not execute engine tests. The second command fails on matrix drift. Review parser conventions and inventory changes together; no runtime evidence is created.
