# Decision and evidence status

Use the [decision index](../docs/decisions-made/README.md) for product
direction and the [module map](../docs/architecture/dependencies.md) for
interfaces. Follow the IDs below into the [generated matrix](matrix.md)
and [milestones](milestones.md). See the [beta work ledger](work.md) for
actual local runs. Formal release and target approvals remain open.

## Approved decisions

| Accepted direction | Architecture and module | Where to check it |
| --- | --- | --- |
| [D-BLOOD](../README.md) | [Code-first projects](../docs/architecture/runtime/code-workflow.md#residual-end-to-end-contracts) and [execution](../docs/architecture/runtime/execution-design.md) | M1 B-01 boot, M3 [headless schemas and transport](../docs/research/blood-experiment-plan.md#sequencing-and-stopping-rules), M4 [source, compile and package](matrix.md#cap-code-flow--code-first-projectbuildreloaddebug-lifecycle) including `E2E-CODE-005`, M5 `SVC-SCRIPT-001`, M6 editor parity and [M7 packaged candidate](../docs/architecture/delivery/distribution.md#release-closure) |
| [D-NATIVE-STORAGE-UI](../docs/decisions-made/native-storage-and-ui.md) | [Private bsqlite snapshots](../docs/architecture/tooling/session-design.md#project-storage) and [native Rune client](../docs/architecture/tooling/frontend-integration.md#contract-routing-and-end-to-end-ui-checks) | M3 [SES-RETRY-006](matrix.md#ses-retry-006) and [SES-ATOMIC-019](matrix.md#ses-atomic-019). M6 SES-CONVERGE-012, [E2E-UI-001–004](matrix.md#e2e-ui-001), [GUI-UX-005/007](matrix.md#gui-ux-005), GUI-LAYOUT-008, SUPPORT-002 and the future [GUI-FOUND-001](matrix.md#gui-found-001). M7 [QUAL-09](matrix.md#qual-09) package exclusions. |
| [D-2D-3D](../docs/decisions-made/game-targets.md) | [Both reference fixtures](../docs/architecture/game-development-workflows.md#representative-profile-fixtures-proposed-registrations), [modular rendering](../docs/architecture/presentation/rendering-design.md#testable-contracts) and [simulation](../docs/architecture/simulation/README.md) | M4 [shared build and asset checks](../docs/architecture/delivery/release-trace.md), M5 `E2E-RUN-001`, M6 [snapshot and graph](matrix.md#cap-render--render-boundary-shader-temporal-and-capture-contracts), M8 `E2E-PROD-001` |
| [D-JSON-RPC](../docs/decisions-made/engine-control.md) | [Regular and Debug CLI](../docs/architecture/tooling/agent-interface.md), [shared backend](../docs/architecture/tooling/session-design.md#control-and-preview-data) | M3 [first headless edit](../docs/architecture/tooling/agent-contract-map.md#first-headless-edit), [SES-DEBUG-015](matrix.md#ses-debug-015) and [Debug CLI](matrix.md#cap-debug--development-debug-cli-and-diagnostics), M5 `VER-RUN-002`, M7 [packaged rejection](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile) |
| Same decision, human control | [History](../docs/architecture/tooling/agent-discovery.md#scoped-history-fixture) and [live editor](../docs/architecture/tooling/canvas-contract-map.md#character-comparison-fixture) | M3 `AG-READ-002/003`, `SES-UNDO-009`, `SES-REDO-010`. M6 `SES-CONVERGE-012`, `GUI-UX-002`, [layout](matrix.md#cap-gui-layout--independent-layout-and-windows) and [events](matrix.md#cap-gui-event--typed-event-projection-recovery-and-motion-budgets) |
| [Live pause and Step](../docs/decisions-made/engine-control.md#pausing-a-live-world) | [World editing](../docs/architecture/tooling/session-design.md#moving-a-paused-door) and [queued input](../docs/architecture/simulation/input.md#paused-input) | [Paused door check](../docs/architecture/tooling/agent-debug.md#paused-door-check) at M3 under `SES-DEBUG-015`, M5 isolated `VER-RUN-002` with [recovery](../docs/architecture/runtime/step-recovery.md) and M6 visible `SES-CONVERGE-012` |
| [D-PHYS-API](../docs/decisions-made/physics-backends.md) | [Physics adapters](../docs/architecture/simulation/physics.md#fixture-profile-contracts) | M2 `EXE-BACKEND-001`, M5 [physics checks](matrix.md#cap-phys--physics-adapter-boundary-invariants) and `SVC-ANIM-002`, M6 diagnostic parity, M7 [QUAL-03](../docs/architecture/delivery/qualification-design.md#future-contract-tests) for portability claims |
| [D-PREVIEW](../docs/architecture/presentation/presets/README.md) | [Saved choice](../docs/architecture/presentation/presets/inspection.md#workspace-selection) and [resolver proposal](../docs/architecture/presentation/presets/resolution.md) | M3 [SES-PREVIEW-023](matrix.md#ses-preview-023), repeated with the editor at M6. [Gameplay parity, Final and recovery](presets.md) span M5–M8. [GAP-RENDER-PRESETS](matrix.md#gap-render-presets) keeps implementation choices open. |
| [D-POINT-TELL](../docs/decisions-made/point-and-tell.md) | [Scene and replay targets](../docs/architecture/tooling/point-and-tell.md) | M3 [AG-EDIT-006](matrix.md#ag-edit-006) and M6 [GUI-UX-009](matrix.md#gui-ux-009) · [Checklist](creator-workflows.md#point--tell) |
| [D-PLAYABLE-PREVIEW](../docs/decisions-made/playable-previews.md) | [Private play and explicit acceptance](../docs/architecture/tooling/playable-previews.md) | M5 [VER-RUN-004](matrix.md#ver-run-004) and [SES-PREVIEW-024](matrix.md#ses-preview-024), M6 [GUI-UX-010](matrix.md#gui-ux-010) · [Checklist](creator-workflows.md#playable-previews) |
| [D-MUSIC-AUTHORING](../docs/decisions-made/music-authoring.md) | [Editable music and game binding](../docs/architecture/tooling/music-authoring.md) | M4 [E2E-ASSET-003](matrix.md#e2e-asset-003), M5 [E2E-RUN-007](matrix.md#e2e-run-007) and M6 [GUI-UX-011](matrix.md#gui-ux-011) · [Checklist through M7](creator-workflows.md#music-authoring) |
| [D-EDITOR-WORKSPACES](../docs/decisions-made/editor-workspaces.md) | [Owner clarifications](../docs/decisions-made/editor-workspaces.md#owner-clarifications) and [design scope](matrix.md#design-references) | M6 [GUI-LAYOUT-001–014](matrix.md#gui-layout-001), [GUI-CMD-001](matrix.md#gui-cmd-001), [GUI-UX-002/005/006/008](matrix.md#gui-ux-002) and [GUI-EVENT-006/008–011](matrix.md#gui-event-006). Repeat [Zoom](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip), the [ledger and new checks](../docs/architecture/tooling/workspace-witnesses.md#ledger-checks) and [E2E-UI-004](matrix.md#e2e-ui-004) on device. |
| [D-ASSET-AUTHORING](../docs/decisions-made/asset-authoring.md) | [Source edits and publication](../docs/architecture/tooling/authoring/README.md) | M3 [AUTHOR-001](matrix.md#author-001), M4 [AUTHOR-002](matrix.md#author-002), then the [workflow checks](queue.md#cross-stage-journeys). M6 mesh interaction requires [S05](matrix.md#mesh-workspace-001). M7 repeats play in the installed game. |

The [development and CI policy](../AGENTS.md#model-based-testing) uses
Blood and ordinary integration tests. The [runner comparison](../docs/research/blood-verification.md)
found no distinct Ichor case requiring Tear. The [M3 scene-edit pilot](../docs/architecture/tooling/scene-edit-verification.md)
uses the real service and two CLI clients. Its [evidence and limits](work.md#scene-edit-pilot)
remain separate from the default beta checks. Keep verification tools out of releases.

## Pending decisions

The [decision queue](../docs/architecture/decision-queue.md) lists proposals for review.
The [local beta](implementation.md#beta-workflows) makes working choices
for these workflows. The table tracks decisions about supported profiles
and approval to ship. It does not measure implementation progress.

| Area | Status and next decision | Canonical scope/evidence |
| --- | --- | --- |
| Identity/ECS, execution and session policies | Pending review | [P0.1–P0.3](../docs/architecture/decision-queue.md) cover identity, barriers and [revision, retry and reversal policies](../docs/open-questions/tooling/shared-session.md) within the agreed shared backend. |
| Code/build lifecycle, content/publication | Pending review | [P0.4–P0.5](../docs/architecture/decision-queue.md) cover the release policy. Local builds use explicit restart and pinned publication. |
| Frontend/canvas, verification, rendering | Pending review | [`decision-queue.md` P1.1–P1.3](../docs/architecture/decision-queue.md); P1.2a headless replay evidence at M5; P1.2b visual capture at M6 for presentation profiles. Qualify native/remote profiles separately. |
| Targets/performance and runtime integration | Pending review | [`decision-queue.md` P1.4–P1.5](../docs/architecture/decision-queue.md); P1.4a approves target, workload and thresholds before M7; P1.4b reviews the resulting evidence before M8. Service capability profiles are not selected. |
| Local app recording and retention | Open for support profiles | [D-LOCAL-DIAGNOSTICS](../docs/architecture/tooling/copy-diagnostics.md#recording-policy) |
| Additional libraries and backends | Candidate selection deferred | The [native database and UI](../docs/decisions-made/native-storage-and-ui.md) are selected. Additional candidates follow [qualification design](../docs/architecture/delivery/qualification-design.md). |
| Asset/update/save policy and optional richer profiles | Release policy open | The [local installer](../engine/delivery/README.md#install-and-update) supports update, migration and rollback. Review [parallel decisions](../docs/architecture/decision-queue.md) before expanding the support policy. |
| Sound cue design and audition | Open for profiles that include it | [D-SOUND-DESIGN](sound-design.md#open-decisions) |
| Creator workflow qualification | Device and hands-on review open | [Point & Tell, trials and Music](creator-workflows.md) have local implementation paths. Compare alternatives in [creator workflow research](../docs/research/creator-workflows.md). |

**Research candidates.** Compare [typed CBOR for dense previews only](../docs/research/engine-protocol/transforms/README.md)
with batched JSON. Compare [learned balance and fully learned locomotion](../docs/research/physics/locomotion/checks.md)
with [clip-driven movement and rule-based powered ragdolls](../docs/research/physics/locomotion/fixtures.md).
Neither study selects a dependency or shipping default.
[Scope review](scope-review.md) tracks missing contracts. A successful baseline test cannot qualify a candidate.

## Blood qualification gates

All eight gates remain **incomplete for target qualification**. Local
[development fixtures](blood-runs.md#local-observations) exercised all eight,
including ownership, linkage, scheduling, migration and restart. Read the
[limitations](blood-runs.md#gaps) and [later CI results](work.md#continuous-builds)
before reusing any observation. A process probe cannot cover a physical
device, and a sample timing cannot set a budget.

Use the [gate list](queue.md#blood-and-target-qualification) for current
prerequisites and status, the [probe definitions](../docs/research/blood.md#proposed-qualification-probes)
for the decisions each informs and the [experiment plan](../docs/research/blood-experiment-plan.md)
for fixtures and fallbacks.

### Evidence gate

A gate result can be published only with the available prerequisites and evidence. A missing toolchain or unrun probe is incomplete, not a fabricated run. For actual attempts, record a
pinned compiler/runtime version, target/device, flags, prerequisites, expected
and observed behavior, reproducible command, environment fingerprint, and
retained logs/artifacts. `unsupported` qualifies only an explicitly narrowed
profile with an approved fallback; `incomplete` never qualifies a dependent
claim. Until then, implementation and performance claims remain unqualified.

### Now vs deferred

Use the [local beta checks](work.md#beta-audit) for development feedback.
Formal qualification still calls for selecting a target, reviewing
P0.1–P0.5 and approving fixture manifests and result rules. See the
[platform qualification ladder](../docs/architecture/delivery/qualification-design.md)
for dependency ordering.
