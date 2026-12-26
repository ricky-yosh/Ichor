# Shared edits and private trials

[Source audit](README.md) · [Selection](start.md#pick-and-inspect) · [Replay](play.md) · [Creator checks](../../../PROGRESS/creator-workflows.md)

## One project writer

The [CLI](../../../engine/cli/main.blood) and [editor worker](../../../editor/rpc.blood)
use the same [local transport](../../../engine/ipc/transport.blood).
[`serve`](../../../backend/session.blood) holds the database lock. Discovery
uses the authenticated grant. For ordinary operations
[`authorize`](../../../engine/catalog/registry.blood) checks availability
and access. Handlers check request data and current scope. Filtering a menu
cannot enforce permission.

For Inspector edits [`Session.plan`](../../../editor/client.blood) sends
`author.batch.plan`. `Session.planned` compares the reply with the draft
and prepares `author.batch.apply` for review. [`State.write`](../../../engine/scene/transaction.blood)
checks writer, scope, revision, content, commands and the plan digest.
`State.publish` prepares the replacement with event and receipt.
[`Session.publish`](../../../backend/project.blood) persists the project.
An uncertain save ends service processing with `outcome.unknown`.

## Conflict and undo

The [current Inspector](../../../editor/panels.blood) shows committed
values, draft base revision and a generic revision-change warning. Any
project revision can trigger it. Compare [UX-081](../../../PROGRESS/matrix.md#design-ux-081)
with [UX-073](../../../PROGRESS/matrix.md#design-ux-073) and
[UX-091](../../../PROGRESS/matrix.md#design-ux-091). Neither a dirty badge
nor `Rebase` establishes actor-attributed, same-field comparison. Require
a real supported field for the [race](../../architecture/tooling/workspace-witnesses.md#select-pin-and-resolve).
[`draft_for`](../../../editor/rpc.blood) carries the full Position vector.
Vary one component and verify the others. The depicted Mass control is a study.

[46](../../../PROGRESS/matrix.md#design-46) · [47](../../../PROGRESS/matrix.md#design-47) · [GUI-EVENT-006](../../../PROGRESS/matrix.md#gui-event-006)

- **Rejected as stale** · Show committed and draft values. Discard keeps
  the saved value. [`Editor.rebase`](../../../editor/actions.blood) keeps
  typed input only for matching identity, generation and content. Require a
  new review. The [GUI-CMD-002 race](../../../editor/rpc_tests.blood)
  serializes requests in process. Repeat with a separate CLI writer,
  restricted changed paths and a lost reply.
- **Reply lost** · Reconnect and use `Session.recover`. Read
  [`transaction.get`](../../../engine/scene/read.blood) with the original
  key for a project edit. Content and build operations have separate
  receipt routes. Where no receipt is available inspect the affected
  service. Dismissal establishes no outcome. Check [lost acknowledgement
  and continued typing](../../../editor/client_tests.blood) against an
  independent CLI snapshot. The [scene pilot](../../../PROGRESS/work.md#scene-edit-pilot)
  excludes restricted projections and power loss. Its [process adapter](../../../verification/process_tests.blood)
  and finite model check CLI outcomes independently of Rune.
- **Committed** · Select a transaction in Agent Activity.
  [`Editor.reverse_target`](../../../editor/transient.blood) resolves the
  original ID. Review writer and paths. The service checks reversal
  permission, retention and [later dependencies](../../../engine/scene/undo.blood).
  Compare [`scene undo and redo preserve unrelated fields and append attributed events`](../../../engine/scene/undo_tests.blood)
  with [focus after cancellation](../../../editor/navigation_tests.blood).
  Recheck [Undo](../../../PROGRESS/matrix.md#ses-undo-009) and
  [Redo](../../../PROGRESS/matrix.md#ses-redo-010) after another edit.
  Arbitrary property rollback remains open.

## Point and correct

[41](../../../PROGRESS/matrix.md#design-41) · [54](../../../PROGRESS/matrix.md#design-54) · [AG-EDIT-006](../../../PROGRESS/matrix.md#ag-edit-006) · [GUI-UX-009](../../../PROGRESS/matrix.md#gui-ux-009)

[`Editor.point`](../../../editor/actions.blood) checks a visible instance
against the current frame or selects a [recorded occurrence](../../../editor/recording.blood).
The [service](../../../engine/point/reference.blood) resolves placement or
run, tick, phase, domain, emitter and ordinal. **Review task** submits
`point.grant` after confirmation with trial and commit
[off by default](../../../engine/point/grant.blood). **Agent brief** only
[copies reviewed text](../../../editor/brief.blood).

`point.correct` replaces the binding and retains the instruction.
Compare the recipient's `point.inspect` with the new version. For new
effects [`authorize_at`](../../../engine/point/dispatch.blood) checks the
configured delegate, task, expiry, revocation, version, scope, action and
explicit target. Replay references cannot authorize scene edits. Exercise
[`point test_two_clients_race_at_the_same_revision`](../../../integration/point_tests.blood)
and [private replay correction](../../../integration/recordings_tests.blood).
Repeat the [floor to railing correction](../../architecture/tooling/point-and-tell.md#floor-to-railing)
after camera motion and microphone denial. [Speech packaging](../../../PROGRESS/work.md#desktop-packaging-and-launcher)
leaves device consent and typed recovery to verify.

## Follow edits without taking focus

[42](../../../PROGRESS/matrix.md#design-42) · [43](../../../PROGRESS/matrix.md#design-43) · [48](../../../PROGRESS/matrix.md#design-48) · [S07](../../../PROGRESS/matrix.md#design-s07)

[`Projection.receive`](../../../editor/projection.blood) validates whole
`session.subscribe` deliveries and retains up to 256 entries. Movement
feedback takes the first qualifying change and can merge successive moves.
It cannot represent every changed field. [`feedback_visible`](../../../editor/panels.blood)
scans all active groups, while `status` can draw a cue in each root.
Check a second window and an unrelated selection for a missing or
duplicated offscreen signal. **Pause following** suppresses
cues while Activity continues. [`Layout`](../../../editor/layout.blood)
defaults `follow` to false. [`Editor.follow`](../../../editor/editor.blood)
also checks Quiet. A single saved flag cannot express the proposed scoped
opt-in or establish [safe restart and result review](../../architecture/tooling/canvas-contract-map.md#job-results-without-interruption). `Snapshot.valid` requires a full project
projection. Partial-authority presentation still needs work. [`Session.transactions`](../../../editor/recovery.blood)
suppresses replay cues during recovery. A redacted project delivery
triggers `Session.revoke`, clearing protected state. Removing a grant
file can instead cause a transport disconnect. `Session.lost` marks the
projection stale. Check these paths separately. There is no general grant
editor.

Extend [the cursor and malformed-tail cases](../../../editor/projection_tests.blood)
with the [burst fixture](../../architecture/tooling/canvas-contract-map.md#character-comparison-fixture).
Type during visible and hidden edits. Compare focus, selection, draft,
camera, evictions and terminal job history after reconnect. Revoke access
with a late reply pending and check [GUI-EVENT-008](../../../PROGRESS/matrix.md#gui-event-008).

## Try before accepting

[44](../../../PROGRESS/matrix.md#design-44) · [45](../../../PROGRESS/matrix.md#design-45) · [GUI-UX-010](../../../PROGRESS/matrix.md#gui-ux-010)

From a reviewed batch choose **Review doorway trial** for geometry or
**Check game build** for [paired play](../../../editor/trial_game.blood).
`preview.start_game` needs the trusted owner with edit and build rights,
an [unmodified supported template](../../../engine/preview/README.md#game-mode)
already active in Build and play (Empty 2D, Empty 3D, 2D dungeon or 3D
arena) and a player with a Transform on both sides. Built-in systems step
both scenes with one input. The [backend](../../../backend/session.blood)
rechecks the active build. A source change blocks subsequent steps,
rendering and acceptance of an open game trial under
[`game_status`](../../../engine/preview/game.blood). Discard stays available. A stale game tick requires refresh. **Leave locally** restores the
draft without closing the server trial. Discard ends the pair.

Within a trial only [`preview.accept`](../../../engine/preview/dispatch.blood)
can publish the reviewed edit. Check trial ownership, current rights,
build, digest and scene before acceptance. Compare [the lost reply and
Undo case](../../../integration/preview_tests.blood) with
[`GUI-UX-010 Pair one trial tick and drop a late frame after permission loss`](../../../editor/trial_tests.blood).
[Historical fixture limits](../../../PROGRESS/work.md#private-trials-and-victory-events)
leave admission refusal and return to the previous view to capture. Watch
from a second client through discard and acceptance. Expect one authored
transaction and no trial saves or progress in the live world.
