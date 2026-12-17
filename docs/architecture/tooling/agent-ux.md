# Agent-facing tooling UX and benchmark proposal

**Status: proposal; thresholds are provisional and unmeasured.** This page
specifies how to measure the cost and usefulness of the headless tooling
surface for an agent. It does not add a second engine protocol. The typed
catalog, target/revision/cursor rules, transaction semantics, replay oracle,
artifact bundle, and performance measurement rules remain owned by the
contracts linked below.

## Goal and non-goals

An agent should be able to discover an operation, perform a bounded edit or
test, understand a failure, and recover from a stale observation without a GUI
or a tool-specific private state. “Token efficient” means fewer input and
output tokens for the same successful, reproducible outcome; it does not mean
omitting provenance, errors, or the raw artifact needed to reproduce a result.

This proposal measures the control/observation interface and its diagnostics.
It does not choose a model, transport, renderer, physics backend, serialization
format, or universal latency budget. Human GUI usability and model quality are
separate studies.

## Existing contracts this proposal audits and reuses

| Concern | Audited contract and reuse rule |
| --- | --- |
| Discovery and schemas | [`SES-TYPE-002`, `SES-CATALOG-013`](session-design.md#testable-contract-ids): use `control.discover`, operation/version, parameter/result/error schemas, capability filtering, and catalog drift checks. Do not count a hand-written agent API as a new contract. |
| Reads, revisions, and recovery | [`SES-DISC-001`, `SES-READ-003`, `SES-OBS-017`, `SES-RESUME-007`, `SES-CURSOR-021`](session-design.md#testable-contract-ids), plus [`VER-OBS-002`](verification-design.md#testable-contract-ids) and the snapshot/observation-cursor rules in [`session-design.md`](session-design.md#session-lifecycle-and-state-reads). Measure recovery using the existing cursor-expired/resnapshot behavior. |
| Mutations and retries | [`SES-CONFLICT-005`, `SES-RETRY-006`, `SES-ATOMIC-019`, `SES-SCOPE-008`]: use expected revision/observation, scoped idempotency, atomic no-change failure, and explicit unknown outcomes. Do not treat a retry workaround as UX behavior. |
| Undo, redo, debug and convergence | [`SES-UNDO-009`, `SES-UNDO-REF-018`, `SES-REDO-010`, `SES-DEBUG-011`, `SES-DEBUG-015`, `SES-CONVERGE-012`, `SES-REDACT-022`](session-design.md#testable-contract-ids) govern compensating operations, trace and redaction. |
| Replay and visual evidence | [`VER-RUN-001–003`, `VER-REPLAY-001–005`, `VER-OBS-001–002`, `VER-VIS-001–003`, `VER-ART-001–002`]: use the existing manifest, fixed clock, first divergence, visual comparison classes, and retrievable result bundle. |
| Runtime and service diagnostics | [`EXE-BACKEND-001–004`, `EXE-OBS-001`, `SVC-*`, `CONTENT-001–023`, `EXPORT-001–006`]: capability absence, content generation, typed service errors, and export provenance remain authoritative. |
| Runtime performance | [`PERF-01–06`](../performance-design.md#future-contract-tests): reuse preregistration, repeated distributions, environment/clock metadata, required-lane `incomplete`, profile-declared `unsupported`, and quality-matched comparisons. Agent UX does not turn a missing threshold into a pass. |

The only proposed additions on this page are the `AG-UX-*` checks below.

## Measurable UX model

Each run has a fixture manifest, catalog/build/content revisions, model/client
adapter version, tokenization name/version, seed, and an action budget. The
agent receives the same operation catalog and result/error schemas available
to other clients. A harness records every request, response, event, retry,
cursor, token count, byte count, wall-clock interval, and final artifact
references. Count tokens with the declared tokenizer, not a character/4
estimate. Report input and output separately. Retain raw messages only in
access-controlled fixture evidence. Exclude them from [app diagnostics](copy-diagnostics.md#what-survives-restart).

Measure the following per task and report median, p90, p95, p99, max, success
rate, and incomplete/unsupported rate over 30 fresh-process runs per task/variant initially; preregister N before running (larger N for product confidence claims). For a rate threshold q, require at least ceil(N × q) successes (e.g. 98% at N=30 requires 30/30); report exact counts and a binomial 95% interval separately, not an unearned confidence guarantee.

| Metric | Definition (the denominator is explicit) |
| --- | --- |
| Task success | Fraction of runs reaching the manifest’s expected state/result and required artifact, with no contract violation. For a negative fixture, a prescribed rejection with verified unchanged state is a successful task, not successful gameplay or export. `incomplete` and `unsupported` are not successes; report them separately from failed runs. |
| Input tokens | Sum of tokens in agent-authored requests, excluding harness metadata; report discovery, action, and recovery separately. Tool/schema definitions, wrapper/tool-call tokens, model-visible images, and model-internal reasoning tokens are separate counters, never silently folded into this number. |
| Output tokens | Sum of tokens in service responses/events consumed by the agent; raw artifact bytes and image bytes are reported separately, not converted into tokens. Report text, structured JSON, tool wrappers, and model-visible image-token estimates as separate lanes. |
| UX token cost | Input + output tokens through the first successful terminal result, including required discovery and recovery. A failed run reports cost through first failure. The default threshold lane is client-visible text/structured request + response/event tokens, including every consumed discovery/schema result, retry and recovery event. Tool declarations/wrappers, image estimates and model-internal usage are additional separately reported lanes; report their sum where available as model-billed cost, never substitute it for the threshold lane. Unconsumed events are not charged but their byte counts are recorded. |
| Useful-token ratio | Tokens in schema fields, changed-path summaries, actionable diagnostics, progress, and requested results divided by output tokens. The manifest defines a field allow-list; serialize the wire payload canonically for this diagnostic metric; attribute each tokenizer span once to the smallest enclosing useful leaf/path only when the full span is within it. Structural punctuation and unlisted/repeated fields are overhead unless explicitly required. Sum useful/total spans across responses per run; zero output is unavailable, not a perfect ratio. Retain the serialization and attribution policy; prose is not automatically useful. Report the lower p05 percentile (not p95) when applying a lower-bound target. |
| Action count | Requests sent, and separately accepted mutations, retries, resnapshots, and redundant reads. A retry with the same idempotency key is one logical action but remains visible in transport counts. |
| Recovery cost | Additional tokens, requests, and wall time after `cursor.expired`, stale conflict, lost response, or typed validation error until the task succeeds or is classified. |
| Diagnosis quality | Fraction of injected failures where the first response identifies stable error code, operation, target, path/field when applicable, current/expected revision or observation, required capability/input, and a next legal action. |
| Provenance completeness | Fraction of terminal results carrying the required manifest/build/content/fixture/artifact references; missing provenance is not UX success. |
| Time-to-useful-result | Wall time from first request to first response containing a usable state/result or actionable diagnostic; report service and transport times separately when available. |

Do not optimize a single aggregate score. Publish the distributions and the
token/latency/success trade-off; a shorter answer that causes an extra failed
edit or loses a revision is worse UX.

### Provisional acceptance thresholds

These are starting hypotheses for a local, warm, same-build profile—not product
budgets. Record them before execution, label any result `threshold pending`
until approved, and revise only with a manifest/versioned rationale.

| Metric (task class) | Provisional target |
| --- | --- |
| Discovery + one read (small fixture) | p95 ≤ 1,200 output tokens and ≤ 4 requests; success ≥ 98% |
| Deterministic edit (small fixture) | p95 ≤ 1,500 total tokens and ≤ 4 requests; success ≥ 95% |
| Recovery from stale cursor/conflict | p95 ≤ 1,000 additional tokens, ≤ 3 additional requests, and ≥ 95% diagnosed/recovered |
| Useful-token ratio (non-artifact response) | p50 ≥ 0.70; p05 ≥ 0.50 |
| Structured injected-error diagnosis | ≥ 98% include stable code + target/operation + actionable next step; ≥ 95% include relevant path/revision/capability |
| Replay/benchmark launch | p95 ≤ 2,000 total tokens before the run starts; 100% preserve manifest and artifact references |

These numbers intentionally exclude model inference time and GPU/physics work;
they are not engine frame budgets. A profile may set stricter limits, but must
state why and keep the same metric definitions.

## Benchmark fixture workflows

The UX harness uses two content scales and two dimensions while reusing the
physics fixture manifests; it does not invent alternative physics oracles.
Each workflow runs in discovery-first and pre-cached-catalog modes, and in
low-intrusion diagnostics mode. The expected state, events, tolerances, clock,
seed, capabilities, and required artifacts are copied from the owner fixture.

### 2D workflow: `agent-ux-2d-edit-replay-v1` (proposed fixture selection)

Use `2d-joints-v1` from the shared physics fixtures (and `2d-drop-stack-v1` as a read-only variant).
The scripted task is: discover the world snapshot and relevant edit operation;
open the pinned session; inspect the selected body/joint; supply exactly the registered tick-60 opposite-corner impulse using its fixture magnitude/direction and expected observation/idempotency key; never change unrelated parameters. A different edit requires a separately versioned derived fixture and oracle;
advance controlled ticks; request a bounded observation; then launch the
existing replay and retrieve the result bundle. Inject, in separate runs, a
stale observation, duplicate retry, expired cursor, and malformed field.

Success requires the existing physics/replay oracle, accepted transaction and
trace, correct no-change rejection for invalid input, and a retrievable
manifest/result artifact. Record per-stage tokens, action counts, diagnosis
fields, and first-divergence references.

### 2D gameplay/UI workflow: `agent-ux-2d-gameplay-ui-v1` (proposed fixture selection)

Proposed manifest `agent-ux-2d-gameplay-ui-v1`, revision 1: small authored world with actor A, menu controls A and B, initial focus A, gameplay action MoveRight and UI action Next. Fixed ticks: 1 Next (focus B, no gameplay input), 2 MoveRight held (action true), 3 disconnect held device (action false/release event), 4 hide B (declared focus fallback A), 5 inspect. Capture semantic action/focus events and observation log. Negative branch injects stale observation from tick 1 at tick 5; reject without mutation. Required capabilities: semantic UI/input and isolated fixed clock; no renderer. Owner assertions SVC-INPUT-001/SVC-UI-001 and SES-OBS-017; register exact project/content hashes, action map, simulation rate, seed and expected event order before execution.

### 3D workflow: `agent-ux-3d-benchmark-diagnose-v1` (proposed fixture selection)

Use `3d-drop-stack-v1`, `3d-mixed-rigid-v1`, and `3d-joint-chain-v1`; add
`queries-churn-v1` as the scale variant. The task is: discover capabilities
and benchmark operation; select a manifest/backend/profile; run headlessly;
inspect a bounded contact/query summary; compare the existing quality and
timing distributions; and retrieve raw JSONL/CSV plus summary and replay
references. Inject an unavailable capability, missing product generation,
quality-threshold failure, and expired observation cursor.

Successful supported runs pass the benchmark’s existing correctness and performance rules; unsupported/incomplete runs are separately classified and never pass. In explicit negative cases the expected diagnostic is itself the task oracle, and each
failure names the fixture, lane, capability/input, threshold, and artifact.
The agent must not be asked to consume full per-tick output by default: request
a bounded summary and follow a diagnostic reference for detail.

### Authoring/export workflow: `agent-ux-author-export-v1` (proposed fixture selection)

Proposed manifest `agent-ux-author-export-v1`, revision 1: project P revision 1, scene S with object D and asset M referencing texture T, generation G1. Inspect D/M, rename T (retain AssetId), apply a single batch setting D material to M and updating a display property; revision advances once. Request capture of the new project/content tuple; between capture and publication another client changes the display property (revision advances once) and explicitly publishes G2. Current-only export using the original tuple must reject with stale_preview and keep previous package; pinned historical export of original tuple must be valid, labelled stale, with closure from G1. Inject invalid component value in separate run: no document/revision/event change (SES-ATOMIC-019). Require content import/cook, offscreen capture if visual oracle selected, and export profile. Register exact source/product hashes, configuration, camera/history and baseline, job synchronization waypoints and artifact hashes/expected predicates before run. Owner oracles CONTENT-003/005/009, SES-PREVIEW-020, EXPORT-001/002/006 and VER-VIS-001.

Scale variants multiply the shared fixture by 10 and 100 only where that
fixture permits it. They are separate workload IDs and must not be mixed with
the base baseline.

## Baselines and comparison protocol

Create a baseline record from the same catalog, fixture revision, build, client
adapter, tokenizer, profile, hardware, and diagnostics mode. Compare at least
two presentation variants—full catalog/schema payload and compact catalog plus
on-demand schema fetch—while holding the logical task, semantic mutation sequence and correctness oracle identical. Discovery request sequences may differ; count every schema-fetch request. Warm-up policy,
repetition count, clock calibration, and threshold records are immutable for a
comparison. Use the preregistered 30 (or larger declared N) fresh-process repetitions for UX/performance distributions
and preserve every raw conversation; repeat anomalous runs under the existing
benchmark protocol. Compare p50/p95/p99 and bootstrap 95% confidence intervals,
not one run or an aggregate score.

The first baseline is an instrumented reference client that follows the
shortest legal operation sequence (not a human or model benchmark). Subsequent
agents/clients compare against it with the same task and required evidence.
Report token regression, request regression, latency regression, diagnosis
coverage, and success change independently. Suggested investigation triggers,
also provisional, are >20% p95 token increase, >20% p95 recovery-cost increase,
>10 percentage-point success decrease, or any provenance/contract violation.
They are alerts, not automatic implementation choices.

## Structured errors and useful diagnostics

Existing typed errors remain the semantic authority. This proposal requires
that their machine-readable payload expose, as required by a preregistered error applicability matrix: stale revision/observation requires current/expected + target; malformed field requires command index/path/constraint; cursor expiry requires scope and refresh action; capability absence requires capability/profile; missing generation requires ID; threshold failure requires metric/lane/threshold and observed result. All include code, operation, target and legal next step when authorized. Example CLI domain error:

```json
{
  "code": "conflict.stale_revision",
  "operation": "edit.apply",
  "target": "world",
  "message": "expected observation is no longer current",
  "expected": {"revision": 41, "observation_sequence": 184},
  "current": {"revision": 42, "observation_sequence": 186},
  "paths": ["door-17.transform.angle"],
  "retry": {"allowed": true, "action": "session.snapshot"},
  "artifact": {"manifest": "...", "trace": "..."}
}
```

`message` is for a human; `code`, operation/target, structured expected/current
state, paths, capability/input identifiers, retry policy, and artifact links
are for an agent. Never expose a guessed fix or silently retry. Redaction must
follow the existing authorized projection contract. Diagnostics may be bounded
(`limit`, `cursor`, `fields`) and should point to retained detail rather than
inflate every response.

## New contract gaps (only this page)

| ID | New assertion |
| --- | --- |
| `AG-UX-001` | A versioned agent-UX harness executes a named 2D or 3D workflow through the existing typed catalog, records request/response tokens, actions, timing, diagnostics, and artifacts, and reports success/incomplete/unsupported without changing the semantic oracle. |
| `AG-UX-002` | A benchmark report records tokenizer identity, input/output/useful-token counts, request/recovery counts, latency distributions, baseline identity, threshold revision, and raw conversation references; missing required lanes are not pass. |
| `AG-UX-003` | For each injected stale, cursor, validation, capability, content, and benchmark-threshold failure, the structured diagnostic has a stable code and enough operation/target/context plus a legal next action to meet the declared diagnosis metric, without unauthorized data. |
| `AG-UX-004` | The 2D and 3D workflows use shared fixture IDs, pinned revisions, and existing replay/benchmark/artifact oracles; a token-efficient summary cannot substitute for required raw evidence or correctness. |
| `AG-UX-005` | Baseline comparison reports distributions and independent token, latency, success, provenance, and diagnosis regressions under preregistered provisional thresholds; no aggregate UX score alone qualifies a client. |

## Rollout and open decisions

Start with one 2D and one 3D fixture, local transport, one tokenizer, and
discovery-first mode. Add cursor recovery and injected errors before comparing
clients. Then add scale variants, remote transport, and model-generated tasks.
Thresholds, useful-field allow-lists, artifact retention/privacy, tokenization,
and whether auxiliary model-billed cost thresholds are required remain approval questions.
Until approved and measured, all targets on this page are provisional and no
agent UX claim should be used to select an engine dependency.
