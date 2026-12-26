# Implementation milestone dependency graph

**Proposed sequence for the full engine.** [Product decisions](decisions.md#approved-decisions)
define the direction. [Architecture owners](../docs/architecture/README.md)
define proposed checks, mapped by the [registry](capabilities.json).
Milestones stage evidence without cutting scope. None has passed.

For the beta, use the [implementation ledger](implementation.md) to
select unfinished features across stages. Keep qualification results
separate. Run [focused regressions](../AGENTS.md#model-based-testing)
and periodic end-to-end checks. Track device QA and performance qualification
without delaying development on other paths.

## Dependency DAG

The [gate registry](gates.json) is the authored graph; the table summarizes the profile-dependent sequence. Entry means preparation/implementation work may proceed subject to relevant decisions and available mechanisms. For M0, exit means approval of the first design manifest. For execution gates, require current passing evidence for the named, preregistered fixtures. Unregistered required fixtures are incomplete. A primary milestone in the registry identifies where a capability is integrated/assessed, **not** a requirement to finish every family member before later stages can start. Work and independent probes can overlap; do not make an implementation feature depend on later evidence of that same feature.

| ID | Gate / first scope | Prerequisites | Exit evidence (required for this milestone's declared profile) |
| --- | --- | --- | --- |
| M0 | Conceptual architecture and evidence plan | — | Approve scope, identity/execution/source/content/session contracts needed for the first slice; register an intended target/device and initial profile, fixture oracles and result rules. Documentation review only; no SDK or toolchain availability, Q0 qualification, or engine pass required. |
| M1 | Blood and first boot | M0 + accessible Blood toolchain | Establish [Q0 and Q1](../docs/architecture/delivery/qualification-design.md#qualification-ladder). Retain the [B-01](../docs/research/blood-experiment-plan.md) clean build and launch, source diagnostics, normalized package manifest comparison and CI-like repeat. Early B-02/B-05 results are separate. No engine portability claim. |
| M2 | Headless core | M1 and B-02/B-04/B-05/B-06 for the declared profile. B-03 for FFI and B-08 for numeric or determinism claims. | Test scoped handles, types, ticks, safe-point mutation, scheduling and failed cleanup in the serial headless core. Exercise [ECS-MUT-002 and ECS-OBS-001](../docs/architecture/runtime/ecs-design.md#testable-contracts) internally. M3 exercises the same rejection rules through CLI/RPC. A serial B-04 result leaves parallel execution unqualified. |
| M3 | Shared authoring and headless control | M2; B-05 and required local transport path from B-07 | Regular CLI and separate development-only Debug CLI on the Blood backend, without a GUI. Test JSON-RPC discovery, project/world isolation, atomic edits, conflict, retry, reconnect, [inspect, undo and redo](../docs/architecture/tooling/agent-discovery.md#scoped-history-fixture), job identity and authorized artifacts. Run the [scene-edit pilot](../docs/architecture/tooling/scene-edit-verification.md) on the real control path. Require [Debug rejection and report checks](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile). CAP-SESSION/AGENT-DISC/AGENT-EDIT/DEBUG/JOBS/SUPPORT. |
| M4 | Source, content and package pipeline | M3 and B-01/B-05/B-06. B-02/B-03/B-04/B-07/B-08 as applicable. | Code/source snapshot, candidate build/catalog activation or explicit restart, asset import/typed product/generation and cold package load without source. CAP-CODE-FLOW/CONTENT/ASSET-FLOW and early EXPORT fixtures shared with M7. Optional hot reload and source-level debugging require their own profile evidence. |
| M5 | Integrated gameplay and simulation verification | M4; B-04; B-03/B-07/B-08 for applicable mechanisms and deterministic claims | Representative 2D and 3D headless simulation fixtures; input/animation/physics authority and semantic event/replay/save oracles for required services. CAP-PHYS/INPUT/ANIM/AUDIO/NET/UI/SCRIPT/VERIFY/RUN-FLOW. Separate [player controls, captures and live device evidence](../docs/architecture/presentation/ui.md#evidence-by-profile). Register separate optional network rollback, device audio or other lanes. P1.2a is the headless verification decision; P1.2b visual capture and GUI client-parity fixtures wait for M6; network-disabled profiles cannot claim multiplayer. |
| M6 | Presentation and reactive GUI | M4, M5 and [profile-specific Blood evidence](../docs/architecture/tooling/frontend-integration.md#blood-dependent-qualification) | P1.2b visual verification uses P1.2a headless replay. Check 2D/3D rendering, resource lifetimes, history, fences and the selected viewport or capture path. A real editor adds [workspace and window checks](../docs/architecture/tooling/workspace-witnesses.md), [GUI/CLI convergence and job parity](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile), [personal layout, command search, Activity and Follow](../docs/architecture/tooling/canvas-contract-map.md#character-comparison-fixture). CAP-RENDER/FRONTEND/GUI-CMD/GUI-UX/GUI-LAYOUT/GUI-EVENT. Qualify remote and local profiles separately. |
| M7 | Target and release-candidate qualification | M4, M5; M6 only for presentation profiles; profile-required B-01–08; P1.4a approved pinned profile, workloads and thresholds before runs | CAP-QUAL/PERF/EXPORT/AGENT-UX: Q1–Q4 scope, preregistered performance and UX budgets, exact package closure, reproducible build, install/update/uninstall/lifecycle and [release exclusions](../docs/architecture/delivery/distribution.md#release-closure). Repeat [app and backend checks](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile) where applicable. Consume M4 export owner fixtures when compatible; rerun against the release tuple if stale or profile differs. |
| M8 | Product release decision | M7; P1.4b qualification signoff on M7 evidence | CAP-PRODUCT save migration/update recovery, 2D and 3D representative source-to-update workflows, all applicable required owner checks for the approved release profile. Explicit human release approval; no required fail/incomplete/skipped/stale/unsupported result. |

Dependency edges are specified in gates.json (probe and approval gates are external prerequisites). M0 to M8 is acyclic; M6's dependency on M5 is **simulation-only evidence**, so visual verification cannot form a cycle. M7 consumes prior package/contract results or reruns them with the same owner/oracle, not a second independent test family.

## Cross-stage checks

- **Verification tools.** At M1 verify test discovery, failure, reduction
  and replay with the pinned compiler. At M2 exercise core transitions,
  conformance and schedule models alongside real execution. At M3 qualify
  fresh reset, observations, shrinking and clean replay on the real
  two-client fixture, including the separate witnessed rollback case.
  For later covered changes rerun the relevant [model and integration
  tests](../AGENTS.md#model-based-testing). Preserve M5 engine replay,
  M6 visual and client checks and M7 package exclusions. Carry missing
  witnesses forward as gaps at M8. Use the [same evidence rules](evidence.md#evidence-record)
  throughout.

- **Approved creator workflows.** Use the [acceptance checklist](creator-workflows.md)
  for [Point & Tell](creator-workflows.md#point--tell) from M3 reference checks
  to M6 interaction, [playable previews](creator-workflows.md#playable-previews)
  from M5 isolated play to M6 user control, and [music composition](creator-workflows.md#music-authoring)
  from M4 source edits to M5 playback, M6 listening and M7 package closure.
  [M7 authoring targets](creator-workflows.md#evidence-gates) need their own
  interruption and recovery checks. Keep exclusions visible at M8.
- **Editable sources.** Follow the [room and landing journeys](../docs/architecture/game-development-workflows.md#authoring-journeys).
  Test M3 concurrent edits and M4 recovery under [AUTHOR-001 and AUTHOR-002](../docs/architecture/tooling/authoring/README.md#two-writers-and-a-restart).
  For each approved tool check M4 CLI and service edits, M5 play and M6
  [editor interaction](evidence.md#ui-acceptance) including [unfinished work](../docs/architecture/tooling/authoring/README.md#keep-unfinished-work-in-rune). Require the [UI foundation](matrix.md#gui-found-001)
  and [S05 suspension and resume](matrix.md#mesh-workspace-001) before
  [MESH-003](matrix.md#mesh-003). Repeat gameplay in a cold M7 installation.
- **Source and simulation.** [E2E-CODE-001/002](../docs/architecture/runtime/code-workflow.md#residual-end-to-end-contracts)
  start headlessly at M4. Check the [code and content pair](../docs/architecture/delivery/release-trace.md#m4--build-together).
  Check game code invocation at M5 and repeat
  source and catalog checks in the editor at M6. [E2E-RUN-002/004](../docs/architecture/simulation/integration-workflow.md#missing-end-to-end-checks)
  separate pose and event evidence from rendered frames and device audio.
- **Shared control.** Trace the [first headless edit](../docs/architecture/tooling/agent-contract-map.md#first-headless-edit)
  from discovery to an observed commit and a stale refusal.
  M3 requires [B-07](../docs/research/blood-experiment-plan.md)
  for the local command path and files used by that profile. Test it
  without a display or audio device. Remote access, native windows and
  the full Q2 service set need separate evidence. Check ordered edits with
  two headless clients (`SES-CURSOR-021`, `SES-UNDO-009`, `SES-REDO-010`). M6 adds
  [live editor recovery](../docs/architecture/tooling/canvas-contract-map.md#character-comparison-fixture)
  without disturbing layout, drafts, focus, selection or camera.
- **Local storage and editor.** Follow the [native decision](../docs/decisions-made/native-storage-and-ui.md)
  through M3 [service recovery](../docs/architecture/tooling/session-design.md#project-storage),
  M6 [typed paths and native checks](../docs/architecture/tooling/frontend-integration.md#contract-routing-and-end-to-end-ui-checks)
  and M7 [package inspection](../docs/architecture/delivery/distribution.md#release-closure).
  Check editor behavior and [visual evidence](evidence.md) separately.
- **Live control.** Run [pause, queue and Step](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile)
  at M3, [failed ticks](../docs/architecture/runtime/step-recovery.md) with
  native simulation at M5 and the visible paused door at M6. Include
  recovery costs for each claimed adapter in the M7 performance report.
- **Dense previews.**
  `GAP-SESSION-PREVIEW` is an uncontracted research candidate.
  Use M3 CLI, M5 simulation and M6 editor traces to [look for a limit](../docs/research/engine-protocol/transforms/retest.md).
  If tuned JSON still limits a required dense transform preview, register
  a matched typed CBOR trial at M6 and measure target cost at M7.
  Keep [commands on JSON-RPC](../docs/architecture/tooling/session-design.md#control-and-preview-data)
  regardless of the result.
- **Presentation.** At M6 check [pass replacement](../docs/architecture/presentation/rendering-design.md#replacing-one-pass)
  under `RENDER-GRAPH-001`. Reuse earlier Blood results only for matching
  mechanisms and profiles. A serial headless run cannot qualify GUI
  synchronization, native handle ownership or panel unload. Check the
  [frontend probes](../docs/architecture/tooling/frontend-integration.md#blood-dependent-qualification)
  for each claimed path. An offscreen capture alone leaves editor
  interaction unverified.
- **Character Control.** `GAP-PHYS-LOCOMOTION` proposes [four matched arms](../docs/research/physics/locomotion/checks.md).
  Compare per-character choice, fallback and replay at M5, visible motion
  and editor parity at M6, CPU cost and package closure at M7. Both
  learned arms remain optional research.

The [destruction sequence](destruction.md) proposes M5 headless checks for
a wall, a loaded structure and persistent rubble. Presentation, target cost
and update recovery use the corresponding M6–M8 evidence.

**M6 personal workspaces.** Keep the [accepted model](../docs/decisions-made/editor-workspaces.md).
The [existing runs](work.md#sea-glass-reconciliation) leave the
[expanded checks](../docs/architecture/tooling/workspace-witnesses.md#ledger-checks) open.

1. Reuse M3 permission, receipt and job checks. Qualify the
   [tree and legacy profiles](../docs/architecture/tooling/workspace-witnesses.md#restore-a-profile)
   before [named recall and sharing](../docs/architecture/tooling/personal-layouts.md).
2. Test [integrated tabs, remapping, toolbar and focus](../docs/architecture/tooling/workspace-witnesses.md#route-one-command)
   and the shared foundation. Exercise [Maximize](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip)
   and [native return](matrix.md#e2e-ui-004) on each claimed host.
3. Race [Inspector edits](../docs/architecture/tooling/workspace-witnesses.md#select-pin-and-resolve)
   and [job results](../docs/architecture/tooling/canvas-contract-map.md#job-results-without-interruption)
   with Follow off first. Check [process loss](../docs/architecture/tooling/draft-recovery.md#kill-and-reopen)
   separately from suspension in every authoring workflow. M7 repeats
   host and privacy checks on the candidate. Keep [unapproved options](../docs/architecture/decision-queue.md)
   outside these claims.

The proposed [3D hair motion sequence](hair-motion.md) connects M5 guide
physics with M6 follower and crowd checks, M7 device costs and M8 restore.
The [character shading checklist](character-shading.md) reuses those poses
for M6 hair and skin comparisons and M7 device trials.

The [atmosphere checklist](atmosphere.md) separates M5 observer rules from
M6 sky, fog and cloud comparisons and M7 whole-frame measurements.

The [visibility and geometry checklist](geometry.md) links M4 fallback
assets to M6 per-view comparisons, M7 stalls and M8 region handoff.

The [world streaming checklist](streaming.md) carries the region handoff
through M5 admission and save checks, M6 view readiness, M7 pressure
and M8 recovery in a packaged world.

The [water and decals checklist](surfaces.md) links M5 gameplay and
saved marks with M6 surface comparisons, M7 pressure and M8 recovery.
The [checks before presets](surfaces.md#checks-before-presets) use the
same sequence for warnings, route visibility and lighting, then measure
combined cost under the pinned target profile.

The [particle proposal](../docs/research/rendering-simulation/particles.md#proposed-checks)
connects M3–M4 emitter edits and publication to M5 gameplay replay, M6
CPU/GPU execution and collision comparisons, and M7 overdraw costs.

The [preview checklist](presets.md) starts `SES-PREVIEW-023` at M3 with
saved preferences. M4 adds product variants and stale export rejection
(`SES-PREVIEW-020`). M5 supplies the gameplay replay. M6 repeats the
preference case with the editor and checks live switches. Compare Final
with the target package at M7 and repeat recovery at M8.

The [player inventory](../docs/architecture/presentation/ui.md#evidence-by-profile)
has a proposed M5 semantic check. Its rendered and live device cases are
proposed follow-ups for M6 and M7. Broader text and device coverage remains
uncontracted. No fixture is registered. Editor convergence has its own owners.

Review [save and update policy](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces)
at M4. Record its disposition before M7 runs. Repeat [release closure](../docs/architecture/delivery/distribution.md#release-closure)
on the exact M7 candidate. Register `E2E-CODE-005` and, for packaged
backends, `AG-DEBUG-001` and `SES-DEBUG-011` as reused checks under
`QUAL-09`. Keep their original primary milestones. At M8 compare
[recovered progress](../docs/architecture/delivery/release-trace.md#m7-and-m8--update-without-losing-progress)
under that policy. Installation alone cannot qualify save compatibility.

Use the [control fixtures by profile](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile)
for M3 headless work including [local diagnostics](matrix.md#cap-support--local-app-diagnostics-and-support-reports),
M4 publication, M6 GUI convergence and M7 release rejection.

The [sound design plan](sound-design.md) routes six checks across M4–M7.
Resolve `D-SOUND-DESIGN` only for included sound workflows. A device-free
run cannot qualify listening.

## Gate manifests and automation

The graph's `decision_refs` point to accepted constraints and open questions for each review.
Record the disposition for the selected scope. A reference alone grants no
approval and does not require features outside that profile. At M0, record the first scenario, intended target, applicable P0 decisions,
fixture oracles and result rules. Bind reviewer approval to the exact
manifest digest. M1 reviews the toolchain and qualification artifacts.
Neither has engine contract candidates to count as passing. Missing
approval or probe evidence still blocks the corresponding exit.

Before any milestone is claimed ready/complete, approve a versioned milestone gate manifest naming the exact applicable capability/contract and fixture IDs (including representative [game fixtures](../docs/architecture/game-development-workflows.md#representative-profile-fixtures-proposed-registrations)), profile, required/optional/excluded lanes, decision refs, B/Q prerequisites and required artifacts. The manifest resolves the registry explicit IDs to fixture registrations and records the source revision. The M0 plan can name intended fixtures before Blood is available. Execution results and measured thresholds belong to later reviews. A missing manifest leaves the gate incomplete.

A negative fixture passes only when the prescribed rejection and unchanged-state/error oracle pass. A required unsupported capability blocks the gate. An excluded or optional unsupported lane is reported independently and cannot qualify that capability. A narrower gate can pass without claiming general support. See [evidence](evidence.md) for sample result schema, freshness and aggregation rules.

## Blood and release gates

Prepare any probe's design now; dependent experiments require a real compiler/runtime and their stated mechanism prerequisites. First establish B-01 on the candidate target, then independent B-02–06 where applicable, B-07 services and B-08 numeric/timing, as specified in the [Blood experiment plan](../docs/research/blood-experiment-plan.md). The M-row states consuming gates for particular claims; unsupported mechanisms require a declared, separately verified fallback. No blanket assumption that a probe passed for another target or build.

M8 is a decision, not automatic publication. Q1–Q4 evidence applies to the selected target/profile, not the entire future engine scope. Register supported release/upgrade and save compatibility policy, exact build/content closure, licenses/signing, release fixture manifests and retained artifacts. If a release intentionally excludes a capability, state the exclusion and keep the broader capability planned; do not call that capability verified or erase its contract IDs.

## Machine-readable proposed gates

[gates.json](gates.json) enumerates the exact candidate contract sets by primary
checkpoint, the 13 queue decisions and open question records, all eight Blood
probes, all five qualification levels, and subsystem contract consumption
relations. These relations are integration interfaces, not hard scheduling
edges. Only milestone `requires` and applicable `conditional_requires` are
milestone prerequisites. M5 simulation evidence for M6 is scoped to the
viewport's required simulation contracts, not every optional service. M7 may
qualify a headless profile without M6. The M0 target-selection decision does not establish SDK or toolchain availability; Q0 and Q1 are M1 qualifications.

Decision references route [open questions](../docs/open-questions/README.md)
to the reviews that need them. Resolve the applicable scope at each gate.
For example, review save compatibility when defining the content schema,
then check the release and migration policy against the selected product.
A reference alone does not record approval.

Candidate contract sets are not registered required fixtures; each manifest
must resolve every candidate to required, optional, or explicitly excluded,
with rationale. Missing manifests cannot pass. Each required contract/fixture
pair must have a current compatible pass record and required artifacts; approval
records identify reviewer, timestamp, decision and exact manifest/profile
digest. B-07 applies to the selected service/transport, B-03 to FFI/native
claims, B-08 to deterministic/numeric/performance claims. Q3/Q4 use only the
mechanisms claimed in the selected profile; unsupported required mechanisms
block rather than silently narrow the profile. No gates are approved or passed.
