# Shared session protocol for GUI, CLI, and debug CLI

**Status: Proposed.** This document refines the agreed
direction in [engine control](../../decisions-made/engine-control.md) and the
research recommendation for typed, discoverable operations
([control research](../../research/subsystems/tools/control.md)). It is a
design contract. Examples illustrate the proposals. Check the beta's
[dispatch](../../../backend/session.blood), [catalog](../../../engine/catalog/)
and [process tests](../../../integration/README.md) for available operations.

## Decision in one paragraph

The engine service owns project and running-session state. GUI, normal CLI, and
development-only debug CLI are peers that use one transport-neutral JSON-RPC
2.0 service. Typed operation definitions are the source for runtime
registration, OpenRPC/JSON Schema, CLI help, and client bindings; runtime
discovery filters that catalog by build and capability. Accepted mutations are
transactions with a monotonically increasing target revision and an
idempotency key. Clients consume an ordered change stream, resume from a
cursor, or take a fresh snapshot when retention has expired. Optimistic
revision checks make stale writes explicit conflicts. Undo and redo are
first-class compensating transactions, never silent rewrites of history.

## Project storage

Use [Blood bsqlite](../../decisions-made/native-storage-and-ui.md#project-persistence)
behind the project authority. The durable transaction includes the event
and the idempotency receipt. Keep live ticks, client grants and private
trial execution outside the saved scene.

For the local profile, inspect the [snapshot adapter](../../../storage/README.md)
against that decision. Check bound values, fresh keyed connections and
private staging. Interrupt either side of publication under the project
lock. Reopen with the service and compare the authorized state, revision,
event and receipt through normal clients. Require one consistent outcome
and no second database access path, including reads. Retry a lost reply
under `SES-RETRY-006`. A staged database or journal must never become
the published project on its own.

## Control and preview data

Keep commands on [typed JSON-RPC](../../decisions-made/engine-control.md).
Start with JSON for events, sparse deltas, snapshots and catch-up. Retain
each edit, undo, redo and audit fact in order under its retention policy.
Never infer success from a preview. Preserve readable CLI output and
[authorized inspection](../../research/engine-protocol/protocol.md#inspect-without-recording-the-payload)
without recording raw payloads in production diagnostics.

Starting, accepting and discarding a [playable preview](playable-previews.md)
are reliable control operations. A client losing a visual sample or
closing a view cannot commit the proposal.

Only superseded, transient preview samples may be combined in delivery,
with [explicit cursor coverage](canvas-events.md#reactive-projection-pipeline).
Batch exact records first. For dense read-only transform previews alone,
[typed CBOR](../../research/engine-protocol/transforms/README.md) is an
unqualified experiment. Compare with tuned JSON under identical permissions,
delivery and load. Require negotiated versions, a clean JSON recovery path,
[negative controls](../../research/engine-protocol/conformance.md) and a
[measured Blood and viewer benefit](../../research/engine-protocol/transforms/retest.md).
Proxy timings grant no support.

## Scope and vocabulary

| Term | Meaning |
| --- | --- |
| **Service** | The engine-owned authority for one project/session scope. |
| **Target** | A named state space: `project`, `session`, `world`, or another registered target. A request must name it. |
| **Revision** | A target's monotonically increasing version after an accepted transaction. Revision `0` is the initial state; it is not a simulation tick or scheduler phase. |
| **Cursor** | A client position in a retained event stream: stream generation plus sequence, with the target revision carried as event metadata. It is not interchangeable with a state revision. |
| **Transaction** | One atomic command, or an explicitly grouped set of commands, that either commits entirely or has no state effect. |
| **Operation ID** | Stable identifier for a typed operation, such as `session.snapshot` or `edit.apply`; it is not a request ID. |
| **Object ID** | Persistent authored ID or live entity handle as defined by [identity and ownership](../identity-and-ownership.md). Requests do not substitute one for the other. |
| **Capability** | A named, build-time/runtime permission such as `debug.override.teleport`; capability absence is observable in discovery. |

The service may have multiple clients, but a session has one authoritative
ordering. A transport disconnect does not roll back committed work.

Transactions are isolated to one named target. A project/content edit does not
silently mutate a running session or world, and a live-world edit does not
promote itself into project data. Operations that intentionally cross this
boundary must name every affected target and use an explicit multi-target
transaction contract; until that contract exists, the service rejects such a
request before changing any target.

The [workspace preview choice](../presentation/presets/inspection.md#workspace-selection)
has its own target scoped to the personal profile and workspace. The
[catalog](agent-discovery.md#example-catalog-entries-for-review) exposes
its preference revision to both clients. Saving a choice advances only
that revision. A one-run request does not write this target. Neither
operation authorizes a project edit or enters the project's undo history.
A [pane, tab or workspace switch](canvas-layout.md) is local. It cannot
select or save a different preview setting, change a grant, apply an
Inspector draft or substitute a new target for a pending request.

Atomicity includes validation and publication within that target: the service
must validate the complete command, prepare all derived changes and event data,
and publish them together at the commit point. A failed validation, preparation,
or publication leaves the target state, revision, visible products, and event
stream unchanged. This is an in-process state guarantee; persistence and
recovery of an accepted edit are specified separately below and do not require
a write-ahead log for a volatile session. For persisted targets the
[project store](#project-storage) recovers state, revision, event and
durable outcome together. A crash before commit restores the previous
state with no commit. A crash after commit preserves the accepted outcome
and event even if the writer lost the reply. The editor’s [private checkpoint](draft-recovery.md#if-apply-was-in-flight)
contains no authority. Only the service can confirm the outcome.

Every session pins a ContentGeneration (catalog publication revision plus immutable product manifest identity; not an individual asset content_revision):
derived-product hashes, importer/schema versions, and migration set. A session
open or reset fails if the requested ContentGeneration cannot be resolved. A
reimport or catalog update creates a new ContentGeneration and cannot change
the meaning of an existing session implicitly; clients must explicitly reload,
restart, or opt into a documented migration.

Previews and exports must carry provenance for the project revision and pinned
`ContentGeneration` they observed. An export explicitly pinned to historical
inputs may proceed and must label its artifact with those revisions as stale
relative to the current project. A current-input export must fail with
`stale_preview` if either changes before packaging; it must not silently refresh
or produce a mixed-generation artifact. The build/export contract is defined in
[delivery/distribution](../delivery/distribution.md).

## Protocol shape

### Typed, discoverable contract

Each registered operation has an ID, version, parameter schema, result schema,
structured error schemas, target scope, side-effect class, required
capabilities, and concurrency/retry policy. The catalog is published as an
OpenRPC document (or a compatible export) and is also returned by
`control.discover`. JSON-RPC 2.0 defines request, response and error messages. It
does not define discovery, subscriptions, revisions, or retries, so those are
Ichor contract extensions.

The recommended source of truth is authored typed definitions compiled into
runtime metadata. Runtime registration may add plugin operations, but CI must
export a versioned catalog and detect schema drift. Pure runtime reflection is
useful for fields and inspectors, but is not sufficient to describe mutation
invariants, permissions, transaction boundaries, or compatibility guarantees.

Illustrative operation metadata for a caller allowed to edit all three
target kinds. The service filters the exposed scopes by authority and
checks the chosen target, command and field on every request.

```json
{
  "id": "edit.apply",
  "version": "1.0",
  "params": "#/schemas/EditApplyParams",
  "result": "#/schemas/EditApplyResult",
  "errors": ["conflict.stale_revision", "conflict.stale_observation",
             "validation.failed", "capability.denied", "idempotency.reused"],
  "target": "project|session|world",
  "effects": "mutate",
  "requires": ["target.write"],
  "retry": "idempotency_key_required"
}
```

Here `target.write` denotes permission for the named target. Project
permission alone cannot authorize a world edit. The `world` variant
requires `world_id` and the [live preconditions](#mutations-and-retries)
for the [door edit](#moving-a-paused-door).

`control.discover` returns only operations available to the connected build and
client capability set. A hidden operation is not a security boundary: the
service must still reject an unauthorized raw request with a stable
`capability.denied` error. Shipping builds must not register development-only
handlers at all.

### Session lifecycle and state reads

The minimal query surface is:

- `session.open` — select/create a session and return target metadata,
  capabilities, schema/catalog versions, and current revisions.
- `session.snapshot` — return a consistent snapshot plus its revision and a
  cursor watermark.
- `session.checkpoint` — persist a named, engine-owned restore artifact with
  content/build/schema references and a simulation position. This is distinct
  from the read-only observation snapshot and may be restored only when its
  compatibility contract is satisfied. Restoring starts a new observation
  epoch; it never reuses the checkpoint's observation cursor, even when the
  checkpoint reports both watermarks for provenance.
- `state.get` — read typed fields by object ID, with object/field revisions.
- `session.subscribe` — request ordered changes from a cursor; delivery may be
  a JSON-RPC notification or an equivalent transport stream.

A snapshot is self-consistent at one target revision and safe-point observation; it includes the pinned content generation and both transaction and observation stream watermarks where available. The separate observation sequence records simulation changes between edit transactions; a target revision alone does not identify a live world state. For a world target it
also reports simulation tick, scheduler phase, and paused/running state; those
are observations, not substitutes for the target revision. A client that
subscribes after the watermark applies events strictly by stream sequence and
checks target revisions for gaps. A validated transient preview summary may advance its own stream cursor across a contiguous covered range as defined in [canvas events](canvas-events.md#reactive-projection-pipeline); uncovered gaps still require recovery and transaction boundaries are never skipped. If the cursor is unknown or expired, the
service returns `cursor.expired` and the client must snapshot, then subscribe
from the new stream watermark. It must not guess or silently skip. Snapshot acquisition returns consistent watermarks for the independent transaction and observation streams plus a retained catch-up window or equivalent resume token. Clients discard buffered entries at or below each watermark, then resume strictly above it, including events arriving while swapping projections. If retention expires during catch-up, resnapshot before claiming live. A separately registered lifecycle/job stream follows the same cursor principle; it does not impose a common sequence on independent streams. See the proposed [GUI event projection](canvas-events.md). A
checkpoint is created only at a declared safe scheduler point and has no
resumable observation cursor; restoring one must emit a new transaction/event rather than
rewinding revisions.

### Mutations and retries

Use the [writer and retry rules](client-authority.md#writers-and-retries)
for delegated and direct calls. Recheck the observed operation semantics
on new writes. Bind the retry key to that version and canonical input.

`edit.apply` takes a target, command, `expected_revision` (or an explicitly
declared unconditional policy), and client-supplied `idempotency_key`. For a
`world`/live-session target, a caller provides an
`expected_observation` containing the session and world incarnations,
observation epoch and sequence, tick, phase and safe-point ID. This precondition is mandatory for
state-dependent live edits unless the operation explicitly declares an
unconditional policy; the command is accepted only at a safe point where that
observation still matches. Target revision orders transactions, while this
precondition prevents a preview from silently editing over simulation changes
that occurred after it. After repeated conflicts stop and offer a fresh
inspection, a private trial or an authorized development pause. Consider
specific conditional operations at a barrier only if ordinary writes
cannot make progress under measured latency.

On success it returns the transaction ID, resulting revision, changed object/field
versions, and events or an event cursor. A key is scoped to the authenticated
principal, client-instance/key epoch, and target; volatile targets additionally bind the session incarnation, while persisted project targets bind a stable project identity and durable outcome policy independent of process/session incarnation. The key is bound to the operation and canonical payload hash. Repeating the same key with
the same binding returns
the original result without applying twice; reusing it with a different
binding returns `idempotency.reused`.

The service records idempotency entries for at least the event-retention and
retry window, reports their expiry explicitly, and documents whether entries
survive restart. For persisted project edits, the accepted transaction and its
idempotency outcome must be durably recoverable according to the project
persistence policy. Volatile session/world edits are scoped to a session
incarnation; after restart that incarnation is gone, and a retry returns
`session.restarted` without executing automatically. A
persisted project outcome must be queryable by its transaction/key binding even
after the normal event cursor expires. An expired or unavailable entry never
executes the command automatically. While
an identical request is in flight, later requests join or receive
`idempotency.in_flight` and must not execute independently. Clients reconcile
an unknown result through the transaction query, retained event log, or a
snapshot tagged with the same session incarnation for volatile targets; persisted project outcomes are queried with the original stable project/client/key binding across service restart. Expired keys return an
explicit unknown/expired outcome and must not execute as new requests; scoped
key epochs and retention bounds make this detectable.

An expected-revision mismatch returns `conflict.stale_revision`, including the
current revision and the available changed paths within the caller's
authorized projection. Unreadable paths must stay redacted.
The service never silently overwrites a newer value. A client may reread and
submit a new command; automatic merge is allowed only where the operation
schema declares deterministic field-level merge semantics.

### Moving a paused door

At tick 90, [inspect the door](agent-discovery.md#selective-consistent-reads)
in paused world `w4`. An authorized client moves the editable door from
X = 2 to X = 8 using the world form of
[`author.component.set`](agent-authoring.md#operation-family), shown as its
underlying `edit.apply` request. This uses ordinary edit permission and
does not bypass a gameplay rule.

```json
{"jsonrpc":"2.0","id":7,"method":"edit.apply","params":{
  "target":"world","world_id":"w4","expected_revision":41,
  "content_generation":"cg-41","idempotency_key":"cli-2:door:7",
  "expected_observation":{"epoch":"e4","session_incarnation":"sess-9","world_incarnation":"w4","sequence":990,"tick":90,"phase":"maintenance","safe_point_id":"sp-7"},
  "command":{"op":"set","object_id":"live:w4:e17:g2","path":"transform.position","value":[8,0,0]}
}}
```

```json
{"jsonrpc":"2.0","id":7,"result":{
  "transaction_id":"tx-203","revision":42,"changed":["live:w4:e17:g2.transform.position"],
  "observation":{"epoch":"e4","session_incarnation":"sess-9","world_incarnation":"w4","sequence":991,"tick":90,"phase":"maintenance","safe_point_id":"sp-7"},
  "cursor":{"generation":"g7","sequence":184,"target":"world","world_id":"w4","revision":42}
}}
```

The [world event](canvas-events.md#event-envelope-and-domains) advances
the transaction cursor to 184. Observation 991 still reports tick 90.
The input consumption cursor, project revision, saved door at X = 2 and
project undo history are unchanged. A fresh world loaded from the level
starts with the original door.

### Events and convergence

These delivery rules require permission to observe transaction occurrence.
Use [restricted projections](client-authority.md#when-the-occurrence-itself-is-private)
when even that fact must stay private.

Every committed transaction emits one ordered `state.changed` record containing
stream generation/sequence, target, target revision, transaction ID, origin
client, operation ID, and typed change data (or a redacted summary when the
client lacks read permission). The event also identifies the authorized
projection it represents. A client must apply a transaction once, in stream
order, while checking target-revision continuity. A client receiving a redacted
change must invalidate the affected projection and resnapshot its authorized
view; it must not invent a value or claim convergence with an unreadable
projection. Events are
notifications, not acknowledgements: the mutation response is authoritative
for the caller, and reconnect recovery uses the cursor/snapshot protocol.

The GUI therefore does not maintain a private authority. On receiving a CLI
event it updates its view; on a local edit it displays pending/accepted or
conflict status and then reconciles against the response/event. A CLI can use
the same API without starting a GUI. Test the [same-field race](workspace-witnesses.md#select-pin-and-resolve)
against this boundary. A new target revision can invalidate a plan even
if the field is unchanged. Require fresh authorization and validation.
Reconcile a lost reply with its original identity before any new submit.

## Concurrent edits, undo, and redo

The [read-only authoring audit](agent-discovery.md#committed-edit-lookup)
uses retained committed transactions within their existing retention window.
A transaction reference conveys no permission to undo or inspect hidden changes.
Here “client” means the [authenticated logical writer](client-authority.md#writers-and-retries).

### Recommended semantics

1. Commands are validated and committed atomically at one revision. Object and
   field revisions are included for diagnostics; the target revision remains
   the ordering authority.
2. A transaction records a stable trace ID, forward command, inverse data (or a
   durable inverse operation), author/client, target, content/build revision,
   prior revision, resulting revision, and simulation tick/phase when one
   exists. Inverse data must be sufficient for delete, create, rename, and
   nested-value edits; retaining only “set old value” is unsafe for identity
   and reference changes. For identity-affecting operations, the inverse also
   records object generations and the affected reference graph (including
   incoming references), and checks those preconditions at commit. If an object
   was deleted, renamed, recreated, or a dependent reference changed, undo
   returns `conflict.undo` rather than restoring a value onto the wrong object.
   The trace ID is also the join key for replay and debug verification artifacts.
3. Without a selection, `edit.undo` means “undo my most recent eligible transaction in this target,”
   not “decrement the global revision.” It submits a new compensating
   transaction. The inverse is checked against the current state; if another
   client changed the affected paths, return `conflict.undo` with the paths
   and require a deliberate resolution or a new command.
4. `edit.redo` reapplies the most recently undone transaction for that client
   only when its recorded preconditions still hold. A new successful edit
   clears that client's redo chain. Redo is also a new transaction and emits a
   normal event.
5. Undo/redo history is scoped to a target and session lifetime unless the project explicitly persists it. Replay records accepted compensating commands and resolved inverse data; restoring a checkpoint resets the undo chain unless it contains compatible history explicitly. Closing/reopening a session must not imply
   that a live-world inverse is valid for a different world instance.

### Reversing an agent edit

[Human control](../../decisions-made/engine-control.md) includes authorized
Undo and Redo of eligible agent work. The following mechanism is proposed.
A person selects a retained agent transaction, inspects its effects, then
requests Undo for that exact ID and target. Ordinary Undo stays caller-scoped.
At commit, require separate authority to reverse another writer's work,
access to review and change the whole transaction, a retained inverse that
is still eligible and the usual revision, identity and dependency checks. Never undo only the visible
part of a batch. Deny or report unavailable without leaking hidden changes.

On success attribute the new transaction to the person, link the original
and place Redo on that person's chain. Recheck permissions and preconditions
on Redo. Preserve the original audit record and other clients' histories.
Concurrent reversals of the same edit can apply its inverse only once.
A denied, expired or conflicting attempt leaves the target, revision
and both history chains intact.
[Reading history](agent-discovery.md#committed-edit-lookup) or
replaying a comparison never submits either operation.

## Debug CLI boundary

The debug CLI uses the same discovery, snapshots, subscriptions, revisions,
and retry rules. It additionally requests named development capabilities, for
example `debug.pause`, `debug.step`, `debug.dump`, and
`debug.override.teleport`. An override must identify its target/object,
preconditions, reason, and trace ID; it is recorded as an event and replay
input. It may bypass a gameplay rule, but never type validation, object
identity validity, memory safety, or transaction atomicity. Production builds
must reject the operation even when sent as a raw JSON-RPC method.

### Pause and Step

Apply the [agreed pause rule](../../decisions-made/engine-control.md#pausing-a-live-world)
at a scheduler barrier. `debug.pause` reports the reached tick and phase
after the current batch is complete. Until Step or Resume, freeze the
simulation clock, tick and input consumption cursor. Continue inspection,
[explicit world edits](#moving-a-paused-door) at maintenance barriers and
editor presentation. Each edit still needs its own authorization.

An authorized live queue request only appends [future input](../simulation/input.md#paused-input).
It cannot advance the world. A successful `debug.step` runs one normal fixed tick,
consumes its due input exactly once, emits the usual events and leaves
the world paused. Report the reached tick and phase. Record the control
transitions separately from content edits. Apply the [retry rules](#mutations-and-retries)
to pause, queue and Step so a lost reply cannot repeat an effect.
On [failure](../runtime/step-recovery.md#fail-after-work-starts) distinguish
the attempted tick from the last confirmed observation. Remain paused.
Report whether a fresh attempt, recovery or restart is required.

Live pause, input queueing, Step and Resume require development authority.
Inspection and ordinary world edits retain their own permissions. The
[isolated test clock](verification-design.md#run-model) is available through
the regular CLI without control of a live session.

The service exposes a versioned verification catalog alongside the operation catalog, including typed headless run, input/clock control, checkpoint restore, replay and capture operations. External results are recorded or explicitly declared unsupported, with consumed tick and payload hash. It names available headless/replay/capture contract IDs, required
capabilities, artifact schemas, and the engine/content revisions under test.
Verification operations return that catalog version and never infer a replay
guarantee from a fixed timestep alone.

### Release rejection

**Proposed fixture for [SES-DEBUG-011](../../../PROGRESS/matrix.md#cap-session--typed-authority-transactions-permissions-undo-and-observation) and [AG-DEBUG-001](agent-debug.md#contract-ids-and-reuse).**
Use isolated idle targets and a working authenticated connection in each
build. First prove a named override and a [one-shot fault](agent-debug.md#disposable-test-setup)
work with development authority and leave distinct trace records. With only
ordinary authority on that build require `capability.denied`.

On the production backend, verify ordinary reads work and discovery
omits Debug. Send each request **directly over JSON-RPC**, with a request ID
and fresh target preconditions. Require explicit rejection before dispatch.
Malformed input, stale state, timeouts and a missing CLI command prove nothing.
Compare before/after snapshots, revisions, live clock and observation, product
digests, pending jobs and transaction cursor. Require no committed event or
intervention. Run the matching valid operation next to expose a latent fault.
Keep rejection diagnostics separate from application state. At M3 use a
production-configured backend build. At M7 repeat against the exact
[release package](../delivery/distribution.md#release-closure) for a profile
that ships the backend. A game without a control endpoint needs package
exclusion evidence and cannot stand in for this RPC fixture.

## Evidence and tradeoffs

| Evidence | What it supports | Limit / implication |
| --- | --- | --- |
| JSON-RPC 2.0 specification ([link](https://www.jsonrpc.org/specification)) | Standard request, response and error messages and transport independence | It does not specify discovery, streams, revisioning, authorization, or idempotency; Ichor must define those. |
| OpenRPC specification ([link](https://spec.open-rpc.org/)) | A machine-readable method catalog suitable for docs and generated clients | Schema does not capture all stateful effects or compatibility policy; add Ichor metadata and contract tests. |
| Bevy Remote documentation ([link](https://docs.rs/bevy_remote/latest/bevy_remote/)) | Prior art for `rpc.discover`, reflected typed world queries/mutation, custom methods, and transport separation | ECS reflection is not a project/session transaction or concurrency design; do not expose arbitrary component mutation as the authoring API. |
| Ichor control research and shared-session question | Establishes backend authority, stable IDs, stale-write conflict, reconnect/resnapshot, headless workflow, and dev-only gating | See [integration runs](../../../PROGRESS/work.md) for the local subset. Transport, device and performance claims need profile evidence. |

Tradeoff summary: generated typed definitions reduce GUI/CLI drift but add a
codegen/build step; runtime discovery enables plugins but makes offline
compatibility harder; target-level conflicts are simple and predictable while
field-level merging reduces contention but needs merge laws; event retention
is fast for reconnects but requires bounded storage and a snapshot fallback;
compensating undo preserves auditability but can conflict instead of magically
restoring an old view.

Network verification was unavailable while writing this document (the linked
specification pages returned no HTTP response from the workspace), so the
source claims above should be rechecked during the design review. No Blood
reflection, threading, serialization, or transport behavior is assumed here.

## Testable contract IDs

These IDs are proposed acceptance tests for any implementation. They are
protocol tests, not a promise that the current repository already passes them.

Use the [scene-edit pilot](scene-edit-verification.md) for the specified
subset. Check the same symbolic histories against real callers. Preserve
loss, restart, redaction and retry cases even if an in-memory model agrees.
For overlapping calls, record actual invocation and response intervals,
client order and unresolved outcomes. Check a project as a single history
when its revision couples writes. Reconcile uncertain outcomes through
the authoritative service even if a legal serial ordering exists.

| ID | Contract |
| --- | --- |
| `SES-DISC-001` | `control.discover` returns valid schemas, operation versions, effects, target, errors, retry policy, and capabilities; a shipping build omits debug handlers. |
| `SES-TYPE-002` | Valid parameters produce a typed result; malformed parameters and unknown object/path return stable structured errors without state change. |
| `SES-READ-003` | `session.snapshot` is internally consistent and reports one revision/watermark; `state.get` reports object/field revisions. |
| `SES-EVENT-004` | Two accepted transactions produce strictly increasing target revisions and ordered stream sequences; duplicate delivery does not duplicate applied state, and tick/phase metadata does not substitute for revision. |
| `SES-CONFLICT-005` | Submit two strict writes to the same field at revision N. Exactly one commits at N+1. Require `conflict.stale_revision` and current revision for the other. Check the changed paths for a fully authorized caller with retained history. Repeat with a restricted projection and verify no hidden path or value leaks. |
| `SES-OBS-017` | A world edit carrying an old observation sequence/tick/phase is rejected at the scheduler barrier after simulation changes, even when the target revision is unchanged; a matching observation commits once. |
| `SES-RETRY-006` | Lose the reply after commit and [resume the writer](client-authority.md#writers-and-retries). Retry with the [original binding](#mutations-and-retries). Require one effect and return the same transaction only to an authorized caller. After backend restart, recover a retained persisted project outcome by stable project identity even after event cursor expiry. A retry against the previous volatile session returns `session.restarted` without execution. Join or reject in-flight duplicates, reject changed payloads, and return `outcome.unknown` for expired or unavailable keys without executing. |
| `SES-RESUME-007` | A reconnecting client resumes from a retained cursor; an expired cursor receives `cursor.expired` and must snapshot before resubscribing. |
| `SES-SCOPE-008` | A project request cannot implicitly edit a session or world. [Move the paused door](#moving-a-paused-door) and require an unchanged project revision, level digest and project history. Reopen the saved level in a fresh world and require the original position. Promotion requires a separate explicit, validated operation. Every session reports and pins its catalog/content revision. |
| `SES-UNDO-009` | [Resume a writer and undo](client-authority.md#writers-and-retries) the caller's last eligible edit and separately [select an agent edit](#reversing-an-agent-edit) with explicit authority. Require the prior value, one new attributed revision/event and untouched unrelated edits. Race two authorized reversals of one edit and require one effect. Deny a read-only or partially permitted reversal. Reject an expired inverse or changed dependency (`conflict.undo` for an intervening write) without effects. |
| `SES-UNDO-REF-018` | Undo of delete/create/rename with changed object generation or incoming/outgoing reference graph returns `conflict.undo` and never redirects a reference to a recreated object. |
| `SES-REDO-010` | After each SES-UNDO-009 success, Redo by the client who undid the edit restores the committed value with one new revision and event. Retry the same request without repeating effects. Revoked authority, conflicting writes or a fresh edit clearing that client's chain prevent Redo. Check both clients' history and unchanged state on rejection. |
| `SES-DEBUG-011` | Run the [release rejection fixture](#release-rejection). A named development intervention succeeds with a trace only under its capability. The equivalent raw request in production fails without changing state or arming a later effect. |
| `SES-CONVERGE-012` | GUI and CLI observing the same authorized projection converge to its latest revision after accepted edits, conflict recovery, reconnect and redacted events. Mark unreadable changes invalidated or unknown. For the [paused door](agent-debug.md#paused-door-check), require the inspector and live viewport to show the new world position at the same tick before Step. |
| `SES-CATALOG-013` | Generated OpenRPC, CLI help and client types match the exported catalog. Verify the [world form of edit.apply](#moving-a-paused-door) is discoverable for authorized callers and validates against the schema. Reject a missing live observation or project-only authority. CI detects an incompatible schema change without a version bump. [Change extension units](client-authority.md#writers-and-retries) and distinguish a new stale write from receipt recovery. |
| `SES-CHECKPOINT-014` | An observation snapshot cannot be mistaken for a restore checkpoint; restoring a compatible checkpoint emits a new event/revision and rejects mismatched content/build/schema references. |
| `SES-DEBUG-015` | With development authority run the [paused door check](agent-debug.md#paused-door-check). At a barrier pause, queue and retry. Require one pending input, unchanged clock, tick and consumption cursor through inspection and the world edit. A successful Step consumes the due input once, advances exactly one fixed tick, reports the reached phase and leaves the world paused even on retry. On [failure](../runtime/step-recovery.md) verify the committed state and input cursor, retry and recovery status. Repeat each privileged live control with ordinary authority and valid preconditions on an idle target. Require `capability.denied` with unchanged pause state, clock, tick, input queue, cursor and revision. Keep isolated runner steps available without Debug. |
| `SES-VERIFY-016` | Discovery exposes a versioned verification catalog with contract IDs, artifact schemas, capabilities, and the pinned engine/content revisions. |
| `SES-ATOMIC-019` | Inject validation, derived-product preparation, and precommit event-publication failures in one target; no state, revision, published products or event changes are observable. For persisted targets inject process loss at each persistence boundary; recover either entirely old state/outcome or entirely committed state, revision, event and durable outcome; retry of the latter cannot duplicate. Include the [local bsqlite checks](#project-storage). |
| `SES-PREVIEW-020` | Change the project revision or content generation after preview and before export; a historical pinned export may proceed only with stale provenance labels, while a current-input export rejects with `stale_preview` and never silently refreshes or emits a mixed-generation artifact. |
| `SES-CURSOR-021` | A mutation result contains stream generation and sequence. Stall one preview subscriber while a fast peer receives edit, undo and redo. Require identical ordered transaction IDs and audit results even across [summarized previews](../../research/engine-protocol/delivery.md). Resume from the retained cursor, inject duplicate deliveries and verify each subsequent transaction affects the projection once. Cursor expiry follows SES-RESUME-007. Restoring a checkpoint requires a new observation epoch and cursor. |
| `SES-REDACT-022` | For a visible transaction with hidden fields, check projection-tagged redaction, invalidation and authorized resnapshot without false convergence. For [hidden occurrences](client-authority.md#when-the-occurrence-itself-is-private), compare all available channels with and without the hidden change, including after revocation. |
| `SES-PREVIEW-023` | At M3 run the [headless workspace case](../presentation/presets/inspection.md#workspace-selection). Check stale rejection, restart and isolation from other profiles, project history and shipping settings. At M6 run the [editor and CLI round trip](../presentation/presets/inspection.md#workspace-restart-and-one-off-final). A one-off Final must leave the saved Fast Preview revision intact on success, refusal and cancellation. |
| `SES-PREVIEW-024` | [Accept or discard a played edit](playable-previews.md#finish-the-trial). Discard and late completion leave no project write. Reject changed candidate bytes, stale base or generation, a [superseded binding](point-and-tell.md#floor-to-railing) and revoked authority without a write. Race two accept keys, interrupt either side of commit and retry after restart. Require one attributed transaction, revision and undoable diff matching the reviewed edit, with no trial state. Race accept against discard, revocation and expiry. Require one terminal outcome each time. |

## Unresolved choices

1. **Local transport:** embedded calls, stdio subprocess, or local socket;
   choose per target after Blood process/worker and browser-host evidence. A
   local socket must bind only to an engine-owned endpoint, use an unguessable
   per-session capability/token with restrictive OS permissions, expose the
   owning process/session identity, and be removed or invalidated on shutdown.
   It must not bind a broad interface or treat “local” as authorization.
2. **Contract source and versioning:** authored IDL plus generated OpenRPC is
   recommended, but the exact IDL/codegen tool and major/minor compatibility
   policy remain open.
3. **Event retention:** define a byte/time bound, idempotency-entry retention,
   and whether observation snapshots/checkpoints are served by the same service
   or an external artifact store. Change and observation cursors are distinct (see [verification](verification-design.md)); cursor generation and content revision must
   be included in expiry diagnostics.
4. **Merge granularity:** start with target-level optimistic conflicts; decide
   which field-level merge operations are safe after nested serialization and
   reference semantics are proven.
5. **Undo persistence and authorization:** decide who can grant reversal rights,
   whether they cover departed authors, how long inverses survive and
   whether project undo survives process restart.
6. **Remote exposure:** local endpoint possession plus the per-session
   capability/token is required even for local transport; any remote transport
   additionally needs authentication, authorization, encryption, and an
   explicit exposure policy.
7. **Replay guarantee:** measure same-build/platform determinism before making
   cross-platform replay a contract; debug override traces must include the
   schema/build/content versions, exact checkpoint identity, and external
   results they depend on. Distinguish an observation snapshot from a
   checkpoint intended to restore execution.

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
