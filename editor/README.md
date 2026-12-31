# Ichor editor

The desktop adapter uses Rune, Blood’s native UI. Blood 0.0.26 exposes
the toolkit as `ui` and `ui.app` in `pkg/ui`. It connects to an existing
local Ichor service over the same protected JSON-RPC transport as the CLI.
The editor never reads a project database directly.

For UI work, look up the [design IDs and related checks](../PROGRESS/matrix.md#design-references)
and follow [UI acceptance](../PROGRESS/evidence.md#ui-acceptance) for
comparable captures, state changes and failure tests. The
[source walk](../docs/design/audit/README.md) separates current routes from
the [accepted workspace target](../docs/decisions-made/editor-workspaces.md).

## Run

Build from the workspace root with the pinned toolchain.

```sh
blood build --release ichoreditor.main -o build/ichor-editor
build/ichor-editor --endpoint "$session/a.grant" --project p-demo --scene scene-main
```

Start the editor without arguments to choose **Create from template** or
**Open project**. For a new project, use **Choose parent folder…** and edit
the suggested `My Project` folder name. To open an existing project, use
**Choose project folder…**. You can also type the full path. Review the path
before starting. Choose **Starter** for basic movement, **Empty 2D** or **Empty
3D** for a player in a new scene, **2D dungeon** for a roguelike or
**3D arena** for a shooter. The editor invokes its sibling `ichor` launcher with the same
`new` or `open` operation as the CLI. A new starter allows builds. Opening
an existing project requests code access only after **Trust this project’s
code**. Changing the folder clears that choice. A running session with
code access requires explicit trust or closing it first. Confirm the writer
and code access before opening the scene.

The flags above prefill a session. Use **Check this session** or choose
**Connect to a session** to edit the grant file, project and scene.
Confirm the writer and session. Closing the editor leaves the service
running. The welcome prompt copies text only.

- Click search or use Command-K or Control-K. Search **Split Lens** for a
  scene and inspector, **Agent Activity** to inspect transactions, or a
  method name to open its discovered schema and JSON parameter form.
- Choose **Quiet mode** to hide the grid, live movement cues and agent
  introduction and use instant transitions. Selection outlines, keyboard
  focus, progress, errors and review buttons stay available. Choose it
  again to restore your settings. **Quiet Canvas** is a separate layout.
- **Agent brief** previews plain text for an external agent. Choose
  connection instructions or a first-scene plan. Project, scene and revision
  start excluded. The session ID has its own opt-in. Review the exact text,
  then choose **Copy this text**. A changed target invalidates the preview.
  Copying never connects an agent or grants it access.
- In **Scene**, each grid cell spans one world unit. Select or drag a
  handle to propose a new position. Dragging follows the grid through
  rotated and scaled parents. Review the resulting local position in the
  inspector. Movement markers retain the world positions from both ends
  of the edit. The inspector also supports **New
  child**, which creates an entity and transform in a single transaction.
  Edit the local XYZ position, rotation in degrees or positive scale using
  individual fields or step buttons. **Copy object**, **Change parent**
  and **Delete** each open a draft. Root objects cannot be reparented or deleted.
  **Preview scene and materials** opens the camera in Workspace graphics.
  Pan, zoom and rotate it without writing to the scene.
- In **Inspector**, use **Add custom component** on an object with a
  Transform. Give the type a versioned name such as `Loot@1`. Add
  integer, text, flag or vector fields and enter their constraints and
  initial values. Review the edit before submitting. Use the individual
  field controls to change one value later. [Try the Treasure game](../docs/examples/components.md)
  to read these fields from a Blood system.
- Select an object in the inspector, edit its name or position and review
  the request. For a Position conflict, compare the saved axis with your
  input. **Use saved** withdraws the draft. **Apply mine** asks for a
  new review. Inspect the three values and **Show exact request** before
  applying if you need the payload. While Ichor checks the saved state,
  you can cancel the pending approval. A competing edit needs a fresh
  review. You can also choose a private trial. **Review doorway trial**
  tests movement through scene geometry. **Check game build** reads the
  active build for a trusted project owner with edit and build access.
  Activate an unmodified Empty 2D, Empty 3D, 2D dungeon or 3D arena template
  in **Build and play** first. Enter the player object ID (usually `root`).
  That player needs a Transform in both scenes. Review the named game
  trial, then submit `preview.start_game`. Unsupported builds or edits
  stop here. The trial uses built-in game systems and runs no project code.
- Compare **Current** and **Proposed** in the Inspector. **Step and focus
  both games** starts keyboard input with one wait step. Use WASD, arrows
  or the named action buttons. Each input drives both games together.
  **Save** and **Load** affect this pair only. Loading restores the game
  clocks and HUD while the comparison step keeps increasing. Use
  **Refresh both** after a stale step. **Discard trial** returns to the
  draft even if a tools refresh hid the trial view. If discard permission
  is gone, **Leave locally** restores the draft and leaves the server trial
  open. **Review acceptance** prepares a separate request. Submitting it
  applies only the edit and leaves game progress private. Use **Next** and
  **Previous** to inspect long requests before submitting.
- Open **Assets**, read the content revision and browse a local folder or
  enter a source file path. Choose a PNG or PPM texture, an OBJ mesh,
  or a scene, material, cue or animation JSON source. A `.animation` file
  selects **animation**. Check that the asset ID matches `graph.id` in the
  `ichor.animation/1` file. Use the tick controls in **Workspace graphics**
  to inspect the result. Enter a logical project path, license and attribution, then
  confirm distribution rights. Generated sources also need provenance.
  The review sends only the logical path, bytes and source metadata. The
  encoded request must fit the 1 MiB transport limit. Review the import,
  build and publication separately. Select an object in **Inspector**
  and choose a published asset to draft its reference.
- **Music** opens or creates a cue by ID. Enter license, attribution and
  reviewer details and confirm both rights. Choose a length and waveform,
  then click notes to append them. **Earlier** and **Later** move the
  cursor by one chosen length. Select a note to change it, **Append** to
  resume at the end, or **Undo** to reverse the last draft change. Reopening
  preserves imported takes and layers.
- Under **Original takes**, a saved cue can accept a local WAV or a
  generated sweep. Use a standard 44-byte WAV header with mono PCM16
  at 48 kHz. Short clips of up to seven seconds leave room in the
  1 MiB request for metadata. **Prepare local preview** keeps the file
  path and audio on your computer. **Review private preparation** sends
  the reviewed bytes or recipe. Choose **Review adoption** to keep the
  take or **Review cancellation** to remove the candidate.
- Add a saved take as a layer. **Edit layer** sets the offset, trim and
  fades in sample frames, with 48 frames per millisecond. **Solo draft**
  isolates one layer. **Loop 4×** repeats a layer of up to 15 seconds.
  For different effects on stone and wood, follow the
  [footstep example](../docs/examples/footsteps.md). Review the draft
  to save the arrangement. If someone else changed the cue, **Reapply**
  gives your edits priority in the fields you changed.
- **Listen to private draft** mixes the editable score locally. Saving the
  source, publishing it, rendering a service audition, saving an event
  binding and activating that binding are separate steps. Verify the WAV
  before listening to the published product. When offered, link the
  binding to project content and build that revision in **Assets**.
  Listening uses the macOS `afplay` utility only on request. It reads a
  temporary private WAV and leaves system volume untouched.
- **Play** starts a private roguelike or shooter using a seed. Each input
  advances the current checkpoint by six ticks. Focus **Keyboard controls**
  to use the arrows, A for attack and E for interaction. **Run clock**
  advances between inputs. The service returns and verifies each frame
  against the project revision. On macOS, turn on **Capture game sound**
  before starting to keep up to 30 seconds of generated audio in memory.
  **Listen to game sound** pauses the clock and plays only verified audio.
  No microphone is used. **Stop** clears the audio and leaves the project
  untouched.
- **Build and play** uses a source directory trusted by the local service.
  Use `ichor open DIRECTORY --trust-code` only for code you trust. Read
  source status, compare changes on disk, review adoption if needed,
  build a candidate and review restarting with it. For a module that
  declares a terrain collision importer, use **Inspect collision inputs**
  before building. Compare the source, component and terrain pins.
  **Review restart with candidate** activates the code and collision
  product together. If the source changes, refresh and review again.
  Check an uncertain result before retrying. Choose a scene object
  and review a private run. **Step and focus controls** advances one tick
  with the game's idle action. If the game has no idle action, **Focus
  controls** only sets focus. The default bindings use arrows or WASD to
  move, period to wait and Q to review closing.
  The dungeon and arena use the game's HUD and camera. Turn with Z/C,
  fire with F, interact with E, dash with X, restart with R, jump with J
  and aim with T. Named action buttons reflect project binding overrides.
  **Change keys for this run** lets you select an action, then press a
  letter other than Q, a digit or period. Assigning a used key moves it.
  Arrow keys follow WASD and Space follows period. Rewind keeps the
  shortcuts. Closing the run discards them.

  Scene games start in manual mode. If the game has an idle action,
  **Run continuously** targets its fixed tick rate. Each tick uses the
  next queued press or the game's idle action. The editor waits for the
  current frame between batches of up to four ticks. Missed intervals
  report time the editor could not keep up.

  **Pause clock** stops automatic turns and clears unsent timed presses.
  The run stays open and a submitted batch can finish. Leaving the panel,
  losing focus, changing keys, reviewing a request, opening recording
  controls or a long interruption also pauses the clock. Resume explicitly
  with **Run continuously**. At tick 1,024 the clock pauses so you can
  inspect and save the recording. Continuing manually or automatically
  past that tick clears the full recording for this run. Saved copies stay
  available.

  On macOS, sound starts off. Focus **Build and play**. With the clock
  paused and automatic sound off, **Listen to latest turn** checks and
  plays the last confirmed batch once. **Enable sound for new turns**
  follows future manual turns and continuous play. The service resolves
  published event bindings and rechecks rights for each batch. A new
  audible batch replaces the previous one. A late, stale or damaged
  response stops listening. Stop run sound before auditioning in
  **Music** or listening in **Play**.
  **Stop run sound**, losing focus, reviewing another operation or
  changing the run turns sound off. Rewinding and replaying recordings
  never start playback. Listening uses the local macOS player and a
  temporary WAV. It does not record your microphone or change system
  volume.

  When available, save and rewind a named checkpoint in this private run.
  A labelled transform grid is the fallback when no compatible rendered
  image is available. **Refresh run** rereads the owner's snapshot. Close
  the run to release its progress and capacity.
  **Inspect current recording** shows the ordered inputs for a full run
  through 1,024 ticks. **Save recording** keeps a named copy for this
  owner and profile before you close. Open **Saved recordings** to inspect
  it later. Review replay verification to compare every tick against the
  matching trusted build and engine. The report shows the first difference
  in state or events. Request events for a specific tick, then use
  **Point at verified events** to choose one occurrence for a task or
  correction. **Discard saved recording** permanently removes the
  selected ID after review. Identical names can refer to different IDs.
  If access to the original content has expired, inspect the recording
  to review its saved details and ID. Only the owner can request removal.
  The saved copy is removed from the project. Backups stay unchanged.
- **Package project** requires a trusted project and an export grant.
  Read content, supply the scene license and attribution, then review
  staging, building and publishing content. Compare the code on disk,
  adopt any intended changes, build a release and activate it. Review
  package inputs and publish to the service's configured export directory.
  **Refresh export** checks the release status. **Copy release SHA-256**
  rechecks the published manifest and copies its 64-character hash once.
  A stale or changed release needs a fresh review.
- To install your local release, open **Ichor Player**, choose **Install a
  new game** and paste the hash into **Trusted SHA-256**. In **Ichor**,
  choose **Show export in Finder**. This rechecks the release and selects
  the folder for a project opened through the editor launcher. If you
  connected directly to a service, open the project in Finder and press
  Shift-Command-. to show hidden folders. The usual export location is
  `.ichor/exports/<release SHA-256>` under the project. If you configured
  a custom export root, look for the same hash folder there. Select the
  folder containing `manifest.json`, press Option-Command-C and paste
  into **Exported game folder**. Use a separate, unused **New installation
  folder** outside the export. Choose **Review installation**, then
  **Verify and install**. Starting a game requires a separate review.
  See the [Player guide](../player/README.md) for details.
- Closing the editor leaves the project service running. For unfinished
  work, review what the editor would discard and what stays on the
  service. **Keep editing** returns to your work. When protection is
  available, **Keep drafts privately and close** saves eligible local
  input. Reconnect with the same account and project to review it.
  Choose **Resume** for the indicated editor or **Later**. For Music,
  open the original saved cue first. A checkpoint can keep changed
  notes, tempo and numeric settings on existing layers. Finish any take
  review or structural layer edits before closing. Resume never applies
  changes. Check the original receipt for an uncertain Apply.
  [Recovery and host checks](../docs/architecture/tooling/draft-recovery.md)
  include storage failure and access loss. Desktop protection still
  requires qualification.
- The service owner can choose **End session**. Finish any review,
  wait for pending submissions and resolve unknown outcomes first. Check
  the summary of locally visible drafts, trials, runs and jobs. Other
  clients may have additional work. **End session for everyone** stops
  the service and disconnects them. It never commits a draft. A change
  to the session or reviewed work requires a fresh confirmation.
- Select a visible scene object for **Point & Tell**. Confirm the instance
  and recipient. Reselect after a revision, camera or surface change.
  For a recorded moment open a successful `game.run` result. Use **Review
  replay** to verify the ticks through the service, then **Inspect recorded
  events**. Select an emitter and sequence, enter an instruction and
  recipient, and review the task. Select a different event and choose
  **Correct target** to keep the instruction and replace only the binding.
  A changed target or camera invalidates an open review. If the reply to
  a correction is lost, **Check outcome** reads the current binding
  without resending the correction. Use Page Up and Page Down in the
  focused pane to reach controls below the fold. Tab out of an active
  text field before paging.
  Typing needs no microphone access. **Dictate on this Mac** starts an
  optional on-device take. Stop, review and choose whether to add the
  transcript to the instruction. Escape discards it. See the
  [dictation setup and manual checks](../tools/speech/README.md).
- Choose **Resume following** for temporary edit cues. **Pause following**
  suppresses automatic cues while the project and Activity keep updating.
- Search for **Agent Activity** and type to filter by writer. If that panel
  is in another window, switch to the indicated window. Rune can direct
  keyboard focus within it but cannot bring a desktop window to the front.
  Select a transaction for a temporary detail strip over the workspace.
  Scroll the changes without moving the actions. Review Undo or Redo
  against the original writer, transaction and changed paths. The service
  checks permissions and later edits before applying a reversal.
  Escape, focus moving outside the strip, disconnect, closing the view or
  expiry after two minutes closes it. **Pin as panel** promotes the temporary Activity detail to a separate
  panel. Only the new dock position and panel type survive the session.
- **Layout diagnostics** shows a report of validation, window and panel IDs,
  the focused panel, access, recent repair and subscription health. The
  report uses a hashed profile identifier. **Copy sanitized report** copies
  that report without project data, credentials, queries or panel payloads.
- Search **Maximize** to expand the focused pane. The default
  [shortcut](shortcuts.blood) is Command-Shift-Option-Z on macOS
  and Control-Shift-Enter elsewhere. Use it again or choose
  **Restore Layout**. See [workspace layouts](#workspace-layouts).
- **Live world** watches the entered world ID, initially `play`. World ticks, safe points,
  and retained events use a separate cursor. The panel marks a world
  pinned to older project inputs and waits for a compatible snapshot.
- **Job monitor** watches a job ID available to your writer. It displays
  pinned inputs, current status and freshness. A retrieved artifact must
  match its ID, byte count, type and digest. Neither monitor polls while
  its panel is hidden. Switching panel layouts keeps the selected job.
  Reopen **Job monitor** to catch up before using its actions. Closing
  that panel explicitly stops watching the job.
- **Workspace graphics** reads the workspace preference. **Preview scene**
  and camera moves render with the current saved choice. A named preview
  applies to one frame. Saving a preset requires a separate review.

## Work on an editable source

Search **Mesh**, **Terrain**, **Sprite**, **Texture** or **Cinematics**.
Use **Browse** or enter the source ID and **Inspect**. Check the project
revision, placements and rights. For a shared edit choose **Shared**
or **Fork one** with a new source ID and the intended placement.

- **[Mesh](../docs/architecture/tooling/authoring/mesh.md)**. Choose a
  vertex, edge or face on the model, then inspect the operation's preview.
  Return to Scene and back to continue an unfinished drag result. Undo
  on a fork shows the original mesh on that placement. Redo returns to
  the fork. If a different placement or generation is current, inspect
  again before reviewing another change.
- **[Terrain](../docs/architecture/tooling/authoring/terrain.md)**. Choose
  a placement. Drag to preview a stroke. **Review stroke** stages it.
- **[Sprite](../docs/architecture/tooling/authoring/sprite.md)**. Select
  the frame and layer before drawing. Preview the loop. After publication
  bind the atlas and animation as a pair.
- **[Texture](../docs/architecture/tooling/authoring/texture.md)**. Choose
  the mesh placement, write channel, color, size and opacity. Compare
  the model with its UV image and check the mask before applying.
- **[Cinematics](../docs/architecture/tooling/authoring/cinematics.md)**.
  Inspect a shot or cue. Keep picture ticks and sound samples distinct.
  With **Follow scrubbing** enabled, drag and release on the **Time**
  ruler to sample a published frame. During silent playback on a clean
  source, Follow can show a labeled still from the same shot and loop.
  A shared request limit leaves room for other work. Pause for the
  exact frame. Dragging **Shots** can roll the cut
  after the selected shot in your draft. Use **Discard draft** only if you
  want to discard every unsaved edit in that draft. Try the
  [Harborlight walkthrough](../docs/examples/harborlight.md).

Previewing leaves the source unchanged. Review the plan and choose
**Review Apply**, then submit the reviewed request. For an uncertain
outcome use **Check receipt**. Inspect again on conflict and compare
before retrying. Saving source, cooking products and publishing them
are separate operations. Check **Read publication** before changing
what future runs load. For fixtures and native capture gaps follow
[the run ledger](../PROGRESS/work.md#linux-dev-continuation).

## Workspace layouts

The [schema 2 model](layout.blood) keeps local workspaces, recursive
[splits and divider ratios](layout_geometry.blood) and pane-local tabs.
The current limits are 16 workspaces, 32 roots, 32 panes per root and
32 tabs per pane. The workspace header is the default. Use the
[workspace menu](workspace_menu.blood) to change placement, show or
retract navigation and move a workspace to its own window.
[Switching](layout_workspace.blood) suspends the outgoing tree. A detached
pane remains in its own host. Its editor keeps its identity and local
draft while the project stays with the service.

Pane titles stay visible. A passive pane’s **…** button reveals **Pane**
on hover or keyboard entry, without shifting the tabs. If labels cannot
fit, **Tabs** keeps the other editors reachable. Opening a passive menu
does not make it the toolbar’s active pane. Escape returns to its button.

**Maximize** (also **Zoom Panel** in search) uses the pane’s window area
without changing the stored split tree. **Restore Layout** reveals the
underlying bounds. Focus mode and native fullscreen are separate.
[One centered toolbar](workspace_toolbar.blood) follows each window’s
active editor. **More** opens the remaining actions. Changing target,
editor or permissions invalidates the old actions.
[Close](actions.blood) on a detached host tries its saved return slots
as one operation. A missing or replaced origin keeps the host open.
Use **Dock all in workspace** to select a new destination. Closing a
separate workspace host suspends the workspace.

[Migration](layout_migration.blood) reads a valid same-profile schema 1
layout with up to two equal groups, preserves editor IDs and assigns
new pane, divider and tab IDs. Legacy secondary hosts have no return
anchors. Choose a destination for those explicitly. [Session restore](profile.blood),
[named layouts](profile_named.blood), [reviewed template exchange](profile_template.blood)
and [protected drafts](draft_checkpoint.blood) have separate lifetimes.
Pinning a view controls session restore. An Inspector object pin binds
its inspection target. Neither makes a tab follow workspace changes.

The [tree](layout_tree_tests.blood), [migration](layout_migration_tests.blood),
[display](layout_display_tests.blood) and [Rune geometry](workspace_view_tests.blood)
tests exercise the model or a memory frontend. Run the
[window witnesses](../docs/architecture/tooling/workspace-witnesses.md)
on the [native host](canvas.blood) with physical input and displays
before crediting the desktop behavior.

The personal layout directory defaults to `~/.ichor/profiles`.
`--profiles-dir DIR` changes it and `--profile NAME` selects a device
profile. A scene pin is a reopen choice. Layouts and these pins use the writer,
device profile and opaque
`workspace_scope` returned by discovery for this profile and project
[lineage](../engine/delivery/README.md#project-lineage). Without that scope
the editor skips local persistence. After upgrading from name-only storage,
even the original project opens with a fresh layout and no scene pins.
The old files stay on disk. Their names cannot distinguish two projects
with the same name. Recreate the layout and pins once per profile. Layouts exclude
grants, drafts, command results, selection, history and comparison frames.
A failed read tries the previous saved layout. A failed write leaves a
visible warning. A lost edit reply offers a receipt check without an
automatic resubmission. Inspect an unresolved operation before dismissing it.

## UI foundation

1. Before adding or changing a component, check the pinned Blood release's
   `ui.kit` controls and tests in `pkg/ui/kit`, then the underlying `ui`
   primitives. Compare their capabilities with the approved design and
   [existing shared controls](glass_controls.blood).
2. Prefer a stock control. Reuse native layout, accessibility, focus,
   keyboard and pointer behavior. If stock options cannot express the
   design, keep the difference in a thin wrapper using the shared Sea Glass
   theme. Keep one app-local system. Do not add a parallel framework.
   The [brush slider](glass_slider.blood) reuses kit value mapping.
   Blood 0.0.26’s stock slider fixes its height at 24 pt and reports
   percentages. Retain scaled targets and exact readings for brush controls.
3. Reserve custom interactions for engine tools such as viewport picking,
   gizmo drags, timeline scrubbing and mesh editing. Consolidate duplicate
   controls as you encounter them. Replace a working control only with
   evidence that the alternative meets the same requirements.
4. For each change, compare running editor captures with the referenced
   stills and motion. Exercise interactions and accessibility in the app.

### Sea Glass scale

Keep work in the canvas. Move infrequent controls behind a named disclosure,
keep the primary action visible and show only one owner for each command.
For example, opening the play controls leaves the game visible. Editing a
material shows the draft and its effect before publication. Use a precise
problem and a next action instead of a raw success receipt.

| Role | Specification |
| --- | --- |
| Spacing | Choose 4, 8, 12, 16, 24, 32 or 48 pt before scaling. Tight pairs use 4, related controls 8, interior padding 12, sections 16 or 24. Reserve 32 and 48 for major separation. Measure text, art and available space independently. |
| Type | 14 pt regular body, medium controls, semibold primary actions, 18 pt semibold headings. Target 20 and 24 pt line boxes respectively. Let Rune measure glyphs, wrap and expand for larger text. These targets are not fixed clipping heights. |
| Hierarchy | [Palette](palette.blood) and [roles](theme.blood) own paper, canvas, deep teal text and mint selection. Use flat surfaces with one 1 pt edge, 8 pt control and 12 pt card radii. Float tools at 10% shadow and menus at 14%, 4 pt down. High contrast removes shadow and strengthens the edge. |
| Actions | One [round-ended line icon family](glass_icons.blood) on a 36-unit grid with 1.8-unit strokes (2.4 high contrast). Center in a scaled 32 pt minimum target. Give every icon a verb, a native accessible name and a keyboard route. Prefer text for unfamiliar actions. |

Use **High contrast** and **Larger text** to change the shared controls
while editing. Larger text scales type, spacing and control height to
125%. The settings belong to the editor. They leave display scale,
viewport zoom, authored swatches and game output alone.

[Sea Glass controls](theme.blood) use stable Rune keys for identity.
Blood 0.0.26 accepts Light or Dark on the window. Ichor starts with
Light and resolves semantic roles into Rune's per-frame style palette.
Edit [local tokens](palette.blood) once for the shared controls.
The [sprite overlay and cinematic timeline](authoring_colors_tests.blood)
also use these roles. Selection edges, clip height and the playhead keyline
distinguish state without changing swatches, sprite pixels or timing.
The toolbar uses a compact spacing and radius override. A field
keeps a light fill and a dark caret. Rune draws keyboard focus. A thicker
outline marks hover. Pressing a button reverses its text and background.
A checkmark identifies the selection. Text identifies unavailable or
pending actions.

Reproduce the [focused checks](theme_tests.blood) with
`BLOOD_NO_VERDICT_CACHE=1 blood test editor/theme_tests.blood --engine native`.
They exercise the in-memory controls with synthetic input and measure
the submitted colors and logical bounds. For [GUI-FOUND-001](../PROGRESS/matrix.md#gui-found-001),
also check the [running editor](../PROGRESS/evidence.md#ui-acceptance)
with the platform reader, live composition, compact overflow and motion
settings on the target display. Record desktop results separately.

## Verification

Run from the repository root with a matching `sh tools/build.sh dev` build.
Use the same `build/` tools for both drivers.

```sh
export ICHOR_BIN_DIR="$PWD/build"
blood check editor
blood lint editor
BLOOD_NO_VERDICT_CACHE=1 blood test editor --engine native
BLOOD_NO_VERDICT_CACHE=1 blood test integration/graphics_tests.blood --engine native --timeout 2100
python3 editor/smoke.py build/ichord build/ichor --screenshot build/editor.png
python3 editor/smoke.py build/ichord build/ichor --creator --screenshot build/trial.png
python3 editor/smoke.py build/ichord-dev build/ichor --monitor --screenshot build/monitor.png
python3 editor/smoke.py build/ichord build/ichor --capture --screenshot build/capture.png
python3 editor/smoke.py build/ichord build/ichor --music --screenshot build/music.png
python3 editor/smoke.py build/ichord build/ichor --project --template roguelike --screenshot build/project.png
```

The native tests use the memory frontend for input dispatch. The zoom
model starts with two unzoomed windows, offers toggle and restore in
either window at every step and compares both windows, layout and pending
requests. It checks one root, four states and sixteen edges with deadlock
checking. No fairness assumption or illegal action applies. A test-only
mutation that writes the layout on the first toggle must fail with the
one-step edge `First`. Reproduce both verdicts with
`BLOOD_NO_VERDICT_CACHE=1 blood test editor/zoom_tests.blood --engine native`.

The zoom model observes in-memory layout equality and a pending request,
without observing persisted bytes, service traffic, IME, dividers or native
window geometry. Keep the [expanded M6 witness](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip)
open.

The [graphics smoke](../integration/graphics_tests.blood) uses the native worker and CPU renderer without
opening a window. It saves Fast Preview through editor review, restarts the
service, compares a one-off CLI Final with its original shipping recipe,
then checks pixels and settings in a fresh editor before and after a Final
trial. The saved choice, second profile and project revision must be intact.

For the window cases, use a macOS Metal device and compare the scripts
above with the [native host checks](../PROGRESS/native-parity.md#pairs-still-required).
Run `--project` once per template (`starter`, `2d`, `3d`, `roguelike`,
`shooter`). The `rune` tag includes both [installed player cases](../integration/player_tests.blood).
For their Python controls run `python3 tests/player/smoke.py starter`
and `python3 tests/player/smoke.py shooter`. To retain PNGs from the native
editor checks, set `ICHOR_EDITOR_SCREENSHOT_DIR` to a new private directory.

The default starts a temporary server, runs a CLI edit from writer b to
X = 2, connects the native editor as writer a, presents two offscreen
windows, verifies image
recovery and stale camera rejection, then submits X = 8. The CLI checks
the final revision and value. Only the requested screenshot survives the
fixture. This check does not exercise a physical display, monitor changes,
VoiceOver or remote connections.

The `--creator` case uses a separate empty project. It runs and replays a
60-tick recording, binds a task to the player’s footstep, then corrects it
to the door event at the same tick. The delegated agent independently reads
both bindings. A second writer fills all four private trial slots, releases
them after the refusal and verifies that the editor leaves the project at
revision zero through a trial and discard. Accepting the next trial must
produce exactly one project transaction and move the crate to `[0,2,0]`.
The test also checks that a one-run Final preview renders without changing
the preference. Saving Fast Preview then updates the matching CLI profile
while leaving the other profile, project revision and panel layout intact.

The separate `--monitor` check uses the development service to step a
real world before and during a disconnect. The CLI creates a short WAV
artifact. The GUI verifies its bytes and watches it become stale after
another writer edits the project. After reconnecting it checks independent
world, job and project cursors. It compares `job.get` with the watched
state across all three layouts, then closes the monitor.

The `--capture` check queues two isolated gameplay captures through the CLI
and reviews their cancellation and execution in the editor. The CLI checks
both terminal outcomes and compares the editor’s verified digest with the
published artifact. The project stays at revision zero.

The `--music` case imports a test texture into a named project, assigns it
in the inspector, saves a three-note cue and activates its event binding.
It compares the private render with the verified service WAV byte for byte.
The test never starts device playback. Check audible output, Stop and device
changes manually.

With `--project`, choose one template. The default is `starter`.
`--template 2d`, `3d`, `roguelike` and `shooter` also check the in-game HUD,
a named checkpoint, a new tick and a rewind with a fresh observation.
The editor saves the rewind, closes the run and verifies its first tick.
After the editor ends the service, the CLI reopens the trusted project
and checks the same recording, state and event digests.

The `--project` case creates a temporary trusted starter directory. It
builds and activates a release, publishes a package, checks the manifest
on disk, then moves a player in an isolated run, displays the verified
image, closes the run and confirms the saved scene stayed unchanged.
