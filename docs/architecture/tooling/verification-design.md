# Headless simulation and visual verification

**Status: proposed architecture, not an implementation or a determinism guarantee.** This page defines the contract that should let a person or agent run a game without a GUI, replay a run, inspect a divergence, and compare visual output. It complements the [tooling architecture](README.md), [scheduler direction](../runtime/scheduling.md), and [physics backend boundary](../../decisions-made/physics-backends.md).

## Boundary and goals

The engine service remains authoritative. A headless runner is a client of the same typed operations used by the GUI and normal CLI; it is not a second simulation implementation. The runner must be able to:

- create or load an isolated session and select a fixed, controllable clock;
- inject timestamped action frames and approved external results at a simulation boundary;
- advance one tick or a bounded batch of ticks, query selected state, and collect ordered events;
- save and restore an engine-owned snapshot, then continue from the same tick;
- capture null-render, offscreen-render, and (where supported) audio summaries without requiring a window;
- emit machine-readable results, artifacts, and first-divergence diagnostics.

Headless runs need no GUI. Declare a [presentation mode](../presentation/rendering.md#presentation-modes).
Simulation can run with no renderer or with graph validation alone.
Visual regression needs a qualified rendering path. The runtime runs
drawing, mixing and physics locally. Tools request bounded captures and
diagnostics.

The approved physics boundary is unchanged: Ichor owns world/body handles, units, command timing, query results, errors, capability negotiation, and event semantics; a backend owns hot simulation data and solving. Contact order, resting poses, and tuning may vary within the declared contract. Exact replay requires pinning the backend and version unless a stronger guarantee has been measured.

## Run model

Every run has a manifest with a schema version, pinned project/content generations (not only mutable content hashes), engine and backend revisions, build flags, target/hardware identity, capability set, initial snapshot hash, fixed-step policy, seed and RNG stream/state policy, and declared clock/input/external-event streams. The run is isolated from interactive editor state unless the caller explicitly supplies a portable project snapshot. A replay must fail closed when a pinned generation, backend, capability, schema, or required external-result payload is unavailable or incompatible; it must not silently substitute current content.

The minimum state machine is:

1. **Prepare:** resolve the project, capabilities, backend, and initial snapshot; fail before tick 0 on unmet required capability.
2. **Drive.** Apply commands only at cataloged safe points. Inject the frame for tick *n*. Publish the tick and its events only on [successful completion](../runtime/step-recovery.md). Record the attempt, target revision, tick, phase and safe point under the versioned [replay rules](#replay-and-determinism-contract).
3. **Observe:** canonicalize selected state and ordered events, optionally render/capture, and append hashes and metrics.
4. **Checkpoint:** at requested ticks, persist an engine-owned snapshot plus manifest/content references; backend-native snapshots are separately typed and are not presumed portable.
5. **Finish:** emit summary, raw per-tick records, replay inputs, captures, errors, and first-divergence details.

Use the [paused input rules](../simulation/input.md#paused-input) for
single-step tests. Wall time and editor frames cannot drive the test
clock. The ordinary runner controls only its isolated fixture. A live
session requires [development controls](session-design.md#pause-and-step).
Retrying pause, queue or Step with the same scoped key returns the original
outcome within the retry window. Record the resulting observation.

Any Debug override is named, capability-gated, validated and traced with
target revision, tick, phase, reason and trace ID. Trace Undo and Redo as
compensating commands without decrementing a revision or rewriting history.

## Recommendations

- Define the headless/replay operation and artifact contracts before selecting a transport, renderer, or physics dependency.
- Make the fixed clock, input boundary, snapshot format, canonicalization policy, and comparison thresholds explicit in manifests; do not infer them from backend defaults.
- Keep state/event verification, visual verification, and performance measurement separate, then correlate them through shared tick IDs and hashes.
- Start with a small, versioned corpus and require first-divergence artifacts in CI before expanding to cross-platform or multiplayer claims.
- Treat diagnostic traces as opt-in evidence with a recorded perturbation mode; preserve raw artifacts so later analysis does not depend on a summary score.

## Replay and determinism contract

Replay records the ordered input/action frames, simulation tick numbers, target revisions and phases, clock advances, every declared RNG stream's exact initial state at tick 0 (or a reproducible derivation plus algorithm/version), external-result payloads, approved tool/undo/redo commands, and pinned content/build generations. It does not record arbitrary memory or assume raw ECS layout is durable. Stable IDs are sorted with an explicit canonicalization policy; event membership is canonicalized separately from event order, because order can be semantically observable. Missing, malformed, or mismatched replay inputs are failures, not opportunities to continue with a default RNG, live clock, or current external result.

The recorded per-tick action frames are authoritative for replay; source device
timestamps are retained for audit and validation only. Their assignment follows
the proposed policy in [Input](../simulation/input.md), including its policy
version, sequence numbers, and late-input errors. Replay must not reassign
events using wall time, accumulator state, or current device input.

Event order is split into two classes. Semantic events carry an explicit ordering domain (target and safe point) and stable local sequence; compare each domain’s semantic order and cross-domain membership separately unless a declared causal order connects domains. Never require a total merge order for independent domains. Incidental worker completion order is diagnostic
only, is not part of the replay oracle, and must not affect authoritative state.
If a backend exposes completion order as gameplay-visible, it must first publish
a deterministic semantic order or the run is classified unsupported.

RNG streams form a manifest registry keyed by stable stream ID. Each stream
declares owner, algorithm/version, seed derivation or exact initial state, and
whether dynamic creation is allowed. Dynamic streams must be created through a
recorded registry operation before consumption; undeclared creation, algorithm
mismatch, missing state, or consumption outside the declared owner is a replay
failure. Checkpoints include every live stream state, registry cursor, and
creation history needed to continue without reseeding.

Content pinning is exact: a replay records the immutable `ContentGeneration`
(catalog revision plus manifest identity) and, for every resolved product, its
asset ID, product/derived hash, product revision, importer/schema/toolchain
identity, and target profile. A generation is not interchangeable with a
mutable catalog revision or an individual product revision. Replay fails if
the generation or any required product is unavailable or differs; it may not
substitute a newer generation. Existing handles may remain pinned to an older
product, but a replay must name that product explicitly.

Replay phases use the runtime's named handoff contexts; the following labels are illustrative for the proposed versioned safe-point catalog. Pin the catalog ID/version and reject incompatible IDs before applying commands. `before_input` maps to
the input-ingest safe point before fixed ticks; `after_simulation` maps to the
fixed-tick publication safe point; `after_presentation` maps to immutable
extraction/capture completion. Maintenance/tooling operations use an explicit
`maintenance` phase and never inherit `after_presentation`. Every record also
has a scheduler safe-point ID, simulation tick (or tick range), observation
sequence when applicable, target revision, and phase. A command cannot be
replayed by matching a tick alone.

External results are either recorded with consumed tick, phase, schema/version,
payload hash, and payload, or declared `unsupported` in the manifest. A replay
requiring an unavailable, malformed, mismatched, or unsupported result fails
closed before consuming the dependent tick; it never falls back to live
clock/device/network state. “Unsupported” is a distinct result class, not a
passing replay.

Report three claims separately:

| Claim | Required comparison | Permitted wording before evidence |
| --- | --- | --- |
| Same-process stepping | repeat the same session and command stream | “repeatable under this run” |
| Same-build fresh-process | replay in isolated processes on one target | “same-build deterministic” only if hashes and ordered events pass the declared test |
| Cross-target/build | replay across architecture, compiler, backend, or platform | “tolerance-compatible for this corpus”; never call it bitwise deterministic without evidence |

For every replay, record canonical state hash per tick, the first divergent tick, state diff, event diff, and whether divergence is input, RNG stream, external result, capability, schedule, backend, content generation, or presentation. Divergence, missing inputs, and incompatible checkpoints fail the replay result with a stable error and preserve the first-failure artifact; a report must not be marked passing merely because later ticks reconverge. Compare raw-bit hashes only where the manifest promises identical representation; use declared numeric tolerances otherwise. A visual match is not simulation correctness, and a state hash match is not proof that pixels match.

Snapshot/restore tests must cover tick 0 and representative early, mid, and late ticks (the physics benchmark proposes 0, 60, 300, and 600). Continue from each snapshot and compare state and ordered events with an uninterrupted run. Classify checkpoints as **portable engine** (schema/migrations and backend-independent state), **pinned runtime** (engine/build/backend/content generation required), or **backend-native** (only the exact backend/runtime may restore it). A restore from an incompatible class or missing generation must fail before advancing. A snapshot format is portable only when its schema, migrations, references, RNG streams, external-input cursor, and backend assumptions are explicitly documented.

Portable checkpoints include semantic world state, schema/migrations, persistent
references, exact content-generation/product references (or embedded products
under an explicitly documented retention policy), RNG registry/state,
assigned-input cursor, external-result cursor, and backend-independent
assumptions. If any referenced generation/product has been evicted, restore
fails before advancing unless the checkpoint embeds the exact product, or an explicitly requested migration produces a new checkpoint/claim (not exact replay). Publishing
a newer generation does not silently rewrite a checkpoint.

The [transaction stream cursor](session-design.md#session-lifecycle-and-state-reads)
resumes committed changes. It is distinct from the target revision and
the observation cursor. Replay requires exact ordered observations.
[Transient preview summaries](session-design.md#control-and-preview-data)
cannot replace replay evidence. Checkpoint restore creates a new world/observation lineage; for continuation comparison, map persistent identities and checkpoint-relative operation/observation order to the reference run. Do not compare live handle bits, absolute transport sequences or target revisions across independent lineages. Validate monotonicity and command-to-phase correspondence within each lineage. A checkpoint may preserve both watermarks as provenance, not as resumable cursors after restore; a resnapshot reports active watermarks, and a client must not use a target revision as a substitute for an observation tick/sequence.

## Visual verification

Visual verification is a second, named oracle. Each capture manifest fixes the camera/view, viewport, render scale, color space, output format, asset/shader/content generations, platform/backend, frame and simulation tick, capture timing, and temporal-history policy (motion vectors, accumulation, temporal AA, exposure, and prior-frame dependencies). Prefer deterministic offscreen capture with a fixed camera and no UI/editor chrome. A temporal effect must either replay the required history from the beginning/checkpoint or be disabled and declared; comparing an isolated frame without its history is invalid. If a platform cannot promise identical pixels, compare a declared perceptual or geometric metric and retain the image diff; do not hide a platform-specific mismatch behind a single score.

Use layered checks:

- **Exact image:** byte/hash equality for a pinned renderer, build, device, and capture format.
- **Pixel tolerance:** per-channel absolute/relative threshold plus allowed changed-pixel count, with alpha/color-space rules explicit.
- **Region/semantic checks:** masks for intentional variability and assertions for bounds, labels, object IDs, or depth/normal regions where image comparison is too brittle.
- **Sequence checks:** compare frame/tick alignment and report the first differing frame, not only an aggregate animation score.

Baseline updates require a reason, manifest change, and reviewable diff. Captures must include the baseline hash and comparison configuration. Keep golden images and structured simulation artifacts together so an image-only failure can be correlated with state, event, asset, or shader changes. Audio verification follows the same separation: compare command/event traces first, and compare offline-rendered samples only under a declared device/format policy.

## Testable contract IDs

These IDs are intended to become discoverable operations and conformance tests. Schemas, revisions, and error codes should be generated from one typed definition when Blood metadata/code generation permits it.

| ID | Contract and minimum assertion |
| --- | --- |
| `VER-RUN-001` | A headless run with a declared project, seed, clock, and capability set returns structured results and never requires a GUI/window. |
| `VER-RUN-002` | In an isolated paused run without Debug, [queue one input and retry](agent-debug.md#paused-door-check). Require one append and no change to clock, tick or consumption cursor. On success step exactly one fixed tick, consume the due frame once at its assigned boundary and remain paused. Retrying Step cannot advance or consume again. [Fail before publication](../runtime/step-recovery.md#fail-after-work-starts), recover or stop safely and compare deliveries with a control. Each observation identifies target revision, tick and phase. |
| `VER-RUN-003` | Missing required capability fails before simulation start with a typed diagnostic naming the requirement and backend. |
| `VER-RUN-004` | Run the [doorway trial](playable-previews.md#admission-and-isolation) with matched inputs. Check admission, denied access and delayed callbacks. The base blocks passage and only the candidate reaches the pickup. Force save and external effect attempts. During play and after discard, failure or restart, compare the live game to an unperturbed control at matched ticks. Require no escaped input, event, save, outbound write, product publication, project change or shared history entry. |
| `VER-REPLAY-001` | Recording then replaying the same-build corpus produces per-tick hashes/events or fails at the first divergence with a state/event diff and stable failure classification. |
| `VER-REPLAY-002` | Replaying from a portable, pinned-runtime, or backend-native checkpoint succeeds only under that class’s compatibility rules; incompatible/missing checkpoints fail before advancing. Compare [inputs across restore](agent-debug.md#paused-door-check) before and after a successful Step. |
| `VER-REPLAY-003` | An approved debug override, undo, or redo is present in the trace with revision/tick/phase; a successful `debug.step` advances one fixed tick and a failed attempt delivers no committed input; the same raw debug request is rejected in a release build. |
| `VER-REPLAY-004` | Cross-platform results are classified as bitwise, tolerance-compatible, or unsupported; no stronger claim is inferred from fixed timestep alone. |
| `VER-REPLAY-005` | A replay pins content generations and all RNG/external-input streams; missing or mismatched inputs fail rather than falling back to live state. |
| `VER-OBS-001` | Canonical state uses stable object keys and an explicit numeric policy; event membership and event order are both preserved. |
| `VER-OBS-002` | A lost/expired observation cursor (separate from the transaction cursor) has an explicit resnapshot path and cannot silently produce stale state. |
| `VER-VIS-001` | A capture records tick/frame, camera, viewport, color space, asset/shader generations, temporal-history policy and comparison policy. For [preset trials](../presentation/presets/inspection.md) bind requested and effective settings, target recipe when applicable and active plan revision. A requested but inactive Final cannot count as a Final capture. |
| `VER-VIS-002` | A visual mismatch identifies first differing frame and diff artifact; baseline replacement requires a manifest/reason update. |
| `VER-VIS-003` | Exact, thresholded, and semantic/region comparisons are distinct result classes and do not collapse into one pass/fail score. |
| `VER-ART-001` | A result bundle contains the manifest, command/replay log, per-tick JSONL/CSV, summary, errors and hashes. Record capture references for capture profiles. An explicitly excluded capture is `not_applicable`. A missing required capture leaves the claim `incomplete`. |
| `VER-ART-002` | A result can be reproduced from retained or content-addressably retrievable exact inputs verified against recorded hashes and declared source/backend/build revisions; delete a required input and assert incomplete/failure, never substitution or success. |

## Evidence and tradeoffs

| Area | Evidence level | What it establishes | Limit/gap |
| --- | --- | --- | --- |
| Shared typed control, discovery, revisions, reconnect | **Established design evidence** in [engine control research](../../research/subsystems/tools/control.md) and [engine control decision](../../decisions-made/engine-control.md) | One authoritative service can serve CLI, GUI, and agents; stale writes and cursor recovery are contract concerns. | No Ichor implementation or Blood ABI has been validated. |
| Fixed-step, replay inputs, canonical hashes, first-divergence reporting | **Proposed protocol/design rationale** in the [physics benchmark](../../research/physics/evaluation/benchmark.md) and input/scheduling pages | A fair protocol should record inputs, seeds, revisions, raw per-tick artifacts, and distinct same-build/cross-platform claims. | The benchmark is a plan, not an Ichor result; no Ichor runs, cross-platform measurements, or final tolerances exist. |
| Offscreen/null rendering as separate headless modes | **Established architectural recommendation** in the existing tooling research | Simulation tests need not launch a GUI; visual tests need a declared render path. | Actual renderer/device capture equivalence is unverified. |
| OpenRPC and Bevy Remote | **Unpinned external primary documentation** ([OpenRPC](https://spec.open-rpc.org/), [Bevy Remote](https://docs.rs/bevy_remote/latest/bevy_remote/)) | Their published protocol/reflection patterns are candidate prior art for discoverability and typed queries. | Links were not independently retrieved or pinned here; they do not define Ichor’s state transactions, replay guarantees, visual diff semantics, or Blood bindings. |
| Origin Engine headless/probe/replay | **Emerging implementation precedent** (repository claims, not independent validation) | A shared schema, headless host, command channel, captures, and replay can be designed together. | Different language/runtime/product; claims and current revision need re-checking before adoption. |
| Physics backend determinism and benchmark numbers | **Candidate-specific upstream claims and proposed benchmark protocol**; see Jolt, Rapier, Box2D, and benchmark links | Backend guarantees/settings must be pinned and measured rather than generalized. | Upstream docs and published timings were not reproduced by Ichor; source revisions, licenses, devices, and build modes remain gaps. |

The principal tradeoff is observability versus perturbation. Per-tick state dumps and debug geometry improve diagnosis but can change scheduling, allocation, or timing. Therefore diagnostics are opt-in, bounded, versioned, and their presence is recorded in the manifest; correctness runs must have a low-intrusion mode. A second tradeoff is portability versus fidelity: engine-authored snapshots and tolerance-based state are portable candidates, while backend-native snapshots and exact pixels are higher-fidelity but narrower artifacts.

## Unresolved choices and Blood gates

- What is the canonical operation/schema source: authored contract with generated runtime registration, runtime registration exported to a versioned catalog, or a hybrid?
- Which numeric canonicalization and tolerance policy is appropriate per subsystem, and which state is authoritative for a hash?
- Are snapshots portable across backend versions, or only within a pinned backend/build? Can live migration ever be supported?
- Which renderer/offscreen path is supported on each target, and what color-management policy applies to visual baselines?
- Which external inputs (network packets, clocks, OS/device results, GPU readbacks) must be recorded, mocked, or declared nondeterministic?
- What capture retention, baseline approval, artifact size, and privacy policy applies to CI and agent runs?

Blood gates include reflection/type metadata, generated schemas, stable serialization, clock/input control, process/worker support, threading/atomics, target-specific offscreen rendering, and native ABI/FFI. These gates affect implementation and the strength of claims, not the requirement for headless operation, replay artifacts, or explicit verification contracts.

## Choosing a test

Use [Blood's released test facilities](../../research/blood-verification.md)
in development and CI. Start from the contract's observable behavior.
Share generators, independent reference rules and recorded inputs across
tests. Reuse the same fixture where the claim and environment match.
Keep required repetitions and independent oracles.

| Claim | How to test it | What must still run |
| --- | --- | --- |
| An input obeys a rule | Use fixed unit cases for known boundaries. Generate values with `blood test` and `std.Tape`. Use `verify.compare` against an independent reference for codecs, migrations and optimized paths. | Retain malformed, compatibility and cross-version fixtures. A shared implementation can agree with itself. |
| A workflow respects state and progress rules | Write one `verify.Model`. Sample long walks. On a small exact domain explore reachable states, check invariants and deadlocks, and check any temporal obligations under explicit fairness. | Show each required transition and refusal was exercised. Run longer and production-sized cases outside the finite abstraction. |
| The implementation follows those rules | For an effect-free core use `Spec.conform` on the exact exhausted graph. Use refinement where multiple concrete states map to one abstract state. Check output and side effects separately. | Drive the real CLI, RPC, filesystem, network or device wherever the contract observes it. Keep actual process death, recovery, authorization and external compatibility tests. |
| Concurrent operations admit the required ordering | Use `explore_dfs` as a reference on small schedules. Validate declared conflicts and enabled actors before using `explore_dpor`. Check actual invocation and response histories against the model with `linearizable` where the contract promises that order. | Exercise real contention, cancellation, affinity, shutdown and publication. Compare serial and parallel executions for `EXE-CONCUR-001`. A modeled interleaving cannot certify hardware behavior. |
| Simulation, presentation or performance meets a profile | Use the engine manifest, checkpoint and capture oracles above and the [performance protocol](../performance-design.md). | Preserve independent same-process, fresh-process, cross-target, visual, audio, device and budget checks where required. |

For a generated or model-based harness, plant a defect that violates the
named rule and require the expected failure and a clean control. A different failure,
a harness exception or an unreachable assertion cannot validate the test.
Record the explored domain, budgets and witnesses under the
[evidence rules](../../../PROGRESS/evidence.md#evidence-record).

## Verification plan

Start stateful CLI testing with the [scene-edit pilot](scene-edit-verification.md).
Run generated edits and minimized regressions against the real backend.
Repeat the saved choices and collect new observations for comparison.
Engine replay separately restores tick inputs, external results and checkpoints.

Stage the corpus by [milestone](../../../PROGRESS/milestones.md#dependency-dag).
Exercise [direct Debug rejection](session-design.md#release-rejection) at
M3 and repeat on the packaged backend at M7. At M5 run scripted input, a
[fixed-step physics case](../../research/physics/evaluation/fixtures.md)
and checkpoint restore headlessly in the same and a fresh process.
Add the offscreen image at M6 for capture profiles. Retain authorized
[evidence](../../../PROGRESS/evidence.md#evidence-record) and report gaps
under the [benchmark protocol](../../research/physics/evaluation/benchmark.md).
One target cannot establish cross-platform determinism.

Expand that corpus with timestamp-boundary and late-input cases; duplicate-
timestamp ordering; pause/step, time-scale, and bounded catch-up/drop cases;
semantic-versus-incidental event-order perturbation; dynamic RNG stream
creation and checkpoint continuation; external-result missing/unsupported/
malformed cases; and asset generation/product publication, eviction, and
stale-handle cases. Each fixture runs same-process and fresh-process with
first-failure artifacts.

## Source notes

The external links and summaries here are inherited from the repository’s research pages and should be rechecked against pinned revisions before a decision. In particular, OpenRPC/Bevy Remote document protocol/reflection patterns, while Origin Engine, Jolt, Rapier, Box2D, and published neural/GPU timings provide precedent or candidate-specific evidence rather than independent validation of Ichor. For the later Blood runner experiments and their scope, see the [verification research](../../research/blood-verification.md).

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
