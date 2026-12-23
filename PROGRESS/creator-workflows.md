# Creator workflows and acceptance

All three [product decisions](decisions.md#approved-decisions) are approved.
The sections below describe source paths in the [implementation ledger](implementation.md)
and list the hands-on checks still to perform. Links to tests identify
what they exercise. The [work log](work.md) records actual runs and limits.
An open acceptance item can cover a feature already available in the beta.

## Point & Tell

[D-POINT-TELL](../docs/decisions-made/point-and-tell.md) · [Reference and scope](../docs/architecture/tooling/point-and-tell.md)

### Implemented path

Pick a target in one of three places.

- **Scene.** Select a visible object. Reselect after the camera, view
  or underlying revision changes.
- **Play.** For a successful `game.run`, choose **Review replay** and
  **Inspect recorded events**. Select the emitter and occurrence.
- **Build and play.** Choose **Inspect current recording** for a complete
  Scene v2 run of up to 1,024 ticks, or reopen a [saved recording](../docs/examples/recordings.md).
  With the matching trusted build and content active, choose **Review
  replay for events at tick** for the desired tick. After verification,
  choose **Point at verified events** and select one event.

Type the instruction or use [on-device dictation](../tools/speech/README.md).
Review the transcript before adding it. Choose **Review task**, check the
target and recipient, then submit. **Correct target** updates the binding
and preserves the instruction. Granting a task leaves the project unchanged.

To keep a project recording across a restart, choose **Save recording**
before closing the run. Reopen **Saved recordings** with the same writer,
profile and build access. When the original content has expired, review the
saved ID before choosing **Discard unavailable recording**. Removal affects
the project copy. Existing backups stay unchanged.

- **M3.** [AG-EDIT-006](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  has [CLI and RPC cases](../tests/point/check.py) for corrections racing
  a write and receipt recovery. [Grant checks](../engine/point/authored_tests.blood)
  bind tasks to one configured recipient profile.
- **M5.** [VER-REPLAY-001/005](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  cover replay integrity. [Authored replay checks](../tests/point/authored.py)
  distinguish a move and pickup on the same tick, recover the reference
  after replay and invalidate it after discard. [Trial checks](../tests/preview/check.py)
  reject acceptance after a correction.
- **M6.** [GUI-UX-009](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has checks for [verified events and removal](../editor/run_recordings_tests.blood)
  and [speech](../editor/speech_tests.blood), including denial and cancellation.

### Deferred manual acceptance

- [ ] Correct a [floor selection to the railing](../docs/architecture/tooling/point-and-tell.md#floor-to-railing)
  by keyboard and pointer. Move the camera and confirm the editor asks
  for a fresh selection. Pick the intended landing in a replay.
- [ ] Try speech on a supported Mac, then deny microphone access and
  finish by typing. Compare the corrected target with the recipient's
  view. Retain the authorized comparison without raw speech.

## Playable previews

[D-PLAYABLE-PREVIEW](../docs/decisions-made/playable-previews.md) · [Trial lifecycle](../docs/architecture/tooling/playable-previews.md)

### Implemented path

In the inspector, review a transform or [Actor](../docs/examples/actors.md)
edit. For example, change **Solid** on a visible box. Choose **Review as
playable trial** when available. The [trial panel](../editor/trial_panel.blood)
shows **Current** and **Proposed** at the same tick. Move toward the pickup
in both views and try Save and Load.

[Actor trials](../engine/preview/README.md) use authored visibility, shape,
scale and collision layers. A hidden solid can block movement. The player
moves on the same plane in 2D and 3D and checks layer mask 1. To exercise
game rules that use health or value, use **Build and play**.

**Discard trial** returns to the draft. **Review acceptance** prepares
the original edit for explicit submission. Only the accepted edit enters
project history. Authorized CLI writes can proceed without a trial.

- **M3–M4.** [The plan](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  identifies the base revision, candidate edit and content generation.
- **M5.** [VER-RUN-004](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  covers the isolated doorway and its blocked writes. [Actor checks](../engine/preview/actors_tests.blood)
  compare a hidden solid with a passable ball and reject a stale 3D edit.
  [SES-PREVIEW-024](../docs/architecture/tooling/session-design.md#testable-contract-ids)
  has [two-client cases](../tests/preview/check.py) for stale inputs,
  discard, revocation, interruption and a lost acceptance reply.
- **M6.** [GUI-UX-010](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has [paired image checks](../editor/trial_tests.blood) for tick identity
  and a late frame after access loss.

### Deferred manual acceptance

- [ ] Watch the live project from a second client while playing both sides.
  Discard, then repeat and accept. Review the original transaction
  in **Agent Activity** before Undo and Redo. Confirm focus returns to
  that transaction after canceling. Check the pickup and save stay private.
- [ ] Check focus, layout, camera, selection and draft after leaving a
  trial. Interrupt play and check that the editor recovers or refuses a
  stale request without accepting it.

## Music authoring

[D-MUSIC-AUTHORING](../docs/decisions-made/music-authoring.md) · [Composition and handoff](../docs/architecture/tooling/music-authoring.md)

### Implemented path

Open **Music**, enter notes and choose **Listen to private draft**.
Save the source, publish the cue and bind it to a completion event.
For a [private ending trial](../engine/audio/README.md) use a profile
with edit and build access.

1. Choose **Read binding** for `level.one.complete` in the roguelike or
   `level.two.complete` in the shooter. Enter a new cue ID, edit the ending
   and submit **Review private save**. The [gain controls](../editor/music_panel.blood)
   show saved and draft values if someone else changes a layer.
2. Complete the level in **Play** or select a victory in its recorded
   events. On macOS choose **Listen at Play victory** or **Listen at
   recording victory**. The service checks the exact gameplay event and
   renders just the proposed cue at that tick. It leaves the active
   selection unchanged.
3. Choose **Review discard and restore original** to drop the saved trial,
   or **Review save and select** to submit the source and event selection
   together. Listening is optional. Review publication, activation and the
   link to project content separately. The old cue can keep playing until
   activation.

- **M4.** [E2E-ASSET-003](../docs/architecture/delivery/asset-workflow.md#editable-game-music)
  has [CLI cases](../tests/audio/check.py) for reopening and revising a
  phrase, limiting the change to one level, and undoing or redoing the
  selection. [SOUND-005](../editor/music_tests.blood) covers conflicting
  gain edits and late renders.
- **M5.** [E2E-RUN-007](../docs/architecture/simulation/integration-workflow.md#missing-end-to-end-checks)
  has a [victory trial](../tests/audio/check.py) and a
  [published replay case](../tests/playback/check.py). The [editor checks](../editor/music_tests.blood)
  compare the private WAV with the selected ending and reject playback
  after an event or profile change.
- **M6–M7.** The optional [editor music scenario](../editor/smoke.py)
  compares private and service WAV bytes. [Package checks](../tests/export/check.py)
  cover linked products, delivery requirements and fallback under
  [EXPORT-001–005](../docs/architecture/delivery/distribution.md#export-contracts).
  The [installed player](../player/README.md#controls-and-sound) starts muted.

### Deferred manual acceptance

- [ ] For [GUI-UX-011](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  listen at the winning tick, discard, then repeat and accept. Compare
  the new cue with the completion event in a cold launch without authoring
  tools. Confirm the other level keeps its earlier cue.
- [ ] Interrupt playback and check Stop, Mute and device recovery. Confirm
  an old render cannot replace the current selection, overwrite a draft or
  start playback without a request.

## Evidence gates

Keep automated checks focused on core behavior, data integrity, permissions
and privacy. The deferred checks above require a person or a device.
Formal acceptance also needs scoped [evidence](evidence.md) for the
fixture, build and target.

- **M0.** Track [open choices](../docs/research/creator-workflows.md)
  and applicable [Blood gates](decisions.md#blood-qualification-gates).
  [Profile and release decisions](decisions.md#pending-decisions) remain open.
- **M4–M5.** Retain the [interrupted cook](../docs/architecture/tooling/song-and-level.md#interrupt-the-cook)
  and [matched live control](../docs/architecture/tooling/playable-previews.md#admission-and-isolation)
  as separate integration checks. Compare old and new cue triggers
  across activation while an earlier voice is playing. Record any
  unexercised paths.
- **M7–M8.** Separate the [release package](../docs/architecture/delivery/distribution.md#release-closure)
  from authoring-tool qualification. Report device recovery under
  [QUAL-05–07](../docs/architecture/delivery/qualification-design.md#future-contract-tests)
  and leave outstanding targets, [contention measurements](../docs/research/streaming/pressure.md#competing-trial)
  and power-loss testing explicit.
