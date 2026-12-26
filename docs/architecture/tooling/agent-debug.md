# Agent debugging and diagnostics

The [separate development-only Debug CLI](../../decisions-made/engine-control.md)
is agreed. This page proposes detailed operations and checks. Run the
[disposable beta example](../../getting-started.md#inspect-development-behavior)
with `ichor-debug` and inspect [current coverage](../../../PROGRESS/matrix.md#ag-debug-001).
The `ichor agent` and `ichor debug` forms below are [illustrative aliases](agent-interface.md#contract-conventions).
The regular `ichor` binary has no Debug mode.

The backend remains authoritative. Both CLIs use the typed, discoverable
JSON-RPC service, session revisions, observation cursors, idempotency, and
structured errors defined by [shared session design](session-design.md). The
debug CLI is an additional client and capability profile, not a privileged
replacement for validation or transactions.

## Boundary: normal CLI versus debug CLI

| Interface | Intended use | Allowed effects | Build policy |
| --- | --- | --- | --- |
| `ichor agent` | Reproducible project work and verification | Reads, ordinary edits, headless runs, scripted input, checkpoints/replay, captures and reports | Available wherever the normal engine service is available; no debug override capability required |
| `ichor debug` | Prepare disposable tests or diagnose a live development session | Ordinary calls retain their checks. Named setup, live pause, queue and Step controls, instrumentation and overrides require explicit development capabilities. | Development only. Shipping builds exclude the client surface and handlers. |

Illustrative CLI aliases map session pause/step to debug.pause/debug.step, attach to session.open, and world override to the named debug.override operation. Normal run/test commands map to discovered verification operations. Both clients use one catalog filtered by build and authority and return a stable discriminated
JSON result/error inside the JSON-RPC response. The examples below abbreviate the outer JSON-RPC envelope and omit full manifest/ID fields for readability; the referenced job/run manifest is the immutable provenance, not a mutable path.

```console
$ ichor agent run start --json --fixture-manifest fixtures/door-lock.json
{"kind":"run_result","status":"passed","run_id":"run-204","ticks":120,
 "state_hash":"sha256:7c8e…","artifacts":["out/run-204/manifest.json"],
 "provenance":{"manifest":"fixtures/door-lock.json","renderer":"none"}}

$ ichor debug session pause --json --session play-17 --phase after_simulation --idempotency-key dbg-pause
{"kind":"debug_result","status":"accepted","operation":"debug.pause",
 "paused":true,"tick":480,"phase":"after_simulation","revision":87,"observation":"obs-902"}
```

The debug CLI may bypass a gameplay rule (for example, teleporting an actor
through a locked door) only after capability and precondition checks. It never
bypasses type or schema validation, object identity/generation checks, memory
safety, access control, transaction atomicity, or content/build pinning. Every
override includes a reason, target/object, expected observation, trace ID and
resulting tick/phase. It is an explicit replay input and an auditable event;
it does not rewrite history or decrement a revision.

Normal tests must run without debug capabilities. A debug override is not a way
to make a failing test pass: a test that requires one declares a separate
development diagnostic scenario and reports the override in its manifest.
Use `debug.step` on a paused development world. The regular CLI uses
the verification runner's fixed clock (`VER-RUN-002`) in an isolated run.
Each accepted single-step request advances its own target once across retries.

## Disposable test setup

**Proposed fixture for [AG-DEBUG-001](#contract-ids-and-reuse) · [Matrix](../../../PROGRESS/matrix.md#cap-debug--development-debug-cli-and-diagnostics).** Keep the
ordinary CLI free of privileged setup. Debug can orchestrate validated
[authoring batches](agent-authoring.md#operation-family) for a pinned recipe,
seed and size. Require a fresh backend-owned scratch target, never the active
project or an arbitrary path. Verify its initial semantic digest and discard
the copy on failure or teardown. Repeat the seed on a clean target and compare
counts, relationships and values independently of live IDs.

For a failure ordinary inputs cannot reach, use a named intervention.
For example, `fail-next-batch-precommit` targets one `author.batch.apply`
after preparation and before commit. The separate import case targets
`fail-next-dependency-scan`. These are proposed fixture names. Bind each
to the authorized test run, target, operation attempt and phase. Reject unknown names, wrong targets
and non-disposable projects. No arbitrary writes or validation switches.
Record arming and consumption in the private test trace. Retrying the
setup request cannot rearm a fault. Clear unused faults on cancellation,
expiry, restart or teardown.
Require one witnessed hit, an unaffected sibling target and a successful
unarmed control. Missing proof of the hit leaves the case incomplete.

For the two prepared authoring operations see the
[development fault contract](../../getting-started.md#bind-a-precommit-fault).
The separate bulk recipe and dependency-scan intervention above remain
proposed. See the [scene-edit rollback case](scene-edit-verification.md#one-trial),
[large-scene import](copy-diagnostics.md#failed-import) and
[fixture comparisons](../../research/debug-and-diagnostics.md).

## Headless simulation and visual checks

Headless means no GUI, not necessarily no renderer. The agent CLI selects
`none` rendering for simulation-only tests, `null` for render-graph validation,
or a declared offscreen renderer for visual checks. It supplies a
project/content generation, build and capability
profile, seed/RNG registry, fixed clock, assigned input frames, and external
results (or an explicit unsupported declaration). The result is a verification
bundle, not a human-readable success string alone:

```console
$ ichor agent test run --json --fixture-manifest fixtures/door-lock.json \
    --artifact out/door-run
{"kind":"test_result","status":"passed","run_id":"run-204",
 "clock":"fixed/60hz","renderer":"none","events":14,
 "state_hash":"sha256:7c8e…","artifacts":["out/door-run/ticks.jsonl"]}
```

The rendering mode is explicit: `none` omits presentation entirely,
`null` validates the render graph without a device, and `offscreen` performs a
declared capture path. A fixture that requires a renderer must not silently
downgrade to `none` or `null`; it returns a capability/incomplete result.

Visual checks are a separately named oracle. A capture records camera,
viewport, color space, frame/tick, content/shader generations, temporal-history
policy and comparison policy. A mismatch reports the first differing frame and
retains the image diff; it must not be collapsed into a simulation failure:

```console
$ ichor agent test run --json --fixture-manifest fixtures/scene-opening.json \
    --capture scene-opening --compare baselines/scene-opening --artifact out/visual
{"kind":"test_result","status":"failed","failure":"visual_mismatch",
 "first_frame":37,"simulation":"passed","visual":"failed",
 "diff_artifact":"out/visual/frame-0037.diff.png"}
```

The existing `VER-RUN-*`, `VER-REPLAY-*`, `VER-VIS-*`, and `VER-ART-*`
contracts own these semantics. The debug CLI may request a bounded capture or
diagnostic overlay, but the overlay is recorded as instrumentation and cannot
be mistaken for the baseline image.

A replay launch uses the immutable run manifest, not the current project:

```console
$ ichor agent replay start --json --manifest manifest:run-204 --idempotency-key replay-204
{"status":"queued","operation":"replay.start","job_id":"replay-205","manifest_ref":"manifest:run-204"}
$ ichor agent job get --json --job replay-205
{"status":"failed","operation":"job.get","job_id":"replay-205","code":"replay.diverged","first_divergent_tick":71,"diff_ref":"artifact:state-diff-71","manifest_ref":"manifest:replay-205"}
```

## Debug controls and replay

### Paused door check

**Proposed · unverified.** Run [SES-DEBUG-015](session-design.md#testable-contract-ids)
on a development world with an editable door. At the pause barrier record
the clock T, tick 90, input consumption cursor C, empty queue, physics and
gameplay tick counts, project revision, level digest and project history.
Lose the Pause reply and retry with the original key. Require the same
barrier and one pause transition. Start the action counter at zero and
increment it on each committed gameplay delivery. Count RPCs separately.
Observe the queue and trace through a second authorized client after
dropped replies.

| Action | Required observation |
| --- | --- |
| Queue one action for tick 91. Lose its reply and retry the identical request with the same scoped key. | Check after each request. Exactly one pending action, zero deliveries, clock T, tick 90, cursor C, still paused. |
| Inspect and [move the door](session-design.md#moving-a-paused-door) at maintenance. | Read X = 8 from the world and X = 2 from the project. Only the world edit commits. Clock T, tick 90, cursor C, one pending action and no physics or gameplay tick. |
| Step once, lose the reply and retry with the original Step key. | After Step and again after retry, require clock `T + fixed_dt`, tick 91, cursor past exactly one frame, counter = 1, an empty queue and paused state. The trace shows one delivery at tick 91, one fixed tick and its reached phase. |

Use distinct pause, queue, edit and Step keys with current preconditions for
each new operation. Check the saved level and project history throughout.
In a separate run queue an action for tick 92 and confirm Step to 91 leaves
it pending. [Repeat in the editor](agent-contract-map.md#control-fixtures-by-profile)
to check the visible door before Step. The [isolated runner](verification-design.md#run-model)
reuses the input and clock checks without live control privileges.

Repeat with both frames queued. Save a compatible checkpoint at 90
after the edit and before the Step. Run the [failed tick cases](../runtime/step-recovery.md#fail-after-work-starts).
Restore and step twice. Require exactly one delivery per assigned frame
on that restored timeline. Separately restore from 91 and check that
only the later action remains due. Check incompatible restore refusal.

### Development override example

In a separate development session, try to teleport a player through a
locked door. This bypass needs an override. The earlier door edit uses
ordinary world write authority. Commands and wire shapes are illustrative.

Check the effect as well as the method. In the same fixture allow editing
the door and forbid ordinary writes to the controlled player's position.
Try the prohibited move through a component edit, a batch and direct RPC.
Require refusal with unchanged state and no pending effect. An ordinary
edit must still work afterwards.

```console
$ ichor debug session attach --json --session play-17
{"kind":"debug_result","status":"attached","session":"play-17"}
$ ichor debug session pause --json --session play-17 --phase after_simulation --idempotency-key dbg-pause
{"kind":"debug_result","status":"accepted","operation":"debug.pause",
 "paused":true,"tick":480,"phase":"after_simulation","revision":87,"observation":"obs-902"}
$ ichor debug session step --json --session play-17 --count 1 --idempotency-key dbg-step
{"kind":"debug_result","status":"accepted","operation":"debug.step",
 "advanced":1,"paused":true,"observation":"obs-903","tick":481,"phase":"after_simulation","trace_id":"tr-55"}
$ ichor debug world override --json --session play-17 --target world:w7 --op teleport \
    --object live:w7:e5:g1 --x 12 --y 4 --reason "reproduce locked-door escape" \
    --expected-revision 87 --expected-observation obs-902 --idempotency-key dbg-57
{"kind":"error","code":"conflict.stale_observation",
 "message":"world changed before debug override","retry":"snapshot_then_resubmit",
 "expected_observation":"obs-902","current_observation":"obs-903",
 "trace_id":"tr-56"}
```

Each observation token represents the [complete precondition](session-design.md#mutations-and-retries).
Step made `obs-902` stale even though revision 87 still matches. No teleport
occurred. Inspect again at the paused maintenance barrier. With `obs-904`
and a new key for the changed request, resubmit the same intent.

```console
$ ichor debug world override --json --session play-17 --target world:w7 --op teleport \
    --object live:w7:e5:g1 --x 12 --y 4 --reason "reproduce locked-door escape" \
    --expected-revision 87 --expected-observation obs-904 --idempotency-key dbg-58
{"kind":"debug_result","status":"accepted","operation":"debug.override.teleport",
 "session":"play-17","target":"world:w7","revision":88,"paused":true,"tick":481,
 "phase":"maintenance","observation":{"epoch":"e7","sequence":905,
 "safe_point_id":"sp-11","world_incarnation":"w7","session_incarnation":"sess-17",
 "tick":481,"phase":"maintenance"},"transaction_id":"tx-d58","trace_id":"tr-58",
 "replay_input_ref":"trace:tr-58","manifest_ref":"manifest:dev-17"}
```

The actual accepted operation and replay token are defined by the catalog and recorded session manifest; a debug trace never upgrades a normal gameplay test to passed.

The [pause rule](session-design.md#pause-and-step) still applies at tick
481. The override changes only the live world. It cannot advance the
simulation, consume queued input or rewrite the saved scene.
Checkpoint restore starts a new observation lineage and never reuses an old
cursor. Replay records accepted overrides, undo/redo, clock/input boundaries,
RNG and external results using the existing verification contract.

Errors are stable discriminated data, not prose-only exit text:

```json
{"kind":"error","code":"conflict.stale_observation",
 "message":"world changed before debug override","target":"world",
 "expected":{"epoch":"e7","session_incarnation":"sess-17","world_incarnation":"w7","sequence":902,"tick":480,"phase":"after_simulation","safe_point_id":"sp-9"},
 "current":{"epoch":"e7","session_incarnation":"sess-17","world_incarnation":"w7","sequence":903,"tick":481,"phase":"after_simulation","safe_point_id":"sp-9"},
 "trace_id":"tr-56","retry":"snapshot_then_resubmit"}
```

## Diagnostics and profiling

Development instrumentation is opt-in, bounded, versioned and listed in the run manifest.
The normal CLI's [Copy Diagnostics](copy-diagnostics.md) uses a separate local
record and never packages these artifacts.
Correctness runs default to low-intrusion mode. A diagnostic request declares
its duration or tick range, sampling rate, categories and maximum artifact
size. The service reports whether collection can perturb scheduling/allocation
and labels the result `instrumented`; it never presents instrumented timing as
an uninstrumented performance claim.

Useful development-only operations include:

- `debug.dump`: selected semantic state, ECS/query results, scheduler phase,
  render graph, capabilities and recent typed errors; never raw durable ECS
  layout or unbounded memory.
- `debug.trace`: bounded event/safe-point trace with first-failure context,
  command IDs, revisions, observation lineage and replay join key.
- `debug.profile`: CPU/GPU pass timing, allocations, frame/tick latency and
  counters when the target exposes them; returns unavailable capability rather
  than fabricated zeros.
- `debug.capture`: offscreen image, graph/resource diagnostics or debug
  geometry, with provenance that distinguishes it from a visual baseline.

Each diagnostic artifact carries engine/build/schema/content/backend/profile
identity, target and session incarnation, tick/phase, observation sequence,
trace ID, sampling configuration, wall-clock timestamps (for audit only), and
the exact error/capability status. Sensitive values are filtered according to
the caller's authorized projection. Retention and upload are explicit; a
summary must link to raw artifacts so later analysis does not depend on one
score.

## Contract IDs and reuse

The following are the only new agent-specific gaps proposed here. Existing
session and verification IDs remain the canonical tests for pause/step,
capabilities, retries, replay, visual comparison, artifacts and profiling;
these IDs test only the CLI-specific boundary and diagnostics follow-up:

| ID | Minimum assertion |
| --- | --- |
| `AG-DEBUG-001` | Reject [equivalent forbidden edits](#development-override-example) without effects. Compare each CLI with its authorized view of one catalog. Only authorized Debug can arm the [disposable fixture](#disposable-test-setup). Inspect the release package and registration for absence of Debug tooling, handlers and fault hooks. Rule out ordinary command fallback and run the [direct request test](session-design.md#release-rejection) on the packaged backend. |
| `AG-DIAG-001` | A machine-readable development diagnostic identifies its operation, status/error, session/build/content provenance and artifact references. Requesting a bounded diagnostic returns a follow-up handle or an explicit unavailable/incomplete result. |
| `AG-DIAG-002` | Development instrumentation is opt-in and bounded by the requested tick/time/category/size limits. Its response labels instrumentation and perturbation and preserves authorized redaction and raw-artifact retrieval metadata. |

Existing IDs remain the canonical acceptance checks and must be reused rather
than duplicated: `SES-DISC-001`, `SES-TYPE-002`, `SES-READ-003`,
`SES-RETRY-006`, `SES-DEBUG-011`, `SES-DEBUG-015`, `SES-VERIFY-016`,
`SES-OBS-017`, `VER-RUN-001–003`, `VER-REPLAY-001–005`, `VER-OBS-001–002`,
`VER-VIS-001–003`, `VER-ART-001–002`, and `PERF-01–06`. Their owning pages
define the fixture, oracle and incomplete/unsupported rules; this page only
routes the agent CLI and debug/diagnostic surface to them.

## Primary references and caveats

- [Engine control decision](../../decisions-made/engine-control.md) — shared
  JSON-RPC authority and development-only debug capability.
- [Control research](../../research/subsystems/tools/control.md) — typed
  operation catalog, headless workflow and transport boundary.
- [Shared session design](session-design.md) — revisions, observation
  preconditions, pause/step, retries, capability denial and trace semantics.
- [Verification and replay](verification-design.md) — fixed clock, replay,
  visual capture, artifacts and perturbation policy.
- [Contract owners](../../../PROGRESS/matrix.md) and [evidence rules](../../../PROGRESS/evidence.md)
  for current checks. [Earlier reviews](../../history.md#earlier-reviews)
  explain why these boundaries matter.
- [Architecture evidence register](../../research/architecture-evidence.md) —
  primary-source notes for JSON-RPC/remote control, headless CLI and profiling
  precedent.

The [matrix](../../../PROGRESS/matrix.md) records planned checks.
Documentation CI supplies no CLI, replay or device evidence. OpenRPC/Bevy Remote,
Godot command-line behavior and benchmark guidance are precedent only; they do
not establish Blood ABI support, renderer/device equivalence, replay portability
or Ichor performance. Blood reflection, serialization, process/worker,
offscreen-rendering and target capabilities must be measured before selecting
wire/code-generation or profiling implementations.
