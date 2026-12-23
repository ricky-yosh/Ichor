# Creator workflows and acceptance

All three [product decisions](decisions.md#approved-decisions) are approved.
The sections below describe source paths in the [implementation ledger](implementation.md)
and list the hands-on checks still to perform. Links to tests identify
what they exercise. The [work log](work.md) records actual runs and limits.
An open acceptance item can cover a feature already available in the beta.

## Point & Tell

[D-POINT-TELL](../docs/decisions-made/point-and-tell.md) · [Reference and scope](../docs/architecture/tooling/point-and-tell.md)

### Implemented path

Choose a visible object in **Scene** or open a successful `game.run`
result. Use **Review replay** and **Inspect recorded events** to select
an emitter and occurrence. Type the instruction or use [on-device dictation](../tools/speech/README.md).
Review the transcript before adding it to the field. Choose **Review task**,
confirm the target and recipient, then submit. **Correct target** changes
the binding while keeping the instruction. Granting a task leaves the
project unchanged.

- **M3.** [AG-EDIT-006](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  has [CLI and RPC cases](../tests/point/check.py) for corrections racing
  a write, receipt recovery and recipient access.
- **M5.** [Replay checks](../engine/point/replay_tests.blood) distinguish
  occurrences at the same tick. See [VER-REPLAY-001/005](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  for the replay requirements. [Trial checks](../tests/preview/check.py)
  reject acceptance after the reference changes.
- **M6.** [GUI-UX-009](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has [editor checks](../editor/speech_tests.blood) for explicit transcript use,
  denied access, cancellation and a changed selection.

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

Review a proposed movement in the inspector. Choose **Review as playable trial**
when available. The [trial panel](../editor/trial_panel.blood) shows **Current**
and **Proposed** at the same tick. Move through the doorway, collect the
pickup and try Save and Load. **Discard trial** returns to the draft.
**Review acceptance** prepares the original edit for explicit submission.
Only the accepted edit enters project history. Ordinary authorized writes
remain available through the CLI.

- **M3–M4.** [The plan](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  identifies the base revision, candidate edit and content generation.
- **M5.** [VER-RUN-004](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  covers the isolated doorway and its blocked writes.
  [SES-PREVIEW-024](../docs/architecture/tooling/session-design.md#testable-contract-ids)
  has [two-client cases](../tests/preview/check.py) for stale inputs,
  discard, revocation, interruption and a lost acceptance reply.
- **M6.** [GUI-UX-010](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has [paired image checks](../editor/trial_tests.blood) for tick identity
  and a late frame after access loss.

### Deferred manual acceptance

- [ ] Watch the live project from a second client while playing both sides.
  Discard, then repeat and accept. Inspect the single edit in Activity,
  then use Undo and Redo. Verify the trial's pickup and save stay private.
- [ ] Check focus, layout, camera, selection and draft after leaving a
  trial. Interrupt play and check that the editor recovers or refuses a
  stale request without accepting it.

## Music authoring

[D-MUSIC-AUTHORING](../docs/decisions-made/music-authoring.md) · [Composition and handoff](../docs/architecture/tooling/music-authoring.md)

### Implemented path

Open **Music**, enter notes, then choose **Listen to private draft**.
Save the source, publish the cue and bind it to a game event.
To change one ending, enter a new cue ID and choose **Review private save**.
Choose **Review save and select**, then submit the new source and selection
together. Publish and activate the new cue separately. The previous revision
can keep playing until activation. The [gain controls](../editor/music_panel.blood)
show saved and draft values side by side when another writer edits a layer.

- **M4.** [E2E-ASSET-003](../docs/architecture/delivery/asset-workflow.md#editable-game-music)
  has [CLI cases](../tests/audio/check.py) for reopening and revising a
  phrase, limiting the change to one level, and undoing or redoing the
  selection. [SOUND-005](../editor/music_tests.blood) covers conflicting
  gain edits and late renders.
- **M5.** [E2E-RUN-007](../docs/architecture/simulation/integration-workflow.md#missing-end-to-end-checks)
  has a [published ending and replay case](../tests/playback/check.py).
  A private [draft audition](../engine/audio/drafts.blood) renders the
  cue directly. Triggering that unpublished draft inside the level before
  acceptance remains a separate step in the [combined trial](../docs/architecture/tooling/song-and-level.md).
- **M6–M7.** The optional [editor music scenario](../editor/smoke.py)
  compares private and service WAV bytes. [Package checks](../tests/export/check.py)
  cover linked products, delivery requirements and fallback under
  [EXPORT-001–005](../docs/architecture/delivery/distribution.md#export-contracts).
  The [installed player](../player/README.md#controls-and-sound) starts muted.

### Deferred manual acceptance

- [ ] For [GUI-UX-011](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  reopen the phrase, change its ending and listen on an authorized device.
  Compare the new audition with the completion event in a cold launch
  without authoring tools. Confirm the other level keeps its earlier cue.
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
