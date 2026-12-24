# Contract inventory and audit

**Historical inventory.** The audit expanded the 106 IDs at `f60c518`
to 144 with 38 additional checks. The tables preserve the original fixture
rationale. Use the [matrix](../../PROGRESS/matrix.md) for current owners,
the [implementation ledger](../../PROGRESS/implementation.md) for test
references and [local runs](../../PROGRESS/work.md) for results.

## How to qualify a test

One semantic owner defines each invariant. Other interfaces may have their own checks of that invariant (e.g. pause via JSON-RPC versus fixed-clock stepping), but reuse its fixture, expected state, event/error and comparison oracle. Do not independently choose conflicting expected behavior. The owner in the inventory is the design area, not an assigned engineer.

Before execution register the [fixture and evidence record](../../PROGRESS/evidence.md#evidence-record).
Pin initial and expected states, commands, ticks, events, errors and thresholds.
For a negative case check the prescribed refusal and unchanged state.
Use the [shared outcomes](../../PROGRESS/evidence.md#what-a-status-means)
for missing evidence, exclusions and failures. A supported claim requires
all applicable required fixtures to pass for that exact profile.

## Baseline coverage and falsifiability review

All ranges are inclusive and refer to IDs in the linked definition. “Keep” means an observable assertion or explicit rejection already exists, not actual execution. “Strengthen” indicates the audit found a gap addressed by the indicated design change or test prerequisite. Multiple IDs in a row share the reference fixture and canonical owner; each is still a distinct assertion.

| Baseline IDs (106 total) | Owner and fixture/runner | Audit disposition and oracle |
| --- | --- | --- |
| [ECS-WORLD-001, ECS-ID-001–004](runtime/ecs-design.md#testable-contracts) | ECS; nested scene, delete/recreate, content move; isolated world | Strengthen epoch/placement rules; compare identity mapping and rejection, not machine handle bits. ECS-ID-004 joins CONTENT-003/009's asset fixture. |
| [ECS-COMP-001–002, ECS-QUERY-001](runtime/ecs-design.md#testable-contracts) | ECS; component registration and structural barrier; serial and alternative storage if available | Keep schema/query comparison; strengthen read/write visibility and rejected operations. No requirement for two storage implementations until storage portability claimed. |
| [ECS-OWN-001, ECS-MUT-001–002](runtime/ecs-design.md#testable-contracts) | ECS + session; relationship graph and stale live-state transactions; shared safe point | Strengthen delete/cycle/cascade fixture and atomic rollback; session defines concurrency preconditions. |
| [ECS-SCHED-001, ECS-CHANGE-001, ECS-SNAP-001](runtime/ecs-design.md#testable-contracts) | ECS; serial/parallel scheduler and observation snapshots | EXE owns access and event ordering; compare semantic fields, not layout. Diagnostic snapshot is not a checkpoint. |
| [EXE-TIME-001–002, EXE-SCHED-001–003, EXE-BARRIER-001](runtime/execution-design.md#contract-index) | Execution; fixed/paused/overloaded clock, conflicting systems, mutation barrier | Strengthen explicit boundary, observed world version and guarded/opaque access. Session and verification call same fixture. |
| [EXE-CONCUR-001, EXE-DET-001](runtime/execution-design.md#contract-index) | Execution + replay; same pinned backend/build serial/parallel with completion perturbation | Compare declared state and semantic event domains; incidental ordering excluded. Unsupported comparison must not pass. |
| [EXE-PLUGIN-001–003](runtime/execution-design.md#contract-index) | Execution; missing dependency, failed registration/activation, quiescence | Strengthen host trust policy, cleanup and no residual registry/resources. QUAL-06 is the target qualification re-run. |
| [EXE-BACKEND-001–004, EXE-OBS-001](runtime/execution-design.md#contract-index) | Service owners; required/optional capabilities, typed extension, snapshots and headless introspection | Keep capability declarations, explicit fallback, typed errors; strengthen service-specific contracts; VER owns restore comparison and PHYS owns physics semantics. |
| [RENDER-SNAP-001–002, RENDER-GRAPH-001–002, RENDER-LIFETIME-001](presentation/rendering-design.md#testable-contracts) | Renderer; extract, mutate/reimport, invalid graph, device loss/offscreen | Strengthen generation lease, interpolation and fence/history ownership; compare pinned provenance; QUAL-05 exercises target recovery. |
| [RENDER-SHADER-001–002, RENDER-COORD-001](presentation/rendering-design.md#testable-contracts) | Renderer; shader variants, invalid bindings and coordinate/color fixture | Strengthen predeclared per-stage profile/tolerance; incomplete if variants/metrics unavailable. |
| [RENDER-AA-001–002, RENDER-CAPTURE-001, RENDER-HEADLESS-001](presentation/rendering-design.md#testable-contracts) | Renderer; history reset, fallback, visual sequence, mode matrix | Strengthen explicit modes and input metadata. VER-VIS uses same capture rather than defining a second renderer. |
| [SES-DISC-001, SES-TYPE-002, SES-READ-003, SES-EVENT-004](tooling/session-design.md#testable-contract-ids) | Session; two clients plus raw protocol, snapshot/change stream | Strengthen exact cursor/projection and snapshot/observation link; check malformed write leaves state unchanged. |
| [SES-CONFLICT-005, SES-RETRY-006, SES-RESUME-007, SES-SCOPE-008](tooling/session-design.md#testable-contract-ids) | Session; stale edit, lost reply/reconnect, restart, cross-target rejection | Strengthen world observation precondition, scoped durable/volatile retry policy, transaction commit edge and generation. |
| [SES-UNDO-009, SES-REDO-010, SES-DEBUG-011, SES-CONVERGE-012](tooling/session-design.md#testable-contract-ids) | Session; dependent identity, conflicting undo, release/debug request, redacted observer | Strengthen compensating edit preconditions and authorized projection; VER-REPLAY-003 tests trace of accepted actions. |
| [SES-CATALOG-013, SES-CHECKPOINT-014, SES-DEBUG-015, SES-VERIFY-016](tooling/session-design.md#testable-contract-ids) | Session; typed operations and compatibility | Keep drift test but code generation conditional on Blood. VER owns checkpoint compatibility; EXE-TIME owns exact tick/pause; catalog maps to these operations, not duplicated semantics. |
| [CONTENT-001–005](delivery/content-design.md#agent-test-ids) | Content; small dependency graph and identity | Keep import record/hash, dependency invalidation, rename/duplicate and missing reference fail-with-last-good; ECS-ID-004 is shared. |
| [CONTENT-006–008](delivery/content-design.md#agent-test-ids) | Content; clean-process build/import, cold package, key change | Strengthen dependency closure and implementation digest; QUAL-08 owns normalized final package comparison, content owns products. |
| [CONTENT-009–011](delivery/content-design.md#agent-test-ids) | Content; generation adoption, instance policies and migration | Strengthen publication atomicity and schema/cooked policy; fixture specifies the exact reload policy, not a generic “any succeeds.” |
| [CONTENT-012–014](delivery/content-design.md#agent-test-ids) | Content; reference graph, path profile, lost file event | Keep forward/cyclic remap and duplicate reject, case/Unicode collision policy and rescan convergence. |
| [CONTENT-015–018](delivery/content-design.md#agent-test-ids) | Content; missing migration, failed importer, queued asset command, old handle | Keep explicit failures; strengthen lease/eviction and frozen generations; integration checks verify old publication unchanged. |
| [VER-RUN-001–003, VER-REPLAY-001–005](tooling/verification-design.md#testable-contract-ids) | Verification; isolated replay corpus with mismatch and checkpoint | Strengthen phase, input assignment, dynamic RNG, exact retained content, external inputs and semantic events. EXE/TIME and service capability tests are reused. |
| [VER-OBS-001–002, VER-VIS-001–003, VER-ART-001–002](tooling/verification-design.md#testable-contract-ids) | Verification; observation cursor, capture sequence, unavailable input | Strengthen canonical observations / temporal provenance; artifact retrieval, not hashes alone. Compare against predeclared oracle; missing baseline incomplete. |
| [QUAL-01–04](delivery/qualification-design.md#future-contract-tests) | Qualification; target/device/profile and adapter fixture | Distinguish target eligibility and portability coverage. Reuse EXE-BACKEND and VER-RUN criteria. |
| [QUAL-05–09](delivery/qualification-design.md#future-contract-tests) | Qualification; device/lifecycle and release package matrix | Strengthen reproducible normalized payload and missing matrix criteria; reuse render lifetime and plugin cleanup. |
| [PERF-01–06](performance-design.md#future-contract-tests) | Performance; fixture manifest, 2D/3D/load/latency lanes | Strengthen predeclared numerical/statistical thresholds, required availability, same-quality comparison; no target budgets approved. |

## New scope and fixture routing

| Family | Semantic owner / runner / artifact |
| --- | --- |
| [ECS-EVENT-001, ECS-OBS-001, ECS-REL-001, ECS-SCHED-002](runtime/ecs-design.md#testable-contracts) | ECS; semantic event domains, stale observation, reference graph and access enforcement; same ECS/EXE fixtures. |
| [EXE-PLUGIN-004, EXE-SCHED-004](runtime/execution-design.md#contract-index) | Execution; host trust and global opaque exclusion fixture. |
| [SES-OBS-017, SES-UNDO-REF-018, SES-ATOMIC-019, SES-PREVIEW-020, SES-CURSOR-021, SES-REDACT-022](tooling/session-design.md#testable-contract-ids) | Session; observation, undo reference graph, crash/rollback, stale artifact, cursor and authorized projection. |
| [PHYS-CAP-001, PHYS-OBS-001, PHYS-HANDLE-001, PHYS-EVENT-001, PHYS-TRANSFORM-001, PHYS-SNAPSHOT-001](simulation/physics.md#fixture-profile-contracts) | Physics; same profile fixture per adapter, no render requirement; semantic queries, events, snapshots and tolerances. The approved physics decision remains unchanged. |
| [EXPORT-001–006](delivery/distribution.md#export-contracts) | Delivery; pinned export job and concurrent edit/reimport/failure fixture; manifest, artifact hashes, status and explicit stale marker. |
| [CONTENT-019–023](delivery/content-design.md#agent-test-ids) | Content; dependency scan/implementation digest, last-good product, migration and package closure; reuse EXPORT/QUAL fixtures. |
| [SVC-INPUT-001, SVC-ANIM-001–002, SVC-AUDIO-001–002, SVC-NET-001–002, SVC-UI-001, SVC-SCRIPT-001](service-contracts.md) | Input, animation, audio, networking, UI, script owners; bounded headless/offscreen/device-specific tests and typed observations. |
| [Blood B-01–08](../research/blood.md#proposed-qualification-probes) | Integration lane; actual toolchain experiments and evidence artifact, not synthetic simulation of an unknown language. |

The subsequent [agent interface contract map](tooling/agent-contract-map.md#historical-baseline) routes these 144 audited IDs and adds interface-specific checks; the historical baseline count here is unchanged.

For added IDs inside existing families, use their linked source-table definition and the same owner/runner and fixture protocol. The [decision queue](decision-queue.md) is the approval order, not a CI schedule. The source tables remain the canonical ID inventory and avoid a second independently maintained exhaustive list.
