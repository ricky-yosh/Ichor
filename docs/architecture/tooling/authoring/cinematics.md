# Cinematic sequencing

[Film time](#film-time-and-game-ticks) · [Dawn arrival](#dawn-arrival) · [Direct the boat shot](#direct-the-boat-shot) · [Checks](#acceptance-checks)

**Approved direction** — Support production cinematic sequencing for games.
The model, editing rules and checks below are proposals. [Design 29](../../../../PROGRESS/matrix.md#design-29)
shows a selected shot, camera view and two audio tracks. It has no dedicated
interaction clip. Its toolbar and artwork impose no further requirements.
Follow the [source fixture](../../../../integration/cinema_tests.blood) and
[Linux observations](../../../../PROGRESS/work.md#linux-dev-continuation).
The running editor and device comparison is open.

## Edit a sequence

Keep a versioned sequence with a stable ID, duration, timebase and ordered
typed tracks. Give each track, shot and clip a persistent ID. Bind a scene
trigger to the sequence and resolve camera and actor IDs within that scene.
Pin each source revision. [Animation](../../presentation/animation.md),
[music](../music-authoring.md) and [sound design](../sound-design/README.md)
own their source material. A sequence owns placement and bindings.

| Track | Placement and editing rules |
| --- | --- |
| Shots | Cover the full sequence once with adjacent hard cuts. Split a shot and bind its right half to another camera. Roll a cut by moving both touching edges together. Removing a shot requires an explicit replacement for its interval. |
| Animation | Bind a clip to one visual pose channel on an actor or camera. Gaps expose its normal pose. Reject overlapping writers for the same channel, including across tracks. |
| Music and Foley | Place independent cues at sample offsets. Allow gaps and mix concurrent tracks. Reject overlaps within a track. A camera cut leaves ongoing cues and poses at their sequence times. |

[Unreal Sequencer](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-camera-cut-track-in-unreal-engine)
defaults to adjacent camera cuts and also supports blends. Start with one
camera per shot to make every boundary unambiguous. Use [Premiere’s rolling edit](https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/perform-rolling-edits.html)
to keep the combined duration fixed. [Unity Timeline](https://docs.unity3d.com/Packages/com.unity.timeline@1.6/manual/clp_position.html)
offers mix, ripple and replace modes. Default to no ripple. An explicit
ripple extends or shortens one shot, shifts later shots and changes the
sequence duration. Preview all linked clips and keys at the same time
delta. Preserve unlinked placements. Reject the entire edit on collision,
missing permission or a link that cannot move exactly.

Follow [OpenTimelineIO’s distinction between placement and source range](https://opentimelineio.readthedocs.io/en/v0.18.1/tutorials/time-ranges.html).
At unit speed a clip covering `[start, end)` samples `sourceIn + t - start`.
Move preserves duration and source range. Trimming the head by `d` advances
both start and sourceIn by `d`. Trimming the tail changes only end.
Split preserves the left ID and assigns a fresh right ID at the matching
source offset. Reject empty, overflowing or out-of-source intervals.

Key a shot camera's local position, orientation and vertical field of
view in degrees. Insert, retime, replace or remove keys by track and ID.
Hold endpoint values inside the shot. Between keys use a hold or a linear
segment with [shortest-arc rotation](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#interpolation-slerp).
Reject duplicate times, invalid orientations and angles outside (0°, 180°).
Keep the editor's free view independent of the bound camera.

Follow the [shared edit and publication rules](README.md). The regular CLI
and Rune discover, inspect, plan and apply the same typed
[JSON-RPC](../../../decisions-made/engine-control.md) operations.
The service checks access and scope on every call, including reads and
preview. Plans return ordered changes with affected IDs, old and new ranges,
bindings, revision and content generation. Validate the whole proposed
timeline against those pins before committing a gesture or CLI batch.
Save the timeline source and scene binding together only within one
[project target](../agent-authoring.md#source-choices-and-product-references).
Across targets, save and publish the sequence first, then replan and review
the binding. Runtime resolves only the separately published product.
Show failed cooks beside the saved revision and active generation.
Keep the local drag, playhead, zoom and free camera private. Escape drops
a draft. Reconcile an uncertain submission by its original key.

## Film time and game ticks

Separate [display rate from tick resolution](https://dev.epicgames.com/documentation/unreal-engine/sequencer-time-refactor-technical-notes?application_version=4.27).
At `p/q` frames per second, frame `f` starts at [rational time](https://developer.apple.com/documentation/professional-video-applications/timing-attributes)
`f × q / p` seconds. On a game clock of `H` ticks per second, explicitly
placing a cut selects `ceil(f × q × H / p)`, the first tick at or after
that boundary. Show rounding before applying. Display tick `t` as frame
`floor(t × p / (H × q))`. Use checked integer arithmetic. Changing the
ruler never rewrites saved ticks or sample positions.

For this fixture’s [non-drop-frame ruler](https://helpx.adobe.com/premiere/desktop/organize-media/apply-labeling/enter-timecode.html)
count 24 labels per nominal second from zero. At 60 Hz, enter `00:00:04:00`
(frame 96). At 24 fps require tick 240. At 24000/1001 fps require 241.
For the latter require frames 95 and 96 at ticks 240 and 241. At 48 kHz
the film boundary is sample 192,192. A cue aligned to the rounded cut
starts at 192,800. Keep the original source rate and time mapping in the
cook recipe. Prepare audio at the declared mix rate before sequencing.
Reject an unsupported rate or drop-frame label explicitly.

## Play and scrub

Match animation to the fixed clock and audio to the mix rate. At cook,
verify bindings, products and rights in one generation. Sorted interval
indexes cost memory but let a seek find clips without replaying the scene.

At a committed gameplay trigger, acquire a playback instance and its
leases. Check every binding before taking the view. Refuse competing
claims on that view or any bound pose channel. Each successful fixed tick
selects the shot and samples active visual channels after simulation,
before extraction. Leave physics, root motion and gameplay events alone.
On a cut, seek or handoff, reset only the affected view’s history and
forbid interpolation across the discontinuity. On stop, completion or
loss of a binding, return control to current gameplay and stop only this
instance’s voices. Report a lost binding with its ID and tick.

For tick `t` from zero, schedule audio in `[s(t), s(t+1))` with
`s(t) = floor(t × mixRate / tickRate)` using checked arithmetic.
Use exact offsets inside buffers as in [Quartz](https://dev.epicgames.com/documentation/unreal-engine/overview-of-quartz-in-unreal-engine?lang=en-US).
Order tied starts by track order then clip ID. Deduplicate starts by
instance, pass, clip and start sample. Keep the pass on retry or resume.
Use a new pass for each loop or fresh audition. Offline replay regenerates
the trace without sending audio to a device. Use a bounded audio queue.
Report overruns and keep the callback free of service calls. Hold
leases through the final render fence and [voice release](../../simulation/audio.md#trace-a-missing-sound).
Pause freezes the cursor and holds the sequence voices. A failed tick
publishes no advance or intent.

Scrub a private preview against a pinned scene snapshot. Use a silent
destination sample like [Godot’s update-only seek](https://docs.godotengine.org/en/stable/classes/class_animationplayer.html).
Cancel prior preview audio. Drop late results by request and revision.
Explicit Play starts active cues at their current source offsets and
schedules future cues once. Loop only in private audition. At the exclusive
end, stop the previous voices, seek to the start and assign a fresh pass
ID. Stop cancels queued audio. Keep the live world and
project history unchanged.

## Dawn arrival

Run `cinema-dawn-v1` in a disposable scene. Bind the arrival event to a
ten-second sequence at 60 Hz and 48 kHz mono PCM16. Use three distinct
views of a lighthouse, rowboat and lantern. Pin the following inputs.

| Track | Initial placement | One reviewed edit |
| --- | --- | --- |
| Shots | Split at ticks 180 and 438 to bind A, B and C in order | Roll A/B to 192 |
| Oar | Ticks `[180,300)` starting at source tick 12. Local x at source tick k is k/8 | Trim six ticks from the head |
| Music | From zero, 480,000 samples of a test tone `M[i] = 16 × (24 − abs(i mod 96 − 48))` | Leave unchanged |
| Foley | Place a 320-sample cue at sample 192,000. Only its first sample is nonzero at +4,096 | Move it 137 samples later |

### Direct the boat shot

In a copy after the reviewed edit, [frame the rowboat through B](https://dev.epicgames.com/documentation/unreal-engine/how-to-animate-cinematic-cameras-in-unreal-engine?lang=en-US)
and key B’s local x at 0 on tick 192 and 4 on 288. Over the same interval
turn from 0° to 30° about local Y and narrow the view from 60° to 40°.
Interpolate linearly and hold to the cut. At 240 require x = 2, turn 15°
and view 50° with the free camera unchanged. Retime the last keys to 240,
check the endpoint there, then Undo. Reject a second x key at 192.

[Trim and fade](https://dev.epicgames.com/documentation/unreal-engine/audio-track?application_version=4.27)
Music at B by advancing its start and sourceIn to sample 153,600.
Apply −6 dB with a linear fade. At offset `i ≥ 0` multiply Music by
`10^(−6/20) × min(i/2400, 1)`. Mix, then round to nearest PCM16.
Expect 0 at 153,600, 96 at 154,800, −184 at 155,999, −192 at 156,000
and 4,232 with Foley at 192,137. Audition `[239,242)` twice. Redeliver
each start intent. Require two identical 2,400-sample passes with Foley
starts only at output offsets 937 and 3,337.

Ripple A six ticks longer with B’s keys, Music and Foley linked. Require
606 ticks, x = 2 at 246 and Foley at 196,937. The unlinked oar stays put.
Deny the Foley move first and check that nothing shifts. Retry with scope,
undo once and compare both audition passes again.

## Acceptance checks

- `CINEMA-001` — M4 backend and regular CLI. Through AUTHOR-001 create
  the fixture and read it back. Publish the initial cut under AUTHOR-002.
  Cancel the proposed edit and verify no change. Apply all three changes
  in one transaction. Require the shared edge at 192, oar `[186,300)` with
  sourceIn 18 and Foley `[192137,192457)`.
  Undo restores all initial ranges. Drop the Redo reply and reconcile by
  key. Close and reopen through a second client. Require one Redo receipt
  and the edited IDs, bindings, ranges and source pins. Separately submit
  a shot gap, duplicate pose writer, invalid source trim and stale revision.
  Try a valid edit with a revoked grant. Require each refusal to name
  its cause and leave state, event cursor and history unchanged.
  Under AUTHOR-002 interrupt the cook, verify the prior publication
  survives, then recook and publish the reopened sequence. Check the
  film-time conversions and linked edits on disposable copies.
- `CINEMA-002` — M5 backend. Trigger the CINEMA-001 product once. Under
  EXE-TIME-001/002 and SVC-ANIM-001/002 require A through 191, B at
  192–437, C at 438–599 and gameplay at 600. At 240 require oar source
  tick 72 and x = 9. Under SVC-AUDIO-002 compare the entire dry mix with
  M plus 4,096 only at sample 192,137. At unity gain expect 4,368 there
  with both 256- and 1,024-sample buffers. Pause at 239, fail a step,
  then step successfully to 240. Require one Foley start. Compare the
  full camera, pose and intent traces for single ticks, bounded catch-up
  and VER-REPLAY-001 replay.
  Scrub 240 → 191 → 240 with zero starts. Play from 240 and compare
  with the dry suffix from sample 192,000. Stop early and despawn B
  mid-shot in separate runs. Check ownership and lease release. Under
  E2E-RUN-005 adopt a new publication at 240. Require the B/C cut at
  438 in flight and at its revised tick 450 on the next trigger.
  Compare the boat shot’s keyed pose, fade and two audition traces.
- `CINEMA-003` — M6 Rune. Use GUI-FOUND-001 to repeat the CINEMA-001
  edits by pointer and keyboard. Compare a running-app screenshot to
  design 29 at tick 240 with B selected, the framed view above the
  ten-second ruler, the playhead at 4 s and aligned Shots, Music and
  Foley rows. Record differences in fixture art and waveforms. Capture
  both sides of each cut. Compare the CINEMA-002 samples and require
  no history reuse across cuts under RENDER-SNAP-002 and RENDER-AA-001.
  Repeat with [unfinished work](README.md#keep-unfinished-work-in-rune) across workspaces.
  Exercise scrub, play, pause, stop, Escape, invalid trim, undo, redo and
  reopen. Deliver the tick 191 preview after 240. Keep B visible and silent.
  During a drag commit a competing CLI roll. Keep the draft and focus,
  reject the stale release, refresh and retry explicitly. Verify the final
  ranges through the CLI. Key B and audition the linked edit in Rune.

At M7 cold-launch the installed game without source, editor or service.
Replay arrival and compare the CINEMA-002 camera, pose and dry mix. Under
EXPORT-001–005 check closure and notices. Omit the Foley product or revoke
its rights and require export refusal without replacing the last package.
Test actual output and loss separately under SVC-AUDIO-001.

Follow [UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance).
Keep backend, CLI, screenshots, transitions and device evidence separate.
For a longer cut concatenate 120 copies with fresh IDs and shifted ranges.
Alternate 100 seeks between tick 191 and the final copy’s tick 240.
Compare each destination with linear playback. Record p95 seek latency,
peak index memory, queue depth and missed deadlines against preregistered
budgets. Device timing remains unqualified.
