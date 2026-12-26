# Editor design references

Start with the [design references in the matrix](../../PROGRESS/matrix.md#design-references)
to look up a screen or interaction by ID. Follow any linked contracts to their
owners and check [approved scope](../decisions-made/README.md) and the
[current editor](../../editor/README.md). Follow the [source audit](audit/README.md) for reachable actions, controls, tests and gaps. The [catalog change](https://github.com/ricky-yosh/Ichor/pull/21)
records design intent. Exploratory concepts add no product
commitments, permissions or platform support. Preserve the
[Rune editor and service boundary](../decisions-made/native-storage-and-ui.md#editor).

[11, 18 with S05, 19, 20 and 29](../decisions-made/asset-authoring.md)
now have approved workflows. Use the [source-to-play checks](../architecture/tooling/authoring/README.md)
for behavior beyond the frames. [Related controls still under review](../architecture/decision-queue.md#authoring-review)
include gizmos, snapping and graph editors.

[Personal workspaces](../decisions-made/editor-workspaces.md) add independent
UI and UX studies. Start with [revision rulings and recovery](revisions.md).
The [original v3 ledger](sea-glass-v3.md) identifies replacements.
Use the [five linked checks](../architecture/tooling/workspace-witnesses.md#ledger-checks)
and [later approvals](../decisions-made/editor-workspaces.md#owner-clarifications).
Earlier alternatives remain available for comparison.

- [Panes, tabs and windows](catalog-panes.md) · [Workspace lifecycle](catalog-workspaces.md)
- [Navigation](catalog-navigation.md) · [Inspector and drafts](catalog-inspection.md) · [Activity and shared views](catalog-activity.md)

Open a **PNG or JPEG** for layout and an **MP4** for transitions. Times are
approximate. A dash means there is no dedicated clip. Check
[shared interactions](#shared-interactions) as well. For example, compare
the library, translucent preview and selection after drop in **16** with
cancellation and invalid targets in **S06**.

For [UI acceptance](../../PROGRESS/evidence.md#ui-acceptance), compare
screenshots of the running app with the referenced states and test the
interactions separately. Keep mockups and clips out of the shipped app.

[Selection](#selection-and-inspector) · [Shared interactions](#shared-interactions) · [Workspace](#workspace) · [Scenes](#scenes) · [Assets](#assets) · [Animation](#animation) · [Audio](#audio-and-music) · [Game development](#game-development) · [Agents](#agent-collaboration) · [Testing](#testing-and-debugging) · [Build](#build-and-release)

## Selection and inspector

Start here for the editor shell. Compare the top command bar, floating bottom toolbar and selection brackets.
The compact inspector sits near the selection. The expanded design adds searchable sections and a pin.
Use S01 for the transition and S02 for placement near the viewport edge.

| UI state | UX clip |
| --- | --- |
| [R01 Scene with no selection](ui-images/00-selection/r01-no-selection.png) | [Select the rowboat, then clear the selection](ux-videos/00-selection/r01-r02-select-and-deselect-rowboat-v1.mp4) |
| [R02 Rowboat with compact position inspector](ui-images/00-selection/r02-rowboat-compact-inspector.png) | [Inspect the selected boat (2–4 s)](ux-videos/00-selection/r01-r02-select-and-deselect-rowboat-v1.mp4) |
| [R03 Expanded inspector with component sections](ui-images/00-selection/r03-rowboat-expanded-inspector.png) | [Expand, filter and pin](ux-videos/shared/s01-expand-search-and-pin-inspector.mp4) |

## Shared interactions

| UX clip | What to look for |
| --- | --- |
| [S01 Inspector search and pinning](ux-videos/shared/s01-expand-search-and-pin-inspector.mp4) | Expand the card, filter for buoyancy, pin, unpin and collapse. |
| [S02 Panel positioning](ux-videos/shared/s02-reposition-inspector-near-edges.mp4) | Follow the buoy as it moves near the top and right edges. Watch which side the card uses. |
| [S03 Contextual toolbar](ux-videos/shared/s03-switch-contextual-toolbar.mp4) | Switch from Move to Rotate. Compare the gizmo, coordinate space and snap units. |
| [S04 Numeric editing and undo](ux-videos/shared/s04-adjust-reset-and-undo-number.mp4) | Drag the light intensity, reset it, then undo the reset. |
| [S05 Workspace switching](ux-videos/shared/s05-switch-between-scene-and-mesh.mp4) | Enter Mesh from the selected rowboat (1–2 s) and return to Scene (6–8 s). Test resuming unfinished work separately for 18. |
| [S06 Drop targets and cancellation](ux-videos/shared/s06-cancel-or-retry-asset-drop.mp4) | Compare Escape, an invalid land target and a successful drop on water. |
| [S07 Read-only agent updates](ux-videos/shared/s07-display-read-only-agent-updates.mp4) | Watch changed fields highlight in an agent inspector while the scene stays visible. |
| [S08 Reduced motion](ux-videos/shared/s08-inspect-with-reduced-motion.mp4) | Compare selection, expansion and dismissal with S01. |

## Workspace

| UI mockup | UX clip |
| --- | --- |
| [01 Welcome and blank canvas](ui-images/01-workspace/01-welcome-blank-canvas.png) | — |
| [02 Create project from a template](ui-images/01-workspace/02-create-project-templates.png) | — |
| [03 Open project or connect to a running session](ui-images/01-workspace/03-open-project-running-sessions.png) | — |
| [04 Command search and scene results](ui-images/01-workspace/04-command-search.png) | [Search for a light, preview it and add it](ux-videos/01-workspace/04-search-and-add-point-light.mp4) |
| [05 Scene hierarchy and visibility](ui-images/01-workspace/05-scene-hierarchy-and-visibility.png) | [Follow selection between the tree and canvas](ux-videos/01-workspace/05-sync-hierarchy-and-canvas-selection.mp4) |
| [06 Multi-selection and mixed values](ui-images/01-workspace/06-multi-selection-mixed-values.png) | [Select two boats and scale them together](ux-videos/01-workspace/06-select-and-scale-multiple-objects.mp4) |
| [07 Workspace settings, grid and accessibility](ui-images/01-workspace/07-workspace-settings.png) | — |

## Scenes

| UI mockup | UX clip |
| --- | --- |
| [08 2D sprite inspector](ui-images/02-scenes/08-2d-scene-sprite-inspector.png) | [Snap to the grid and change layers](ux-videos/02-scenes/08-snap-2d-sprite-and-change-layer.mp4) |
| [09 Add object menu and shape submenu](ui-images/02-scenes/09-add-object-menu.png) | — |
| [10 Transform gizmos and snapping](ui-images/02-scenes/10-transform-gizmos.png) | [Drag on an axis, then cancel a numeric edit](ux-videos/02-scenes/10-snap-transform-and-cancel-edit.mp4) |
| [11 Terrain brush controls](ui-images/02-scenes/11-terrain-sculpting.png) | [Raise the slope, adjust strength (4–6 s) and repeat](ux-videos/02-scenes/11-sculpt-terrain-and-adjust-brush.mp4) |
| [12 Sunlight and shadows](ui-images/02-scenes/12-sunlight-and-shadows.png) | — |
| [13 Camera framing and guides](ui-images/02-scenes/13-camera-framing.png) | [Adjust field of view, hide guides and preview](ux-videos/02-scenes/13-adjust-camera-and-preview.mp4) |
| [14 Physics body and collider overlay](ui-images/02-scenes/14-physics-and-colliders.png) | — |
| [15 Prefab overrides](ui-images/02-scenes/15-prefab-overrides.png) | [Apply a lantern color to all instances](ux-videos/02-scenes/15-apply-prefab-override-to-instances.mp4) |

## Assets

| UI mockup | UX clip |
| --- | --- |
| [16 Asset library and placement preview](ui-images/03-assets/16-asset-library.png) | [Drag a model into the scene and drop it](ux-videos/03-assets/16-drag-asset-into-scene.mp4) |
| [17 Model import and collision settings](ui-images/03-assets/17-model-import.png) | — |
| [18 3D mesh editing and face extrusion](ui-images/03-assets/18-3d-mesh-face-extrusion.png) | [Select a vertex, edge and face in turn. See S05 for the round trip](ux-videos/03-assets/18-select-mesh-vertices-edges-and-faces.mp4) |
| [19 Sprite editor, palette and layers](ui-images/03-assets/19-sprite-editor.png) | — |
| [20 Texture painting](ui-images/03-assets/20-texture-painting.png) | [Change color and size (0–3 s), then paint out and back](ux-videos/03-assets/20-paint-model-texture.mp4) |
| [21 Material shader graph](ui-images/03-assets/21-material-shader-graph.png) | [Connect nodes and watch the material preview](ux-videos/03-assets/21-connect-shader-nodes-and-preview.mp4) |
| [22 Particle emitter](ui-images/03-assets/22-particle-emitter.png) | [Adjust rate and spread in the scene](ux-videos/03-assets/22-tune-particle-emitter.mp4) |
| [23 Tilemap palette and brush](ui-images/03-assets/23-tilemap-editor.png) | [Paint a pier and auto-tile a corner](ux-videos/03-assets/23-paint-tiles-and-auto-tile-corners.mp4) |
| [24 Asset uses and dependencies](ui-images/03-assets/24-asset-dependencies.png) | — |

## Animation

| UI mockup | UX clip |
| --- | --- |
| [25 Animation timeline](ui-images/04-animation/25-animation-timeline.png) | [Scrub the playhead (0–4 s)](ux-videos/04-animation/25-26-scrub-timeline-and-edit-curves.mp4) |
| [26 Keyframes and curves](ui-images/04-animation/26-keyframe-curves.png) | [Adjust the wing curve (4–9 s)](ux-videos/04-animation/25-26-scrub-timeline-and-edit-curves.mp4) |
| [27 Skeleton and rigging](ui-images/04-animation/27-skeleton-and-rigging.png) | [Pose a wing and adjust rotation](ux-videos/04-animation/27-pose-wing-rig.mp4) |
| [28 Animation state transitions](ui-images/04-animation/28-animation-state-transitions.png) | [Connect two states and preview the blend](ux-videos/04-animation/28-connect-and-preview-animation-states.mp4) |
| [29 Cinematic shots and audio tracks](ui-images/04-animation/29-cinematic-sequencer.png) | — |

## Audio and music

| UI mockup | UX clip |
| --- | --- |
| [30 Waveform selection and fades](ui-images/05-audio-and-music/30-waveform-selection-and-fades.png) | — |
| [31 Layered sound effects and envelopes](ui-images/05-audio-and-music/31-sound-effect-layers.png) | — |
| [32 Mixer channels and routing](ui-images/05-audio-and-music/32-mixer-and-routing.png) | — |
| [33 Music arrangement](ui-images/05-audio-and-music/33-music-arrangement.png) | [Move a clip in the arrangement (0–4 s)](ux-videos/05-audio-and-music/33-34-open-arrangement-and-edit-note-length.mp4) |
| [34 Piano roll and instrument controls](ui-images/05-audio-and-music/34-piano-roll-and-instruments.png) | [Change note length (4–8 s)](ux-videos/05-audio-and-music/33-34-open-arrangement-and-edit-note-length.mp4) |
| [35 Spatial audio and falloff](ui-images/05-audio-and-music/35-spatial-audio-falloff.png) | [Drag the distance ring and watch the range](ux-videos/05-audio-and-music/35-adjust-spatial-audio-range.mp4) |

## Game development

| UI mockup | UX clip |
| --- | --- |
| [36 Script editor and scene preview](ui-images/06-game-development/36-script-editor-and-preview.png) | — |
| [37 Game UI layout and anchors](ui-images/06-game-development/37-game-ui-layout.png) | [Resize an inventory slot and change padding](ux-videos/06-game-development/37-resize-game-ui-slot.mp4) |
| [38 Keyboard and gamepad input mapping](ui-images/06-game-development/38-input-mapping.png) | — |
| [39 Game data table and item details](ui-images/06-game-development/39-game-data-items.png) | — |
| [40 Systems and behavior triggers](ui-images/06-game-development/40-systems-and-behavior.png) | — |

## Agent collaboration

| UI mockup | UX clip |
| --- | --- |
| [41 Point & Tell target and scope](ui-images/07-agent-collaboration/41-point-and-tell.png) | [Choose a target, review scope and send a plan request](ux-videos/07-agent-collaboration/41-point-and-tell-review-and-send.mp4) |
| [42 Read-only multi-object edits](ui-images/07-agent-collaboration/42-agent-multi-object-edits.png) | [Watch lanterns change while typing in search](ux-videos/07-agent-collaboration/42-update-multiple-lights-while-typing.mp4) |
| [43 Bulk changes and progress](ui-images/07-agent-collaboration/43-agent-bulk-scene-changes.png) | [Track tree planting while the boat stays selected](ux-videos/07-agent-collaboration/43-track-bulk-edits-with-selection.mp4) |
| [44 Before and after change review](ui-images/07-agent-collaboration/44-change-review.png) | [Compare crate positions and choose Try in play (0–2 s)](ux-videos/07-agent-collaboration/44-45-review-try-in-play-and-keep-edit.mp4) |
| [45 Private playable preview](ui-images/07-agent-collaboration/45-playable-preview.png) | [Keep only the crate move and return to editing (2–9 s)](ux-videos/07-agent-collaboration/44-45-review-try-in-play-and-keep-edit.mp4) |
| [46 Concurrent edit conflict](ui-images/07-agent-collaboration/46-concurrent-edit-conflict.png) | [Compare a draft with the saved value and keep the saved position](ux-videos/07-agent-collaboration/46-compare-draft-and-keep-saved-position.mp4) |
| [47 History and undo preview](ui-images/07-agent-collaboration/47-history-and-undo-preview.png) | [Preview and restore a single property](ux-videos/07-agent-collaboration/47-preview-undo-and-restore-position.mp4) |
| [48 Agent activity, permissions and revocation](ui-images/07-agent-collaboration/48-agent-activity-and-permissions.png) | — |

## Testing and debugging

| UI mockup | UX clip |
| --- | --- |
| [49 Play mode and exit controls](ui-images/08-testing-and-debugging/49-play-mode.png) | [Enter play and return to the previous selection](ux-videos/08-testing-and-debugging/49-enter-play-and-return-to-selection.mp4) |
| [50 Pause and single-tick stepping](ui-images/08-testing-and-debugging/50-pause-and-single-tick-step.png) | [Pause and advance one tick at a time (0–5 s)](ux-videos/08-testing-and-debugging/50-51-step-inspect-and-resume.mp4) |
| [51 Read-only runtime inspector](ui-images/08-testing-and-debugging/51-runtime-inspector.png) | [Inspect the paused boat and resume (5–9 s)](ux-videos/08-testing-and-debugging/50-51-step-inspect-and-resume.mp4) |
| [52 Console, diagnostics and source links](ui-images/08-testing-and-debugging/52-console-and-diagnostics.png) | — |
| [53 Frame profiler and timing breakdown](ui-images/08-testing-and-debugging/53-frame-profiler.png) | — |
| [54 Replay timeline and recording controls](ui-images/08-testing-and-debugging/54-replay-and-recording.png) | [Scrub input and audio tracks and flag an issue](ux-videos/08-testing-and-debugging/54-scrub-replay-and-flag-issue.mp4) |
| [55 Automated test results and failure replay](ui-images/08-testing-and-debugging/55-automated-test-results.png) | — |

## Build and release

| UI mockup | UX clip |
| --- | --- |
| [56 Build profile, start scene and play controls](ui-images/09-build-and-release/56-build-and-play-settings.png) | — |
| [57 Export target and output settings](ui-images/09-build-and-release/57-export-targets.png) | — |
| [58 Build progress, missing file and retry](ui-images/09-build-and-release/58-build-progress-and-errors.png) | — |
| [59 Release package summary and location](ui-images/09-build-and-release/59-release-package-ready.png) | — |

For new references, follow the naming examples in [UI images](ui-images/README.md) and [UX videos](ux-videos/README.md).
