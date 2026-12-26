# Creator workflows and acceptance

For terrain, mesh and workspace switching, sprites, texture painting
and cinematics, see the [approved source workflows](../docs/decisions-made/asset-authoring.md).
For the three earlier workflows, follow the [implementation ledger](implementation.md)
for code, named tests and gaps. The [work log](work.md) records actual
runs. An open acceptance item can cover a feature available in the beta.

## Point & Tell

[D-POINT-TELL](../docs/decisions-made/point-and-tell.md) · [Reference and scope](../docs/architecture/tooling/point-and-tell.md) · [Editor coverage](matrix.md#gui-ux-009)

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

**Build and play** starts in manual mode. If the game defines an idle
action, **Run continuously** runs the clock until paused. Opening the
recording controls or reaching tick 1,024 pauses the clock. Choose
**Save recording** before continuing past that tick or closing the run.

Reopen **Saved recordings** with the same writer, profile and build access.
When the original content has expired, review the saved ID before choosing
**Discard unavailable recording**. Removal affects the project copy.
Existing backups stay unchanged.

- **M3.** [AG-EDIT-006](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  has [CLI and RPC cases](../integration/point_tests.blood) for corrections racing
  a write and receipt recovery. [Grant checks](../engine/point/authored_tests.blood)
  bind tasks to one configured recipient profile.
- **M5.** [VER-REPLAY-001/005](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  cover replay integrity. [Authored replay checks](../integration/recordings_tests.blood)
  distinguish a move and pickup on the same tick, recover the reference
  after replay and invalidate it after discard. [Trial checks](../integration/preview_tests.blood)
  reject acceptance after a correction.
- **M6.** [GUI-UX-009](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has checks for [verified events and removal](../editor/run_recordings_tests.blood)
  and [speech](../editor/speech_tests.blood), including denial and cancellation.
  [The process fixture](../integration/point_input_tests.blood) uses memory
  input against an ordinary CLI peer. Keep the [headless observations](work.md#linux-dev-continuation)
  separate from the native interaction checks below.

### Deferred manual acceptance

- [ ] Correct a [floor selection to the railing](../docs/architecture/tooling/point-and-tell.md#floor-to-railing)
  by keyboard and pointer. Move the camera and confirm the editor asks
  for a fresh selection. Pick the intended landing in a replay.
- [ ] Try speech on a supported Mac, then deny microphone access and
  finish by typing. Compare the corrected target with the recipient's
  view. Retain the authorized comparison without raw speech.

## Playable previews

[D-PLAYABLE-PREVIEW](../docs/decisions-made/playable-previews.md) · [Trial lifecycle](../docs/architecture/tooling/playable-previews.md) · [Editor coverage](matrix.md#gui-ux-010)

### Implemented path

Review a proposed edit in the inspector. Choose the comparison that
matches the change.

- **Review doorway trial** compares [static geometry](../engine/preview/README.md#geometry-mode).
  Try changing **Solid** on a box. Actor visibility, shape, scale and
  collision layers matter. A hidden solid can block movement. The player
  moves on a plane in 2D and 3D and checks layer mask 1.
- **Check game build** offers a [paired game trial](../engine/preview/README.md#game-mode)
  to the trusted project owner with edit and build access. First activate
  an unmodified **Empty 2D**, **Empty 3D**, **2D dungeon** or **3D arena**
  template in **Build and play**. Enter the **Player object ID** (usually
  `root`) for an object with a Transform on both sides. Review the named
  trial and submit `preview.start_game`.

Game trials run the matching built-in systems. A paired step reports
[plugin activation and teardown](../engine/preview/README.md#game-mode)
for the two scenes. Modified native projects
are ineligible. Use **Build and play** to run trusted custom code. If the
source changes during a trial, the service blocks further steps, rendering
and acceptance. Discard the trial and review the project again.

In the [trial panel](../editor/trial_panel.blood), **Step and focus both games**
sends one wait step. Use the arrow keys or action buttons to advance
**Current** and **Proposed** together. **Save** and **Load** keep progress
private. Loading restores both game clocks while the trial step increases.
Use **Refresh both** if a step refers to an older state.

**Discard trial** returns to the draft. With discard permission lost,
**Leave locally** restores the draft and leaves the server trial open.
**Review acceptance** prepares the edit for explicit submission. Only the
authored change enters history. Authorized CLI writes can proceed directly.

- **M3–M4.** [The plan](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  identifies the base revision, edit and content generation. Game trials
  also bind the [active build and player](../engine/preview/game.blood).
- **M5.** [VER-RUN-004](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  has [geometry checks](../engine/preview/actors_tests.blood) and a
  [template case](../integration/draft_tests.blood) for the exact source, owner
  and acceptance receipt. [SES-PREVIEW-024](../docs/architecture/tooling/session-design.md#testable-contract-ids)
  has [two-client cases](../integration/preview_tests.blood) for discard, revocation,
  interruption and a lost reply.
- **M6.** [GUI-UX-010](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  has [model checks](../editor/trial_tests.blood) for paired input and a
  late frame after access loss. The [live doorway](../integration/trial_editor_tests.blood)
  compares private saves and the visible project with a CLI peer. The
  [2D build](../integration/game_trial_editor_tests.blood) plays the paired
  interaction before accepting Lamp placement. The doorway case also
  reviews the accepted edit in Activity, cancels, then completes Undo
  and Redo. Both use Rune memory.

### Deferred manual acceptance

- [ ] Watch the live project from a second client while playing both sides.
  Discard, then repeat and accept. Review the original transaction
  in **Agent Activity** before Undo and Redo. Confirm focus returns to
  that transaction after canceling. Check the pickup and save stay private.
- [ ] Check focus, layout, camera, selection and draft after leaving a
  trial. Interrupt play and check that the editor recovers or refuses a
  stale request without accepting it.

## Music authoring

[D-MUSIC-AUTHORING](../docs/decisions-made/music-authoring.md) · [Composition and handoff](../docs/architecture/tooling/music-authoring.md) · [Editor coverage](matrix.md#gui-ux-011)

### Implemented path

Open **Music**, enter notes and choose **Listen to private draft**.
To use an original recording, first save the cue. In **Original takes**
choose a 48 kHz mono PCM16 WAV with a standard 44-byte header, or
generate a sweep. Keep files short. Seven seconds generally leaves room
for metadata in the 1 MiB request. **Prepare local preview** checks
the whole request. Review preparation, then adopt or cancel the take.
Layer it, adjust the fades and gain, then try **Solo draft** or **Loop 4×**.
Use [footsteps](../docs/examples/footsteps.md) to select variations by
surface and choose a fallback for an unmatched step.

Save the source, publish the cue and bind it to a completion event.
For a [private ending trial](../engine/audio/README.md) use a profile
with edit and build access.

1. Choose **Read binding** for `level.one.complete` in the roguelike or
   `level.two.complete` in the shooter. A custom scene game can use
   `victory`. For a scene trial, link the original cue and publish the
   content before building. The scene must run at 60 Hz.
2. Enter a new cue ID, edit the ending and submit **Review private save**.
   The [gain controls](../editor/music_panel.blood) show saved and draft
   values if someone else changes a layer.
3. Select the winning event. In **Play** finish the level or select a
   victory in its recorded events. In **Build and play** [verify the winning
   tick](#point--tell) in the current or saved recording and choose the
   `victory` row. Damage on the same tick cannot substitute for victory.
4. On macOS choose **Listen at Play victory**, **Listen at recording victory**
   or [**Listen at scene victory**](../engine/audio/README.md#try-a-victory-from-build-and-play).
   The service checks the event and renders the proposed cue alone.
   If the live scene advances or closes, verify the tick again from an
   available recording.
5. Choose **Review discard and restore original** to drop the saved trial,
   or **Review save and select** to submit the source and event selection
   together. Listening is optional. Review publication, activation and the
   link to project content separately.

- **M4.** [E2E-ASSET-003](../docs/architecture/delivery/asset-workflow.md#editable-game-music)
  covers [reopening and revising a phrase](../integration/audio_music_tests.blood)
  and [limiting a change to one level, undo and redo](../integration/audio_draft_tests.blood).
- **M5.** [E2E-RUN-007](../docs/architecture/simulation/integration-workflow.md#missing-end-to-end-checks)
  has [live and saved victory cases](../integration/audio_draft_tests.blood) and a
  [published replay case](../integration/audio_music_tests.blood).
- **M6.** [GUI-UX-011](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  covers [the selected scene victory and recording access](../editor/music_trial_tests.blood).
  [Live composition](../integration/music_editor_tests.blood) checks
  the Rune controls against CLI reads, two published endings, resumed
  audio and replay across restarts. It compares offline samples.
  The optional [editor music scenario](../editor/smoke.py) compares private
  and service WAV bytes. [SOUND-005](../editor/music_tests.blood) covers
  conflicting gain edits and late renders.
- **M7.** [EXPORT-001–005](../docs/architecture/delivery/distribution.md#export-contracts)
  covers [linked products, delivery requirements and fallback](../integration/export_release_tests.blood).
  The [installed player](../player/README.md#controls-and-sound) starts muted.
  **Sound on** enables linked music and [overlapping effects](sound-design.md#beta-workflows).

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
- **M7.** Separate the [release package](../docs/architecture/delivery/distribution.md#release-closure)
  from authoring-tool qualification. Report device recovery under
  [QUAL-05–07](../docs/architecture/delivery/qualification-design.md#future-contract-tests)
  for each claimed authoring target.
- **M8.** Record excluded targets and any outstanding
  [contention measurements](../docs/research/streaming/pressure.md#competing-trial)
  and power-loss tests.
