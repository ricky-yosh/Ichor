# Coverage audit

**Architecture baseline: 1d82dd3. Tracking revision: this checkout.**
The earlier audit's 205 owner checks plus 18 end-to-end additions gave the
original 223. The [matrix](matrix.md) includes subsequent changes, including
six [sound design checks](sound-design.md), the
[editor zoom case](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip),
two [local diagnostics checks](../docs/architecture/tooling/copy-diagnostics.md#acceptance),
the [workspace preference check](../docs/architecture/presentation/presets/inspection.md#workspace-selection)
and eight [creator workflow checks](creator-workflows.md).
Historical snapshots do not add extra owners.

The [Blood testing review](../docs/research/blood-verification.md)
replaces the planned Tear runner. The [M3 fixture](../docs/architecture/tooling/scene-edit-verification.md)
still samples `SES-TYPE-002`, `SES-CONFLICT-005`, `SES-ATOMIC-019`,
`AG-EDIT-001` and the revision case of `AG-EDIT-005`. The review compared all 241 owner definitions and milestone assignments
with `2d46f84`. They are unchanged. The pilot retains the original action
table, rejection observations, rollback witness and control. Register the
revised procedure before use. The real fixture, harness and CI evidence
remain outstanding.

See [alignment findings](alignment.md) for changes since the earlier
[readiness review](readiness-audit.md).
The [current decision guide](decisions.md#approved-decisions) traces the
accepted directions to owners and milestones. It separates the preview
policy (`1777fc0`, `c2428d4`) from the optional protocol
(`4aee134`, `5310292`) and locomotion (`f445596`, `67bf655`) studies.

| Inventory | Count | Evidence |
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

The [accepted directions](../docs/decisions-made/README.md) include the two
reference genres. The queue and gate manifests remain unapproved. First select
the [prototype scene](../docs/open-questions/scope/first-game.md) and target/device,
then review identity and execution, authoring authority, source/build and
content policies. Resolve transport, schema,
compatibility, physics units/tolerance, replay, optional service profiles,
render history/quality, asset provenance, save/update policy and measurable
workload budgets. No library or adapter is selected.

The [Linux and macOS setup checks](../docs/research/blood-setup.md) leave B-01 open.
That gate requires a repeatable build on the first target.
B-02 ownership, B-03 native ABI, B-04
concurrency, B-05 schemas, B-06 modules, B-07 host services and B-08
numeric/timing/profiling remain incomplete. Use claim-scoped prerequisites;
do not infer support from candidate research. No Q-level or milestone is
qualified. The next defensible evidence is a pinned B-01 run and reviewed
profile/fixture manifest, not a subjective progress percentage.

Reproduce the audit inventory using `python PROGRESS/tools/render.py --check`.
This checks documentation routing and consistency only, not engine behavior.

## Report scope by revision

This checkout follows the [native PR Artifacts policy](projections-native.md#what-leaves-the-runner)
from [`main` at 4c20df7](https://github.com/ricky-yosh/Ichor/commit/4c20df77c97a1765562fbc8f4e762fb2c7fbf36f).
The six [sound checks](sound-design.md) count in the ordinary comparison.
If either snapshot includes any of them, the [pending disclosure scope](tools/projection_scope.py)
blocks the entire interactive report. Use the [current offline checks](projections-native-checks.md#local-only).

At `58969e7`, the legacy Pages and ZIP workflow failed
`test_projection_matches_registry_and_preview_allowlist` and
`test_owner_allowlist_covers_registry` because its lists excluded the
`SOUND` family and owner. Replacing that workflow did not approve disclosure.
