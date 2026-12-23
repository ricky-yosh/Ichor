# Try a different ending for one level

Use a profile with both edit and build access. A private draft belongs to
the writer and profile that saved it. Keep its draft ID to reopen it later.
The editor clears local music when the authenticated tool catalog changes.
Older private drafts without a recorded profile cannot be reopened.

1. In **Music**, open the published cue and choose **Read binding** for
   `level.one.complete` (roguelike) or `level.two.complete` (shooter).
   If the cue has no binding yet, review and submit one. The shared
   `victory` binding applies when a level has no specific selection.
2. Under **New ending**, enter a new cue ID. Change the last notes or
   layer gains and submit **Review private save**. The original cue,
   the saved event selection and the running game still use their old pins.
3. In **Play**, leave the clock paused and complete the level. Return to
   **Music** after the winning move, or choose **Inspect latest events**
   and select the victory in **Recorded events**. A verified replay for
   this project revision works too.
4. On macOS choose **Listen at Play victory** or **Listen at recording
   victory**. The editor plays just the proposed ending cue. Each listen
   checks the original gameplay event and current audio permissions.
   Replaying the level renews an expired recording reference.
5. **Review discard and restore original** deletes the private copy and
   reloads the original cue. If you edited the score again after saving,
   **Review deleting private copy** keeps those unsaved edits instead.
   **Review save and select** creates the editable alternate cue and
   selects it for this event in one undoable change. You can submit this
   change directly without listening first. Review publication, activation
   and the content link separately when ready.

## Use the CLI

Call `audio.draft.trial` with the draft ID, expected draft revision and
source hash returned by `audio.draft.save`. Supply the project's ID,
revision and content generation, plus the exact gameplay occurrence.
Use the service's `run_id`, the winning event's `tick`, `phase` and
`emitter`, `domain` set to `gameplay` and the event's `sequence` as
`ordinal`. The server checks the occurrence against the authenticated
run. A tick alone cannot distinguish simultaneous events.

The reply includes `wav_base64` (mono PCM16 at 48 kHz), its SHA-256
`audio_hash` and the routed `intent`. The file begins at the event.
`intent.start` gives its absolute sample position in the recording.
The trial creates no job, published product or permanent playback binding.
See the [CLI example](../../tests/audio/check.py) for the exact request
and checks for a discarded draft and expired recording.
