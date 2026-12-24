# Coverage audit

**Historical inventory through `14c5001` · 22 December 2026.** Use the
[matrix](matrix.md) for today's owners and counts, the [implementation
ledger](implementation.md) for tests and gaps, and [run records](work.md)
for results. Links below open the corresponding files in this checkout.

The [integration review](../docs/architecture/end-to-end-audit.md) added
18 checks to 205, giving 223 at `1d82dd3`. The next 18 comprised
six [sound design checks](sound-design.md), the
[editor zoom case](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip),
two [local diagnostics checks](../docs/architecture/tooling/copy-diagnostics.md#acceptance),
the [workspace preference check](../docs/architecture/presentation/presets/inspection.md#workspace-selection)
and eight [creator workflow checks](creator-workflows.md).

The [runner review](../docs/research/blood-verification.md) retired the Tear
proposal. All 241 definitions and milestone assignments matched `2d46f84`.
The [scene edit pilot](../docs/architecture/tooling/scene-edit-verification.md)
kept its action table, rejection observations, rollback witness and control.
The [Blood harness](../verification/README.md) and [CI replays](work.md#continuous-builds)
followed this review.

See [alignment findings](alignment.md) for changes since the earlier
[readiness review](readiness-audit.md).
The [current decision guide](decisions.md#approved-decisions) traces the
accepted directions to owners and milestones. It separates the preview
policy (`1777fc0`, `c2428d4`) from the optional protocol
(`4aee134`, `5310292`) and locomotion (`f445596`, `67bf655`) studies.

| Inventory at review | Count | Reference |
| --- | ---: | --- |
| Canonical acceptance IDs | 241 | Exact owner leaves and definition digest in the [matrix](matrix.md) |
| Non-counting capability groupings | 35 | [Registry](capabilities.json) |
| Additional scoped candidates | 68 | 62 [scope questions](scope-review.md#scope-review), including [Character Control](../docs/research/physics/locomotion/README.md) and [dense previews](../docs/research/engine-protocol/transforms/README.md), and 6 [profile evidence gaps](scope-review.md#missing-profile-evidence) |
| Accepted direction decisions | 8 | [Canonical decision index](../docs/decisions-made/README.md) |
| Architecture decision queue items | 13 | [P0/P1/P2](../docs/architecture/decision-queue.md) |
| Parallel decision references | 17 | [Gate registry](gates.json) |
| Blood qualification probes | 8 | [B-01–08](../docs/research/blood.md) |
| Target qualification levels | 5 | [Q0–Q4](../docs/architecture/delivery/qualification-design.md#qualification-ladder) |
| Subsystem dependency relationships | 28 | [Canonical dependency table](../docs/architecture/dependencies.md) |
| Milestone candidates | 9 | [M0–M8](milestones.md) |
| Full acceptance claims established by this inventory | 0 | [Code and test references](implementation.md) identify partial coverage. A verified claim requires a reviewed scope, fixture manifest and [run evidence](evidence.md). |

Each [candidate comparison](scope-review.md) identifies evidence beyond the
existing boundary checks. For example, a cue can play correctly offline
while streaming still loses samples on a device. Inclusion grants no approval.
Cross-owner relations in the gate registry are examples. The end-to-end
owner tables give the exact source references.

This inventory predates [bsqlite and native Blood UI](../docs/decisions-made/native-storage-and-ui.md)
and the [local development probes](blood-runs.md#local-observations).
See [pending decisions](decisions.md#pending-decisions) for the remaining
profile choices. The [progress checks](README.md#reproduce-the-inventory-and-matrix)
validate routing in the checkout where they run.

## Historical reporting scope

At `58969e7`, two report checks failed because the publication lists
excluded the [sound family](sound-design.md) and its owner. The
[policy at 4c20df7](https://github.com/ricky-yosh/Ichor/commit/4c20df77c97a1765562fbc8f4e762fb2c7fbf36f)
kept all six checks in the inventory while withholding interactive reports
that included them. Retiring the reports grants no disclosure approval.
