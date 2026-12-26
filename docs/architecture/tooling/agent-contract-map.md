# Agent interface contract coverage

For a proposed check, start with the [first headless edit](#first-headless-edit)
or [fixtures by profile](#control-fixtures-by-profile). See the [matrix](../../../PROGRESS/matrix.md#ag-disc-001)
for scoped references and the [ledger](../../../PROGRESS/implementation.md#cap-agent-disc)
for named tests and remaining work.

## Interface-only additions

The focused proposals cover CLI and agent UX gaps (`AG-*`) and local app
reports (`SUPPORT-*`). Preregister thresholds and fixtures before acceptance
runs. Preserve baseline IDs and report unsupported and incomplete separately.

| New ID(s) | Canonical specification | Shared fixture and new assertion |
| --- | --- | --- |
| AG-DISC-001–004 | [Discovery](agent-discovery.md#new-testable-contract-ids) | SES-DISC/CATALOG; compact projection, budget, delta and CLI equivalence |
| AG-READ-001–004 | [Selective inspection](agent-discovery.md#new-testable-contract-ids) | [Committed history cases for 002–003](agent-discovery.md#scoped-history-fixture), SES-READ/OBS/REDACT, selective pagination, scope/epoch binding and no silent substitution |
| AG-EDIT-001–005 | [Authoring](agent-authoring.md#authoring-specific-contracts) | SES-ATOMIC/CONFLICT and ECS/CONTENT; symbolic batch planning, canonical dependency ordering, convenience command mapping and reference-only generation rules |
| AG-EDIT-006 | [Point & Tell](point-and-tell.md) | Resolve and correct the instruction's scope headlessly. [Playable trials](playable-previews.md) use VER-RUN-004 and SES-PREVIEW-024 separately. |
| AUTHOR-001–002 | [Editable sources](authoring/README.md#two-writers-and-a-restart) | Compare typed CLI and RPC plans, race two writers and recover the published source after restart. |
| AG-DEBUG-001, AG-DIAG-001–002 | [Debug](agent-debug.md#contract-ids-and-reuse) | SES-DEBUG/VERIFY, VER and PERF. Disposable setup, client routing and bounded development instrumentation. |
| SUPPORT-001–002 | [Copy Diagnostics](copy-diagnostics.md#acceptance) | Ordinary app failures, bounded recovery and user-reviewed local export. Independent of Debug. |
| AG-JOB-001–002 | [Job lifecycle](agent-interface.md#interface-only-job-contract) | SES-RETRY, EXPORT-002, VER-ART; job identity across retries/cancellation and separate transaction/job/artifact outcomes |
| AG-UX-001–005 | [UX benchmark](agent-ux.md#new-contract-gaps-only-this-page) | The registered owner manifests; tokens, round trips, diagnosis, provenance and comparable correctness |

## First headless edit

**Proposed M3 walkthrough.** Give a fresh regular CLI client the authorized
endpoint and the [one-object scene](scene-edit-verification.md#one-trial) in a named
project. Start without a GUI, Debug capability or cached schemas.

1. Use [discovery](agent-discovery.md#cli-and-json-rpc-flow) to find the
   read and edit operations. Confirm the project and scene, resolve the
   root's persistent ID and inspect its name and revision. Compare the
   authorized catalog and read with a second JSON-RPC client of equal scope
   (`AG-DISC-001/002/004`, `AG-READ-001`).
2. [Plan a rename](agent-authoring.md#plan-validate-and-commit). Require
   zero changes until explicit apply. Both clients must then see the same
   object, new name, single revision increase and one committed transaction
   (`AG-EDIT-001`, `SES-EVENT-004`).
3. Repeat with the second client committing a different name between
   plan and apply.
   Require `conflict.stale_revision`, the other writer's value and no
   extra commit (`AG-EDIT-005`). Inspect [retained history](agent-discovery.md#committed-edit-lookup).

This walkthrough checks first use only. Also run the [model and integration
regressions](../../../AGENTS.md#model-based-testing) for covered workflows.
The [Blood pilot](../../../verification/README.md) drives two real CLI clients.
[Creating and compiling a project](../runtime/code-workflow.md#residual-end-to-end-contracts)
follows at M4. Measure [agent efficiency](agent-ux.md) separately at M7.

## Control fixtures by profile

| Stage | Required observations for the indicated claim |
| --- | --- |
| M3 headless | Use two authorized headless clients. Exercise [retry, stale writes, resnapshot and redaction](session-design.md#testable-contract-ids), CLI/RPC parity, [retained history](agent-discovery.md#scoped-history-fixture) and [authorized reversal](session-design.md#reversing-an-agent-edit). For [AG-JOB-001](agent-interface.md#interface-only-job-contract) assess only job identity and lost-acknowledgement reconciliation on a supported headless job. The [scene-edit pilot](scene-edit-verification.md) covers only its specified edit cases. |
| M4 content | Run both AG-JOB-001 cancellation cases on each supported import and build job. Check [SES-PREVIEW-020](session-design.md#testable-contract-ids) on actual pinned versus current exports with [E2E-ASSET-002](../delivery/asset-workflow.md#added-end-to-end-assertions). Retain the distinct edit, job and artifact outcomes. |
| M6 presentation | Run both AG-JOB-001 cancellation cases for capture, compare capture provenance under [E2E-UI-003](frontend-integration.md) and verify terminal-state parity for each included job kind with a real GUI and CLI. Exercise [review without interruption](canvas-contract-map.md#job-results-without-interruption). Require [SES-CONVERGE-012](session-design.md#testable-contract-ids). A headless run leaves these observations unverified. |

For [workspace preferences](../presentation/presets/inspection.md#workspace-selection),
run SES-PREVIEW-023 headlessly at M3 and repeat with an editor and
supported target at M6. For AG-JOB-002 at M3, commit an edit and fail
its headless preview job. Require separate outcomes and check retained
artifact identity or explicit absence. Real capture outcomes require M6.

For [Debug](../../../PROGRESS/matrix.md#cap-debug--development-debug-cli-and-diagnostics)
and [local diagnostics](../../../PROGRESS/matrix.md#cap-support--local-app-diagnostics-and-support-reports),
stage these proposed fixtures separately. Check the [implementation ledger](../../../PROGRESS/implementation.md#cap-debug)
for coverage limits.

- M3 runs the [paused door check](agent-debug.md#paused-door-check)
  headlessly under `SES-DEBUG-015`. Compare ordinary and privileged controls.
  Check world scope, observation and retries with `SES-SCOPE-008`,
  `SES-OBS-017`, `SES-CATALOG-013` and `SES-RETRY-006` using tick and
  consumption counters. Inject a failed tick with a controlled test system.
  Test [disposable setup](agent-debug.md#disposable-test-setup)
  on the development backend. Check [direct rejection](session-design.md#release-rejection)
  separately on a production-configured backend. For the CLI part of
  [SUPPORT-001/002](copy-diagnostics.md#acceptance),
  trigger a stale edit through the regular CLI without Debug. Match
  `conflict.stale_revision` across locales and restart. Deny a second scope.
- M4 adds the [failed import](copy-diagnostics.md#failed-import).
- M5 exercises [VER-RUN-002](verification-design.md#testable-contract-ids)
  through the regular CLI without Debug. Repeat the queue, retry and Step
  assertions in isolation. Separately repeat the development case with
  actual gameplay and physics counters. Neither may run during the door edit.
  Exercise [failure after native work](../runtime/step-recovery.md#fail-after-work-starts)
  on the chosen adapter. A test double at M3 cannot qualify recovery.
- M6 checks GUI preview, cancel and clipboard parity on a real host.
  In the separate development run for [E2E-RUN-006](../simulation/integration-workflow.md#missing-end-to-end-checks),
  repeat `SES-DEBUG-015` with the editor observing the session.
  Before Step compare the [visible door](canvas-events.md#accepted-cli-edit-observed-by-gui),
  inspector, CLI value, clock and pause state under `SES-CONVERGE-012`.
  Repeat with Follow off. Check the new snapshot at the same tick under
  [RENDER-SNAP-002](../presentation/rendering-design.md#testable-contracts).
  Match world, epoch, revision, camera and frame to the edited observation.
  Pick the door at X = 8 in the displayed frame. A physics query still
  pinned to the last simulated pose must say X = 2 and identify its phase.
  On Step verify the kinematic door enters physics at X = 8. Fail that
  Step separately. Show the confirmed pose and recovery state.
  Opening a panel must leave the ordinary client's capabilities unchanged.
- M7 checks [release closure](../delivery/distribution.md#release-closure).
  For the packaged app and backend, register repeat runs of the M3 owners
  AG-DEBUG-001, SES-DEBUG-011 and SUPPORT-001/002 in the M7 profile
  manifest. Keep their sole primary entry at M3. Repeat direct rejection
  and the ordinary stale-edit report without test hooks. A development
  run cannot qualify the release build.
  Require [Blood](../../research/blood-experiment-plan.md) B-01 builds,
  B-05 schemas and applicable B-07 filesystem and transport evidence.
  Add a clipboard probe for GUI profiles. Use the [native Blood UI](../../decisions-made/native-storage-and-ui.md#editor) path.

Register separate fixtures per claim under the [evidence rules](../../../PROGRESS/evidence.md).
The primary milestone identifies the first assessment. It cannot qualify
later fixtures or turn a missing implementation into a pass.

The [reactive canvas map](canvas-contract-map.md) routes GUI checks to the
same fixtures. See [pilot results and limits](../../../PROGRESS/work.md#scene-edit-pilot)
for the development runs. A partial run cannot qualify a profile.

## Historical baseline

The [contract audit](../contract-audit.md) mapped
144 IDs at `c1db781` to fixtures and owners. The table identifies which
operations to expose and which to keep internal. It requires neither
arbitrary ECS access nor RPC per frame.

| Baseline family (count) | Agent-facing exposure / underlying owner | Reuse / gap |
| --- | --- | --- |
| ECS (18) | Project objects and scene placements, scoped live entity references, semantic component type/query results, approved typed edits | Reuse identity, query, barrier, reference and invalid-handle fixtures. New selective-read paging/projection and authoring UX tests address interface-specific gaps only. |
| EXE (18) | Schedule/capability graph summaries, fixed clock controls, lifecycle diagnostics | Reuse barrier, access, plugin, deterministic execution and service adapter checks. No job queue or per-system arbitrary scheduler mutation via RPC. |
| SES (22) | Catalog, target and observation tokens, transaction validation/commit, retries, events, undo/redo, snapshot and debug gates | Reuse all 22 canonical protocol tests. Extend command projection/CLI envelope, batch authoring usability and compact diagnostics without redefining mutation semantics. |
| CONTENT (23) | Inspect asset identity/dependencies/status, import job, adopt generation, persistent references | Reuse dependency/cache/migration/generation and last-good fixtures. No direct GPU handle or cache writes. |
| RENDER (12) | Presentation mode/capability, captured artifact, validation summaries and selected graph/variant diagnostics | Reuse capture, lease, shader, history and offscreen tests. Render passes and resources remain internal; no generic draw RPC. |
| VER (15) | Isolated test runner, input frames, checkpoints, replay, screenshot comparison, structured trace and artifact retrieval | Reuse the precise state/event and visual oracles. Extend bounded job/report inspection and explicit mode label. |
| PHYS (6) | Normal gameplay/fixture results, selected queries/contacts and development diagnostics via typed service | Reuse capability, units/profile, handles, observation and transform tests. No solver-specific backend API unless declared extension. |
| EXPORT (6) | Validate and start a pinned build, inspect progress/results/freshness | Reuse published closure, stale/failed/cancelled and reproducibility cases. |
| QUAL (9) | Query target/profile eligibility, missing capability and diagnostic reasons | Reuse qualification matrix; unsupported required feature cannot appear as a successful job. No SDK provisioning by the interface contract. |
| PERF (6) | Structured report/trace references, metric availability, profile and baseline | Reuse preregistered performance reports and compatibility rules; UI/agent see same data. |
| SVC (9) | Input action, animation pose/events, audio summaries, replicated semantic state, UI tree/action and game extension metadata | Reuse dedicated service fixtures; expose approved operations and bounded summaries, not raw platform callbacks. |

**144 total.** Core domain checks live with their semantic owners; interface tests exercise the same fixture/oracle from an Agent CLI, GUI or Debug CLI, according to permission and build. One failure can be attributed to both transport/presentation and domain layers but is not counted twice as independent evidence.

At `42560b6` the 23 interface additions brought the baseline to 167
planned IDs. See the [matrix](../../../PROGRESS/matrix.md) for current owners.
