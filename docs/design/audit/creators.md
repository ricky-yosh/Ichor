# Music and gameplay authoring

[Source audit](README.md) · [Assets](assets.md) · [Build and play](play.md) · [Recorded moments](collaboration.md#point-and-correct)

## Revise a phrase and hear it in play

[33](../../../PROGRESS/matrix.md#design-33) · [34](../../../PROGRESS/matrix.md#design-34) · [GUI-UX-011](../../../PROGRESS/matrix.md#gui-ux-011)

**Music** offers [note buttons and a list](../../../editor/music_panel.blood).
Select a note to change its length, pitch, velocity, position or waveform.
[`Music.edit`](../../../editor/music.blood) retains one previous draft.
The [approved workflow](../../decisions-made/music-authoring.md) leaves
the arrangement view and piano roll open.

Track these values separately in [`Editor.music_request`](../../../editor/music_rpc.blood)
and an authorized [CLI session](../../../engine/cli/main.blood).

- **Editable source** · `audio.save` checks the new cue's rights information.
  Reopen with `audio.read` and review `audio.edit` against the saved revision.
  [`Music.reconcile`](../../../editor/music_refresh.blood) offers explicit
  reapplication or confirmed discard after another writer saves.
- **Published cue** · [`audio.cook`](../../../engine/audio/service.blood)
  publishes a product. `audio.audition` yields a job. `Music.report` checks
  the cue, product, generation and job. Verify the current `artifact.get`
  bytes before listening. A local [draft audition](../../../editor/listen.blood)
  cannot demonstrate publication.
- **Event and game** · `audio.bind` changes the saved selection.
  `audio.activate` updates the active binding. Editing and binding require
  edit access. Cooking, published audition and activation require build
  access. [`audio.link`](../../../engine/audio/link.blood) checks content
  and binding revisions and stages the cue and event together. Publish
  that content separately for [the game](assets.md#import-publish-and-assign).

**Try another ending** · Use **Read binding** and **Review private save**.
`audio.draft.trial` ([`trial_verified`](../../../engine/audio/trial.blood)) requires edit and
build access. For a [60 Hz scene victory](../../../engine/audio/README.md#try-a-victory-from-build-and-play)
select the exact verified event. Reject damage on the same tick. Discard
or review `audio.draft.accept`. [`accept_draft` and `reverse`](../../../engine/audio/transactions.blood)
cover the alternate source and one event's selection. Their Undo and Redo
are distinct from local draft Undo.

Compare [`audio test_authored_victory_trial`](../../../integration/audio_draft_tests.blood)
with [`audio test_music_edit_and_per_level_adoption`](../../../integration/audio_music_tests.blood).
Interrupt a cook, deliver the old render late and compare the saved and
active selections in both levels. [Earlier offscreen checks](../../../PROGRESS/work.md#music-and-offscreen-editor-checks)
compared WAV bytes. [Listening in the running game](../../../PROGRESS/creator-workflows.md#music-authoring),
Stop, mute, interruption and device recovery still need separate checks.

## Prepare a take and layer it

[30](../../../PROGRESS/matrix.md#design-30) · [31](../../../PROGRESS/matrix.md#design-31) · [SOUND-005](../../../PROGRESS/matrix.md#sound-005)

From a saved cue, **Original takes** offers a local mono 48 kHz PCM16 WAV
or a sweep. [`take_fits` and `Editor.review_take`](../../../editor/music_take_rpc.blood)
bound the encoded request and separate `audio.prepare` from `audio.adopt`
or `audio.cancel`. Verify candidate identity, frames and digest against
the local preview. [Layer controls](../../../editor/music_layers.blood)
edit offset, trim, fades and gain with private solo and loop playback.
Race a gain change with a second writer and a late audition using
[the Music tests](../../../editor/music_tests.blood). Compare surface
choices with [installed footstep history](../../../integration/footsteps_tests.blood).

These paths leave waveform selection, envelope editing,
[32 mixer routing](../../../PROGRESS/matrix.md#design-32) and
[35 spatial handles](../../../PROGRESS/matrix.md#design-35) open.

## Write game rules and edit data

[36](../../../PROGRESS/matrix.md#design-36) · [39](../../../PROGRESS/matrix.md#design-39) · [40](../../../PROGRESS/matrix.md#design-40)

Edit `src/game.blood` externally. In a trusted **Build and play** session,
[`Editor.build_project`](../../../editor/builds.blood) compares disk changes,
reviews adoption and builds a candidate. Activation uses restart.
[State-preserving reload](../../../PROGRESS/matrix.md#e2e-code-003) remains pending.

**Inspector** exposes [Actor fields](../../../editor/actor.blood) and
[versioned custom components](../../../editor/component_data.blood) through
the scene review path. For Scene@2, [`tick_package_until`](../../../engine/gamecode/bridge.blood)
checks the system response. [`reduce_bound`](../../../engine/gamecode/runtime.blood)
checks proposed effects. Compare [`workflow test_typed_scene_components`](../../../integration/workflow_authoring_tests.blood)
with [undeclared write refusals](../../../engine/gamecode/runtime_tests.blood).
Recheck [registration failure](../../../PROGRESS/matrix.md#svc-script-001)
and unchanged saved values after a private run. No dedicated script,
item table or visual behavior editor follows from those paths.

## Exercise game controls

[37](../../../PROGRESS/matrix.md#design-37) · [38](../../../PROGRESS/matrix.md#design-38)

**Change keys for this run** routes [`ProjectRun.configure`](../../../editor/game_view.blood)
to [`rebind_game_key`](../../../engine/input/keys.blood). Rewind preserves
shortcuts. Closing the run drops them. Separately,
[`player.start`, `player.step`, `player.inspect` and `player.replay`](../../../engine/input/session.blood)
exercise a virtual inventory and terminal scoped to writer and profile.
Repeat [`input test_private_inventory_and_terminal`](../../../integration/input_tests.blood)
through [focus loss and a held press](../../architecture/presentation/ui.md#one-press-one-intended-action).
Check real controllers and visible hit areas independently. A layout
designer and persistent gamepad mapping remain studies.
