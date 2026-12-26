# Canvas events and contextual panel projections

**Status: proposed design contract.** This document specifies how the GUI
canvas, inspectors, activity history, and contextual panels consume the typed
engine events defined by the [shared session protocol](session-design.md). It
does not add a second authority, event transport, mutation protocol, or
animation clock. The engine remains authoritative. Rebuild a committed
projection from a snapshot. Protect [local
drafts and focus](canvas-experience.md#inspect-edit-and-recover) independently.
A stale, incomplete or disconnected panel cannot change authoritative state.

The design applies to editor canvases and developer tooling. Player-facing UI
may reuse the event envelope and projection machinery, but its privacy,
accessibility, and presentation policy must be declared separately.

## Invariants

1. **Events are facts; panel effects are interpretation.** A committed typed
   transaction or observation event is the input. Opening a panel, flashing a
   row, showing a toast, and appending history are local derived effects.
2. **No GUI-owned authority.** A projection never writes authoritative state
   directly. Mutations go through the typed operation catalog with expected
   revision/observation and idempotency rules. A local optimistic marker is
   not a committed value.
3. **Streams and clocks remain separate.** Transaction, observation, and
   lifecycle streams have distinct cursors and retention. Their sequence,
   target revision, and observation tick are not interchangeable. Presentation time can
   interpolate a visual cue, but cannot move authoritative state backwards or
   forwards.
4. **Authorization is part of the projection identity.** A redacted event is
   not a partial value. Unknown, inaccessible, invalidated, and unchanged are
   distinct states.
5. **Coalescing is bounded and typed.** Only superseded transient preview
   observations can be summarized in delivery. Keep transactions, job
   events, errors, redactions, conflicts and lifecycle transitions exact.
   Combining local repaints after reduction is independent of delivery.
6. **Disconnect is visible.** A disconnected panel may retain its last known
   snapshot as stale, but must not imply currentness. Reconnect uses cursor
   resume or snapshot recovery from the session protocol.
7. **Authorization is epoch-bound.** A projection authorization is valid only
   for its declared authorization epoch. Revocation purges queued and cached
   sensitive values before the panel can receive further delivery.

These rules implement the GUI side of `SES-EVENT-004`, `SES-RESUME-007`,
`SES-CONVERGE-012`, `SES-REDACT-022`, `SES-ATOMIC-019`, `SES-CURSOR-021`, and
`SVC-ANIM-002`; they do not replace those tests.

## Event envelope and domains

All subscriptions consume a versioned envelope. The envelope is transport
neutral and may be delivered as a JSON-RPC notification or an equivalent local
stream.

```json
{
  "kind": "state.changed",
  "schema": "ichor.event/1",
  "event_id": "evt-203",
  "stream": {"kind": "transaction", "generation": "g7", "sequence": 184},
  "target": {"kind": "world", "id": "w4", "revision": 42,
              "session_incarnation": "sess-9", "world_incarnation": "w4"},
  "observation": {"epoch": "e4", "sequence": 991, "tick": 90,
                   "phase": "maintenance", "safe_point_id": "sp-7"},
  "transaction_id": "tx-203",
  "trace_id": "trace-88",
  "origin": {"client": "cli-2", "operation": "edit.apply"},
  "projection": {"id": "world.inspect/v3", "authorization": "az-14",
                 "authorization_epoch": "auth-22"},
  "delivery":{"loss_policy":"retain","mode":"exact","coalescing_key":null},
  "changes": [{"object_id": "live:w4:e17:g2", "path": "transform.position",
               "kind": "set", "value": [8,0,0]}]
}
```

Every envelope must carry `event_id`, schema/version, domain `kind`, stream
kind/generation/sequence, complete target identity (including applicable
session/world incarnation), projection ID and authorization epoch, and either
the transaction or observation watermark required by that domain, plus delivery metadata (mode/loss policy/coalescing key; null key for retain). Missing
mandatory fields are a typed invalid-event error, never an event to be
partially rendered. `stream.kind` is one of `transaction`, `observation`, or
`lifecycle`; each has its own cursor and retention/expiry diagnostics.

`kind` identifies a semantic domain, not a widget command. Recommended domains
are:

| Domain | Authority and default handling |
| --- | --- |
| `state.changed` | Committed transaction; apply once in stream order and check target-revision continuity. |
| `observation.changed` | Safe-point simulation observation; update runtime read models, never project-edit history. Only superseded preview samples qualify for a declared summary. |
| `job.progress` / `job.terminal` | Apply each emitted job fact. Repaint a progress bar once after a burst. Retain terminal outcomes and artifact provenance. |
| `diagnostic.emitted` | Typed warning/error/capability result; retain ordering and severity. Never merge away a denial, conflict, or atomic-failure diagnostic. |
| `session.lifecycle` | Connect, disconnect, resume, cursor-expired, snapshot-required, reset, and generation changes. Never coalesce across lifecycle boundaries. |
| `ui.semantic` | Focus, activation, visibility, input-device, and accessibility events from the UI service. State changes remain typed facts; visual emphasis is policy. |

The producer declares semantic kind (the sole domain discriminator), delivery.coalescing_key, delivery.loss_policy (retain, latest, or sample), delivery.mode, target/projection, and authorization. The transaction stream carries accepted transactions; observation stream carries safe-point observations; lifecycle/control stream carries jobs, diagnostics, lifecycle and authorized semantic service updates. Stream kinds have independent cursor domains, not global sequence order. For events which depend on state, require the named target revision/observation watermark to be available before rendering; never promote an older dependent observation over a newer committed target. Personal GUI focus/selection events are local and not engine-stream authoritative facts. A
consumer may request a narrower field set and bounded rate, but cannot change
`retain` to `latest` for a non-coalescible event. `latest` delivery must state
which summary reducer is used; it must not imply a numeric maximum/minimum or
endpoint unless that reducer is explicitly declared. A loss or sampling
summary carries a positive count and inclusive covered cursor range
(`delivery.covered_range.first_sequence`, `last_sequence`, and `count`),
where the envelope sequence equals the last sequence and count equals
`last_sequence - first_sequence + 1`. Exact delivery has no covered range and
covers only its own sequence. The authoritative producer may summarize only a
contiguous run of eligible events in one stream kind/generation, semantic
domain, target, projection, authorization epoch and coalescing key. It must
not cover intervening retained events, redactions, conflicts, errors, terminal
jobs or lifecycle boundaries. The consumer can request exact retained events
when required; if unavailable, use snapshot recovery.

## Reactive projection pipeline

Each open panel owns a projection instance:

```text
transaction / observation / lifecycle cursors
  -> envelope validation + authorization check
  -> ordered reducer (transaction/observation/lifecycle domains)
  -> projection state (immutable snapshot + pending local intents)
  -> panel selector (context, filters, permissions, density)
  -> activity/history reducer
  -> visual policy (focus, toast, pulse, motion budget)
  -> render frame
```

The reducer stores one last-applied cursor per stream kind, target revisions,
observation watermarks, and projection authorization epoch. Applying an event
twice is a no-op only when its event_id, complete stream identity, target and authorized canonical payload digest match. Conflicting event IDs sharing a cursor are also a duplicate mismatch.
If the same event ID arrives with different payload, target, stream, or
authorization, reject it with `event.duplicate_mismatch` and enter
`needs_snapshot`; never silently deduplicate by ID alone. An uncovered gap, wrong
generation, target-revision discontinuity, invalid schema, or authorization
mismatch also transitions the projection to `needs_snapshot`; it does not
guess intermediate values.

For a summary, validate its schema, authorized identity, declared reducer,
loss policy, count, and range before applying anything. With last-applied
sequence `N`, accept a new summary only if its first sequence is `N + 1`
and its last sequence equals the envelope sequence. Apply the declared
summary reducer once, record the range and count, and atomically advance
only that stream's cursor to the last sequence along with its applicable
watermark. This does not claim the omitted samples were individually
rendered or recoverable. An identical replay of an already-applied summary
is a no-op only under the duplicate identity/digest rule (the range and
count are part of that digest). An uncovered gap, overlapping or malformed
range, conflicting replay or non-coalescible summary is rejected without
cursor/state advancement and enters `needs_snapshot` for that stream.
Resume from the last applied cursor must supply exact events or a valid
summary beginning strictly above that cursor; it must not silently trim an
overlapping summary.

Snapshot catch-up is an atomic protocol: request a snapshot with the three
cursor watermarks (or the expired cursor diagnostics), receive a consistent authorized state plus replacement watermarks for each stream and a resume token or retained catch-up window. Swap the projection, discard buffered events at/below each watermark and resume/catch up all events above it (including those arriving during the swap). If retention expires during handoff, repeat snapshot recovery; never claim live until the barrier and catch-up succeed. Retention expiry is per stream, not inferred from a
different stream's cursor.

Panel selectors are pure functions of projection state and context. A context
contains target, object/asset selection, panel kind, workspace/document, and
user display preferences. The selector may return `unknown` or `stale` rows.
It must not fall back to a similarly named object, a default value, or another
world when identity is absent.

Conceptually, the reducer accepts `(projection_state, event)` and returns a
new state: an already-applied cursor is a no-op; a gap, mismatch, or invalid
event returns `needs_snapshot`; otherwise the domain reducer applies the
typed event. This is deliberately pseudocode, not a GUI implementation or a
prescribed language/data model. Reducers have no widget side effects.

Renderers subscribe to projection changes, not directly to the transport.
This prevents a panel from acting on an event before revision, redaction, and
ordering checks complete. A transport callback must not mutate a widget or
trigger an authoritative animation.

## Contextual panel activation

An edit uses [commit feedback](#showing-an-accepted-edit) only. A human
opening a tool through [command search](canvas-experience.md#command-bar-verbs-not-conversation)
can deliberately reveal and focus an existing compatible view. Neither an
external instruction to “show” a panel nor a CLI transaction substitutes
for that action. The [per-job reveal alternative](../../research/editor-panels.md#edits-and-explicit-requests)
remains open for non-edit results. See the current
[presentation policies](#activity-history-and-distraction-policy).

Panel activation is a GUI-local request derived from a typed event and current
context. It is not an engine event and must not be replayed as a mutation.
Backend events contain no authoritative panel command or agent-supplied
`panel_hint`; the GUI derives activation from its local context and policy.
Activation has a stable `activation_id`, source event cursor, target identity,
activation schema/version, and reason. The panel manager deduplicates the same
versioned activation and can reject it when the context is stale, the
authorization epoch changed, or the user has disabled that category. An
unknown activation schema is ignored with a diagnostic, never interpreted as
a widget command.

```json
{
  "activation_id": "act-271",
  "activation_schema": "canvas.activation/1",
  "panel": "inspector",
  "context": {"target": "world:w4", "object_id": "live:w4:e17:g2"},
  "source": {"stream": {"kind": "transaction", "generation": "g7", "sequence": 184},
             "kind": "state.changed", "reason": "committed-object-change"},
  "mode": "update-visible-only",
  "freshness": {"revision": 42, "projection": "world.inspect/v3"}
}
```

Activation policy:

- Explicit user selection wins over an inferred activation and cancels its
  pending focus request.
- The proposed **Quiet Canvas** layout leaves the contextual region
  empty and never displaces personal panels. For edits use the
  [comparison rule](#showing-an-accepted-edit). Other qualifying activity,
  such as a build, may reveal a contextual panel under Follow. Explicit
  selection can open a tool according to the user's focus preference.
- A panel may open or focus only if the object identity and authorized
  projection are present. An event affecting an unreadable object produces a
  redacted history entry, not an inspector for an inferred object.
- Deduplicate local reveal requests for the same context after applying
  each event. Keep its latest source cursor and every committed Activity
  entry under [bounded retention](#activity-history-and-distraction-policy).
  A conflict, denial, error, disconnect,
  or terminal job event is retained separately and may open a diagnostics
  panel only when that policy is enabled.
- Activation does not imply selection mutation in the world. Selection is a
  GUI-local context; if it must be shared, it uses a separate typed semantic
  UI operation with its own authorization and revision rules.
- Resolve only within the authorized [workspace context](canvas-layout.md#reactive-panels-and-focus).
  Even an eligible job reveal cannot steal input, move a camera, expose a
  covered pane, change a toolbar context or switch workspaces. A hidden
  view can update without becoming visible. On deletion clear its invalid
  selection. Never follow a reused ID or name into a new generation.
- If the source event becomes stale before opening, show the panel as stale
  and request a read/snapshot; never animate a value as current.

## Coalescing, concurrency, and disconnect

Coalescing occurs per `(domain, target, projection, coalescing_key)` and only
between reducer safe points. A `latest` transient preview can replace queued
intermediate samples, but the reducer advances the observation watermark and
records the sample count. A visual pulse can collapse to one pulse with a
count badge; activity history still records the declared summary. State
transactions are coalesced for repaint efficiency only after each transaction
has been applied to the projection and target-revision checks have passed.

Concurrent events are ordered by stream sequence. Client-originated pending
intents are keyed by idempotency key and shown as `pending`; an accepted event
reconciles only the matching transaction ID or idempotency-key binding. An
external CLI edit never reconciles an unrelated GUI intent merely because the
same field or value appears. A stale conflict removes only the pending intent
and records the structured conflict; it must not optimistically
overwrite the newer projection. A lost response leaves the intent pending
until retry/query reconciliation, never until an arbitrary timeout that marks
it accepted.

On disconnect, freeze the last authorized projection and mark every affected
panel `disconnected` (or `stale` if the user explicitly chooses read-only
view). Preserve the last cursor and pending intents. On reconnect, resume from
that cursor; on `cursor.expired` or generation mismatch, show a snapshot
barrier, replace the projection atomically, then re-evaluate panel context.
Queued local writes must obey the session retry/idempotency contract; the GUI
must not replay them merely because a panel reopened.

## Redaction and unauthorized changes

Only apply this behavior to a caller [allowed to know a change occurred](client-authority.md#when-the-occurrence-itself-is-private).
Otherwise omit the activity item, counts and notification altogether.

The event's projection authorization and redaction metadata are mandatory for
panel consumption. A redacted change may expose object identity only if the
caller is authorized to know that identity; otherwise the panel receives an
opaque affected-count/category. It may show “content changed” or
“permission required,” but never a previous value, guessed value, or default.

When a visible projection receives a redacted event, mark the affected fields
`invalidated`, append a redacted activity item, and request an authorized
snapshot. Until that snapshot succeeds, selectors return `unknown`; the GUI
must not claim convergence, animate a delta, or offer an edit based on the
old value. If authorization is revoked, clear sensitive cached values from
the projection and renderer resources according to the retention policy, purge
queued deliveries and pending panel activations bound to the old authorization
epoch, and reject late events from that epoch. A new authorization epoch must
establish a fresh snapshot watermark before values become visible again.

## Authoritative values versus visual feedback

The visual layer has three categories:

1. **Authoritative rendering:** a value taken from the current authorized
   projection and labelled by its revision/observation watermark.
2. **Transient feedback:** pulse, highlight, spinner, toast, progress ring,
   and focus transition. These can animate locally and may be interrupted.
3. **Speculative/pending feedback:** a labelled intent marker distinct from the
   committed comparison. It must never be presented as committed state and must disappear on
   rejection, disconnect expiry, or redaction.

An event may trigger a pulse around an object, but animation samples only
visual feedback state. It must not interpolate an authoritative transform
between revisions, replay a deleted object, or apply a late observation over a
newer transaction. On snapshot replacement, world reset, rewind, device-loss
recovery, redaction, or projection invalidation, cancel/reset presentation
history. External effects (audio, network sends, gameplay callbacks) are not
reissued by repaint or reconnect.

Animation and physics handoff remains owned by the service contract:
exactly one declared authority writes a transform during a phase; the panel
can display the published value or a diagnostic, but cannot become the writer.

## Showing an accepted edit

The agent submits a typed CLI/RPC operation. Only after the GUI applies a
fresh authorized commit does the GUI decide how to emphasize it. Update the
committed projection and record one Activity entry per transaction even
when Follow is off. Pending work gets a pending marker, rejection a diagnostic.
Neither creates a committed comparison. No edit opens a panel, switches tools,
scrolls, changes selection, moves a camera or takes focus automatically.

With Follow **off or paused**, a visible value updates in place and
an offscreen edit remains inspectable. A pinned Activity panel stays live
under its filter. Neither case draws attention or opens a panel. Pinning
never turns Follow on.

With Follow **enabled**, suppose Mira moves from X = 2 to X = 8.

| Visible in this workspace | Feedback |
| --- | --- |
| Destination in the viewport | Briefly animate an outline at 8 on the first compatible frame. Fade a faint noninteractive ghost at 2, clipped to the view. |
| X field | Pulse only X with `2 → 8`. Preserve draft 5, caret, selection and base revision. Show committed 8 alongside and require conflict review before resubmission. |
| Both | Apply both local cues for the same transaction. |
| Neither | Use a quiet indicator in reserved space in the top command bar, even on another page. Never open a preview, edge card or window. |

For that last case, an already open, pinned [Agent Activity](canvas-experience.md#agent-activity)
panel may also show a tiny read-only delta in the matching visible row.
Honor the live filter. If there is no reserved room, omit the delta. Keep
row heights, scroll anchor, panel geometry, search text, caret and input
composition intact. Never auto-scroll to a match or cover the active editor.

Use only the previous continuous authorized projection or retained detail
bound to the original revisions. Never infer a before value from a draft,
current reread or simulation sample. Check [frame provenance](frontend-integration.md)
against the current destination frame, target and surface lease. Both poses
need the same object identity, compatible geometry, content generation,
coordinate space and units, projected through one current camera and view.
Require a current frame for the accepted live revision and matching view,
camera and projection. Suppress ghosts for deleted or recreated targets.
Label stale output and suppress incompatible ghosts. Use authorized text
instead, or mark details unavailable. A late frame cannot revive an expired
or superseded cue.

### Explicit inspection

**Show in Scene / Show on Map** reuses the compatible canonical view for the target
in the requested workspace or opens it once if closed. Repeated requests reuse it. Keep its camera
fixed and use text when the move is outside the view. Reauthorize the row
and label replay **historical** with its original revisions. On a compatible
current frame draw the retained origin ghost and destination marker as
overlays, even if Mira is now at 10. Keep the current object at 10. Apply
the same compatibility and text fallback rules as for live feedback.
Expired detail cannot be reconstructed from the current object. If only
the authorized summary remains, mark the comparison unavailable. Remove
expired details from open inspections too.

If supported, only a human request opens a detached, read-only inspection
of one change. Dismissing it leaves Activity and the scene intact. It is
transient, with no automatic layout pin or editable viewport. Creating a
[duplicate view](canvas-layout.md#docking-tabbing-floating-and-pinning)
is a separate advanced layout command where supported. Replay never
repurposes a duplicate or changes its camera or overlays.

All comparisons are scoped design previews. Exclude overlays from picking,
serialization and game captures. Never interpolate authoritative transforms,
spawn entities, step simulation, play animation or emit gameplay effects.
Simulation alone creates no cue. Replay sends no edit. Ordinary Undo
targets the caller's work. [Explicitly reversing an agent edit](session-design.md#reversing-an-agent-edit)
requires separate authorization. Redo stays with the caller who undid it.

### Timing and recovery

For the fixture, fade emphasis about two seconds after the last eligible
edit on the presentation clock. Merge consecutive changes to the same
scoped property from first origin to latest destination only for display.
Apply and record every commit first. Update the cue without restarting its
pulse. Never merge across gaps, permission changes or unrelated human edits.
Clear live cues on reset or disconnect. Resume quietly to the live watermark.
Only subsequent fresh commits qualify. Purge revoked detail everywhere,
including detached views and accessibility output. Recheck scope on restore.

Reduced motion uses immediate static outlines and accessible text without
pulses or fades. Compare opt-in Follow with automatic
Follow after explicit connection. Duration and burst window remain open.
Neither preference permits automatic offscreen windows.

## Activity history and distraction policy

Activity history is a projection of accepted events and selected diagnostics,
not a second event log. Each entry stores event cursor, target/revision or
observation watermark, actor/client, operation, trace/transaction ID when
available, severity, authorization class, summary, and a detail reference.
Retention is bounded and may summarize coalesced observations; within the
retention window it must retain transaction boundaries, conflicts, denials,
redactions, lifecycle barriers, and terminal job outcomes, even when
non-coalescible events force eviction of older coalescible detail. On eviction (including all-noncoalescible bursts), record an explicit local history.evicted barrier with covered cursor range and a resync/detail reference if retained; otherwise mark details unavailable;
never imply that bounded history is complete. History entries link to a
snapshot/detail request rather than embedding unauthorized or unbounded
payloads.

Keep attention policy independent of [Focus mode](canvas-experience.md#accessibility-and-reduced-distraction),
the Quiet Canvas layout and reduced motion. The `quiet` policy below is a
feedback choice. No mode implicitly enables Follow or camera tracking.
Every policy preserves [personal views](canvas-layout.md) and focus.

| Policy | Default behavior |
| --- | --- |
| `quiet` | Suppress automatic emphasis. Keep state and Activity live in every layout. |
| `normal` | Focus on explicit selection, update committed values and show bounded toasts for actionable errors. Contextual auto-reveal remains off unless Follow is enabled. |
| `follow` | Use the [edit comparison rule](#showing-an-accepted-edit) for commits and bounded contextual reveals for other qualifying events. Pausing Follow suppresses auto-open and leaves a badge. |
| `attention` | If explicitly enabled, surface diagnostics for conflicts, denials and job failures without taking focus or displacing a view. |
| `replay` | Deterministic, timestamped feedback for verification capture; no wall-clock animation or random jitter. |

Proposed starting presentation budget (not measured product guarantees): at most 2 automatic panel reveals per rolling 5 seconds in each workspace, at most 3 concurrently auto-revealed panels workspace-wide, at most 1 pulse per panel per 500 ms, and at most 1 noncritical toast per 5 seconds. Merge overflow into an activity badge and offer explicit expansion; always preserve required history/provenance and existing user views. Reuse a matching open panel rather than opening another. If no eligible space exists, do not resize or displace personal panels. Edit cues consume no panel reveals. Dismiss transient job panels only after their job/transaction group settles and an idle grace period (illustrative 5 s); hold while focused, hovered, edited, pinned or containing unresolved actionable error. Pausing Follow cancels pending reveals; resume starts from the current watermark, not a burst of missed presentations. Motion duration hypothesis 120–200 ms for the pulse itself, with no forced camera movement; reduced motion replaces travel with immediate semantic state and non-motion cues.

Rate-limit pulses/toasts by category and context. Do not flash on every
coalesced observation or steal keyboard focus from text entry. Reduced-motion
settings disable motion while preserving a semantic state change (badge,
outline, or accessible announcement). Accessibility announcements use the
same authorized summary and do not expose redacted details.

## Examples

### Accepted CLI edit observed by GUI

For the [paused door](session-design.md#moving-a-paused-door), the editor
receives `state.changed` for `tx-203` at world revision 42. Update the
inspector and show X = 8 on the next compatible world frame at tick 90.
Extract the edited pose without blending back to the previous position
or waiting for Step. Record one live Activity entry and leave project
history untouched. Follow controls [emphasis](#showing-an-accepted-edit).

Ignore duplicate notifications. Only a matching
transaction or idempotency binding can settle a pending intent. Another
client's edit at revision 43 cannot settle an unrelated GUI request or
replay the first pulse as an authoritative value.

### Lost response then conflict

The GUI submits an idempotent edit and loses the response. It shows `pending`
and queries the transaction/cursor. If the event is found, it reconciles by
transaction ID. If the current revision advanced and the service returns
`conflict.stale_revision`, it removes the pending marker, keeps the newer
value, and offers a deliberate reread/resubmit. It never displays the
optimistic value as committed between those outcomes.

### Redacted concurrent edit

An observer can see that an object changed but not its private field. The GUI
adds “private field changed” with the event cursor, marks the field unknown,
and requests its authorized snapshot. No pulse showing the old-to-new delta,
value interpolation, or edit affordance based on the old value is allowed.

### Cursor expiry while a panel is open

The service reports `cursor.expired`. All affected panels show a snapshot
barrier and stale badge. Once a consistent snapshot arrives, panels replace
their read model atomically and rerun context selection. A deleted object held
by a pinned context remains as a stale, read-only placeholder with its original
identity and last authorized provenance; it is not silently replaced by a
recreated object. A user can explicitly clear the pin. A recreated object with
a new generation is not treated as the same selection.

## Contract checks

The [matrix](../../../PROGRESS/matrix.md) lists these proposed checks.
Reuse the session, ECS and service fixtures. Require [registered evidence](../../../PROGRESS/evidence.md)
before claiming any result.

| ID | Contract |
| --- | --- |
| `GUI-EVENT-001` | Feed duplicate, reordered, and gapped events on each distinct transaction/observation/lifecycle stream; the reducer applies each event once, rejects uncovered gaps with per-stream `needs_snapshot`, and never substitutes tick/phase for revision. |
| `GUI-EVENT-002` | Verify required envelope fields, complete target/incarnation identity, stream kind/generation, schema, projection, authorization epoch, and delivery policy; a wrong-target/generation/projection event is rejected without changing panel state. |
| `GUI-EVENT-003` | Request snapshot catch-up after a per-stream gap/expiry and assert an atomic replacement with all stream watermarks; resume delivers neither duplicates nor skipped post-watermark events. |
| `GUI-EVENT-004` | Deliver the same event ID with altered payload/target/authorization and require `event.duplicate_mismatch`, snapshot recovery, and no partial application. |
| `GUI-EVENT-005` | Apply `latest` only to transient previews. Reject summaries of retained observations, edits, undo, redo or job facts. Combine only repaints for job progress and committed bursts after exact application. Delivery bounds hold, declared count/range summaries are exact, and no extrema/endpoint is inferred without a registered reducer. Starting at cursor N, accept an authorized summary covering N+1..N+3 with count 3, advance only that stream to N+3, accept exact N+4, and replay the identical summary without changing state/cursor. Separately reject a summary starting beyond N+1, overlapping the cursor, with wrong count/end/generation/authorization, or covering a retained terminal/error/lifecycle event: no partial application or advancement, and per-stream snapshot recovery. Verify retained transactions and terminal outcomes still apply exactly once. |
| `GUI-EVENT-006` | Race a local pending edit with an accepted remote edit, stale conflict, lost response, and idempotent retry; GUI never labels an unresolved intent authoritative and reconciles exactly once by transaction/key. Compare [same-field and unrelated edits](workspace-witnesses.md#select-pin-and-resolve) in pinned and unpinned views. |
| `GUI-EVENT-007` | Disconnect during events and reconnect with retained per-stream cursors; panel resumes exactly once. Expire one cursor and require an atomic snapshot barrier before returning to `live`. |
| `GUI-EVENT-008` | Deliver a projection-tagged redacted change and revoke permission; values become invalidated/unknown, sensitive cache and queued old-epoch deliveries/activations are purged, and no fabricated convergence or delta animation occurs. |
| `GUI-EVENT-009` | Emit versioned contextual activations, an explicit user selection, object deletion, and recreated generation; unknown versions are diagnosed, inferred activation is deduped, explicit context wins, and the recreated identity is never focused as the deleted one. Check [clear, unpin and late picks](workspace-witnesses.md#select-pin-and-resolve). |
| `GUI-EVENT-010` | Inject 100 accepted edits, 1,000 supersedable preview observations and 5 terminal outcomes in 10 s at a fixed declared presentation clock. Assert the registered reveal/concurrent-panel/pulse/toast bounds, no personal geometry or focus displacement, and exact authoritative final projection/terminal history. Repeat with Follow paused, resumed, quiet/distraction mode, and reduced-motion; no queued reveal storm or large motion. Replay feedback is deterministic under its declared clock. Run the [character comparison fixture](canvas-contract-map.md#character-comparison-fixture) for burst, lifetime and recovery assertions. |
| `GUI-EVENT-011` | Compare activity history with the source event streams under coalescing and bounded retention; retain boundaries, conflicts, denials, redactions, lifecycle barriers, and terminal outcomes while excluding unauthorized payloads and emitting eviction/resync barriers. |
| `GUI-EVENT-012` | Replace a projection on snapshot, world reset, rewind, device loss, and animation/physics handoff; presentation history resets without moving authoritative state or reissuing external effects. |
| `GUI-EVENT-013` | Attempt panel-driven direct state mutation and stale optimistic commit; only typed catalog operations can change authority, with expected revision/observation and idempotency enforced. |
| `GUI-EVENT-014` | Run identical events through GUI and headless projection consumers; authorized values, unknown/redacted states, per-stream cursors, and terminal diagnostics converge to the same snapshot, independent of widget timing. |

## Open decisions

- Exact event schema/code-generation source and whether local subscriptions
  use JSON-RPC notifications or a separate equivalent stream.
- Retention budgets for activity summaries, redacted metadata, and renderer
  caches, including secure eviction requirements.
- The initial panel catalog and which non-edit events can activate panels
  under each product mode.
- Accessibility platform mappings for semantic focus and announcements,
  after the input/UI service contract is measured.
- Whether deterministic replay captures visual policy decisions or only the
  semantic event/projection trace; either choice must be explicit in the
  verification manifest.
