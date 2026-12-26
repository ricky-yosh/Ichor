# Prioritized architecture decision queue

**Proposals for review.** Start with [accepted decisions](../decisions-made/README.md)
and the [current implementation queue](../../PROGRESS/queue.md). Review the
remaining choices individually. Record each approval and its rationale in
the decision index. Neither a beta implementation nor a design reference
approves a proposed workflow, library, protocol detail or target.

| Priority | Decision and proposed starting point | Evidence/exit condition |
| --- | --- | --- |
| P0.1 | [Identity and ECS](runtime/ecs-design.md): distinguish authored, asset, instance and live identity; specify storage-independent lifetimes | [`ECS-*`](runtime/ecs-design.md#testable-contracts): rename, duplicate, nested instantiation, delete/recreate and restart traces; approve [identity question](../open-questions/scope/object-identity.md) |
| P0.2 | [Execution and composition](runtime/execution-design.md): establish owners, tick phases, barriers, plugin dependency and adapter contracts | [`EXE-*`](runtime/execution-design.md#contract-index): trace conflicting jobs, pause/step, initialization failure and teardown against both reference genres |
| P0.3 | [Shared authoring](tooling/session-design.md) and [Agent/Debug CLI](tooling/agent-interface.md): define revision, transactions, discovery, subscriptions, retry and undo semantics | [`SES-DISC-001`, `SES-CONFLICT-005`, `SES-RETRY-006`, `SES-RESUME-007`, `SES-UNDO-009`, `SES-REDO-010`, `SES-CURSOR-021`](tooling/session-design.md#testable-contract-ids) cover two clients, concurrent edits, a lost reply, reconnect, permission to reverse another writer's work and history under load. Use the [M3 pilot](tooling/scene-edit-verification.md) for the edit subset. GUI convergence (`SES-CONVERGE-012`) follows at M6. |
| P0.4 | [Code-first source/build lifecycle](runtime/code-workflow.md) with distinct project snapshot, candidate, active catalog, restart and optional reload/debug tiers | Trace E2E-CODE-001–005. [Blood experiments](../research/blood-experiment-plan.md) B-01/B-05/B-06 gate qualification for the declared mechanisms. |
| P0.5 | [Content](delivery/content-design.md): schema ownership, persisted identity, import/cook, migration and reload boundaries | [`CONTENT-*`](delivery/content-design.md#agent-test-ids): trace rename/reimport, unknown component, old scene, failed reload and [pinned/stale export](delivery/distribution.md) |
| P1.1 | [Thin frontend](tooling/frontend-integration.md) and [reactive canvas](tooling/reactive-canvas.md): semantic descriptors, local layout, backend-native viewport authority | E2E-UI-001–004; qualify native surface/remote profiles separately; GUI event and layout fixtures remain owners. |
| P1.2a | [Headless verification](tooling/verification-design.md): choose replay scope, checkpoints and debug provenance | [`VER-REPLAY-001/002`, `VER-ART-001`](tooling/verification-design.md#testable-contract-ids): replay headlessly and report first divergent tick and retained artifacts; no renderer or capture prerequisite (M5). |
| P1.2b | [Visual verification](tooling/verification-design.md): choose visual comparison and capture provenance for presentation profiles | [`VER-VIS-001/002`](tooling/verification-design.md#testable-contract-ids): capture the same fixture offscreen, report capture tolerance and provenance; depends on headless replay evidence and applicable presentation capability (M6), not required by a headless-only profile. |
| P1.3 | [Rendering](presentation/rendering-design.md) including shader interface, graph boundary, frame history and [preview resolution](presentation/presets/resolution.md) | [`RENDER-*`](presentation/rendering-design.md#testable-contracts): 2D/3D frame traces, resize/camera cut/reset and fallback matrix. Review [workspace precedence and refusal](presentation/presets/inspection.md#workspace-restart-and-one-off-final) and [gameplay parity](../../PROGRESS/presets.md) separately. |
| P1.4a | [Target profile and performance budgets](performance-design.md): approve target/device, workload envelope and acceptance policy before qualification | Before M7 runs, approve and pin profile, minimum device, fixture revisions, workload/settings, metric definitions, measurement lanes, thresholds or compatible baseline and variance rules, and allowed fallbacks. No qualification or performance result is required for this approval; pending thresholds block qualification. |
| P1.4b | [Target qualification signoff](delivery/qualification-design.md): review the results against the preregistered profile and budgets | After M7 and before M8 release approval, review current applicable [`QUAL-01`–`QUAL-09`](delivery/qualification-design.md#future-contract-tests) and [`PERF-01`–`PERF-06`](performance-design.md#future-contract-tests) evidence for the pinned profile. Record acceptance or rejection, limitations and exact evidence/manifest digests; never change thresholds retroactively to accept a run. |
| P1.5 | [Runtime service integration](simulation/integration-workflow.md) covers action, pose, event, lease and optional network correction boundaries | M5 uses E2E-RUN-001–005 as applicable and E2E-RUN-007 for music. Check duplicate external intent and explicit unsupported rollback. E2E-RUN-006 client parity requires authorized GUI observers at M6. |
| P2 | Integrate each existing [subsystem](README.md) through its service/adapter contract; preserve [physics portability](../decisions-made/physics-backends.md) | [PHYS and cross-service tests](simulation/physics.md) · [service contracts](service-contracts.md); compare candidates with the same fixtures, explicit required/optional features and measured costs. Required unsupported cells preclude a general-purpose winner; approve coverage/quality gates before scoring. |

**Parallel decisions:** [Asset-generation/optimization and package workflow](delivery/asset-workflow.md), [game release/update and save compatibility](game-development-workflows.md) need explicit availability, quality, retention and migration policies before product qualification. These can be designed now; profile-specific implementation waits for evidence.

Review the [local diagnostics policy](tooling/copy-diagnostics.md#recording-policy)
for the app and backend alongside shared authoring. Shipped-game crash
reporting remains a separate product question.

**Parallel evidence.** Review the [local Blood probes](../../PROGRESS/blood-runs.md)
against [B-01 through B-08](../research/blood.md). Scope gaps in ownership,
concurrency, ABI, schemas, modules and devices to each target. Platform,
device and workload selection can proceed alongside P0 reviews and must
precede performance claims.

For P1.1, preserve [personal workspaces](../decisions-made/editor-workspaces.md).
Qualify host behavior with the [Maximize witness](tooling/canvas-contract-map.md#zoom-round-trip).
Test [integrated tabs and native shortcuts](tooling/canvas-experience.md#workspace-controls)
and [named layouts with explicit sharing](tooling/personal-layouts.md).
Check [Follow off and deliberate review](tooling/canvas-events.md#review-a-job-result)
with real input and concurrent jobs. Resolve [missing comparisons](../design/revisions.md)
before approving additional variants. Preserve [human control](../decisions-made/engine-control.md)
under every option.

For the [approved creator workflows](../../PROGRESS/creator-workflows.md),
review reference scope and acceptance authority at P0.3, editable music
sources at P0.5, interaction at P1.1 and isolated play and audio evidence
at P1.2a and P1.5. Compare the [open design options](../research/creator-workflows.md)
without reopening product scope.

If assessing [dense previews](tooling/session-design.md#control-and-preview-data)
at P1.1 or [optional locomotion](simulation/physics.md#character-control)
at P1.5, keep the comparison separate from the required baseline.
P1.4a must pin applicable variants and budgets before device runs.

## Authoring review

Keep the [five approved capabilities and S05](../decisions-made/asset-authoring.md).
The following choices affect what can be recovered or played.

- **P0.3 · Draft protection.** [Private crash recovery](../decisions-made/editor-workspaces.md#owner-clarifications)
  supersedes the suspension-only proposal. Storing unsaved source carries
  a disclosure risk. Qualify [protected storage, purge and reauthorization](tooling/draft-recovery.md)
  per host and editor kind. Keep service receipt durability independent.
  Recovery never authorizes an edit.
- **P0.5 · Large source storage.** A self-contained snapshot simplifies
  backup but must fit the current 128 MiB limit. Recommend [immutable
  blocks rooted in bsqlite](tooling/authoring/README.md#large-inputs-and-recovery)
  for large assets. Before adoption verify interruption, complete backup,
  restore and reclamation with old readers. Keep the same project authority.
- **P0.5 · Terrain that folds over itself.** Recommend a tiled height
  field plus independent meshes for caves and bridges. Volumetric sculpting
  needs a different seam, storage and collision contract. Review it only
  if creators must carve undercuts in one continuous source.
- **P1.5 · Cinematics and gameplay.** Recommend view and visual pose
  ownership with explicit game triggers. Letting a sequence also drive
  bodies or game events would need authority, skip and rollback rules.
  Keep those writes with gameplay pending that review.

**Unapproved controls and tools.** Review [gizmo and snap semantics](../../PROGRESS/matrix.md#design-s03)
(08, 10 and S03), [camera guides](../../PROGRESS/matrix.md#design-13),
terrain material painting, [shader graphs](../../PROGRESS/matrix.md#design-21),
[tile painting and auto-tiling](../../PROGRESS/matrix.md#design-23),
[standalone animation curves](../../PROGRESS/matrix.md#design-26),
[rigging](../../PROGRESS/matrix.md#design-27) and [animation graph editing](../../PROGRESS/matrix.md#design-28)
separately. Existing animation, material and tile behavior keeps its own
scope. Apply the [toolbar and layout decision](../decisions-made/editor-workspaces.md)
independently of the exploratory artwork.

## End-to-end acceptance fixtures

These are proposed design traces, not implementation work or a change to the approved game scope.

- **Shared animated door.** Start with two headless clients. Rename the door, edit its material and test a conflicting Undo. Instantiate twice and advance the [isolated test clock](tooling/agent-debug.md#boundary-normal-cli-versus-debug-cli). Repeat with the editor and capture at M6. Check save, reload, mesh reimport and pinned export.
- **2D crowded room:** move multiple actors, add/remove components, issue queries across structural changes, replay recorded input headlessly, then compare a rendered frame at a known tick.
- **3D animated environment:** load assets (streaming is a separate optional, not-yet-qualified lane), update camera and poses, use fixed-step physics, supply motion vectors and history resets; compare adapter capabilities and quality tiers without claiming numerical equivalence.
- **Extension failure:** register a component and operation, reject a missing required capability, unwind partial initialization, migrate its data and verify removal leaves no dangling resource/command.

Each trace records project revision, world and session IDs, selected profiles, schema/content versions, adapter versions and outcomes as appropriate. Link individual contract IDs from the relevant design deep dives. Contract tests are future executable acceptance criteria, not tests passing today.
