# Start, find a command and edit a scene

[Source audit](README.md) · [Asset references](assets.md) · [Conflicts and history](collaboration.md) · [Play](play.md)

## Open or connect

[01](../../../PROGRESS/matrix.md#design-01) · [02](../../../PROGRESS/matrix.md#design-02) · [03](../../../PROGRESS/matrix.md#design-03)

**Create from template** and **Open project** use
[`Launcher.command`](../../../editor/launcher.blood) to invoke the sibling
`ichor new` or `open` via [`run`](../../../cmd/launcher/project.blood) with a literal path,
`--headless` and `--json`. The choices are Starter, Empty 2D, Empty 3D,
2D dungeon and 3D arena. Creation starts with trusted code. Changing an
existing project's path clears trust. `Editor.opened` rejects a trusted
session the user did not authorize. **Connect to a session** accepts a
local grant, project and scene. Both routes reach
[`start`](../../../editor/canvas.blood) for confirmation of writer, session
and available code access before reading the scene. The launch path is single-project. There is no
live multi-project tab switcher or Recent projects gallery matching UX-054.
Exercise decline, exit review, reopening and changing principal separately.

**Browse project scenes** reads `scene.list`. [`Editor.scene_action`](../../../editor/scenes.blood)
previews a candidate snapshot before explicit local discard and switch.
Creating a scene requires its own `author.scene.create` review. A device
pin only chooses what to reopen. [`Editor.request_exit`](../../../editor/exit.blood)
separates local close from owner shutdown for everyone.

**Check next** · Exercise [GUI-UX-001](../../../PROGRESS/matrix.md#gui-ux-001)
from a fresh profile. Count activations and check wrong grant, unavailable
service, picker cancellation, typed fallback and missing pinned scene.
Start with [`Launcher output is restricted to local owner grants and requires session confirmation`](../../../editor/launcher_tests.blood)
and [`workflow test_trusted_project`](../../../integration/workflow_trust_tests.blood).
[Earlier memory and offscreen checks](../../../PROGRESS/work.md#coverage-at-the-beta-handoff)
leave native dialogs and [remote access](../../../PROGRESS/matrix.md#e2e-ui-002) open.

## Discover a command

[04](../../../PROGRESS/matrix.md#design-04) · [GUI-CMD-001](../../../PROGRESS/matrix.md#gui-cmd-001)

Command-K or Control-K opens `search_bar`. [`matches`](../../../editor/search.blood)
ranks local tools and authorized methods from paged `control.discover`.
[`Editor.choose`](../../../editor/editor.blood) opens a method
[form](../../../editor/panels.blood) with effect, schema and named JSON
parameters. Choosing a method never submits it. `run.audio` offers a button to
Build and play. `server.stop` requires the shutdown review.

[`Editor.prepare`](../../../editor/actions.blood) parses named parameters.
[`Session.prepare` and `Session.submit`](../../../editor/client.blood) check grant,
unique object fields, catalog and session. `draw` can show the same review
in multiple roots. Check that only the intended window owns input and
one activation yields one outcome. Repeat the same read, edit and job via
`--json METHOD PARAMS_JSON` ([`prepare`](../../../engine/cli/request.blood)), checking
the resulting state, receipt and error, beyond the discovery pages.

Compare [`ipc test_cli_and_rpc_share_discovery_pages`](../../../integration/ipc_tests.blood)
and the [filtered catalog test](../../../editor/client_tests.blood) with
the same grant in the [CLI](../../../engine/cli/main.blood). Remove access
between search and submit. Check disabled stale results, explicit refresh
and no mutation. Scene-object results and a point-light preview lack this
route. Measure [alias discovery](../../../PROGRESS/matrix.md#gui-ux-004) separately.

## Pick and inspect

[R01](../../../PROGRESS/matrix.md#design-r01) · [R02](../../../PROGRESS/matrix.md#design-r02) · [R03](../../../PROGRESS/matrix.md#design-r03) · [05](../../../PROGRESS/matrix.md#design-05) · [08](../../../PROGRESS/matrix.md#design-08) · [S01](../../../PROGRESS/matrix.md#design-s01) · [S02](../../../PROGRESS/matrix.md#design-s02) · [S08](../../../PROGRESS/matrix.md#design-s08)

**Scene** uses [`from_objects`](../../../engine/render/objects.blood) for
a 384 × 240 flat transform-handle view in both 2D and 3D projects.
[`scene`](../../../editor/panels.blood) sends Down to Pick, an in-bounds
Up to Drop and cancellation or an outside release to CancelDrag. `Editor.pick` checks the
displayed frame and stores object ID and generation per panel. A miss
clears that panel. The object list is flat. **Inspect selection** calls
[`Editor.position`](../../../editor/viewport.blood), which checks the frame,
surface and visible bounds and protects an existing Inspector draft.
Clicking a handle alone does not synchronize both panels. `Editor.position`
targets the canonical Inspector across windows. `.Select` refuses to replace
a dirty target. A generation mismatch yields an unavailable selection,
which differs from the clear-on-deletion target in UX-090.

**Preview scene and materials** uses a separate 320 × 180
[verified image](../../../editor/graphics.blood) from
[`presentation.preview`](../../../engine/presets/rpc.blood). The renderer's
[OBJ occlusion and pick tests](../../../engine/render/authored_tests.blood)
do not establish interactive selection in this preview. Check overlapping
sprites, occluded meshes, changed cameras and deleted or recreated IDs
against the displayed frame and [GUI-EVENT-009](../../../PROGRESS/matrix.md#gui-event-009).

**Missing interaction** · Exercise [floating placement](../../architecture/tooling/inspector-continuity.md#place-the-card)
near each edge.
Keep it clear of the selection without moving the camera. Hold it still
during input. Filter components, pin the object, change selection and
unpin. Keep drafts and keyboard focus through agent updates. Repeat with
reduced motion and verify dismissal and focus return. A layout pin cannot
stand in for an object pin.

## Change a transform

[06](../../../PROGRESS/matrix.md#design-06) · [07](../../../PROGRESS/matrix.md#design-07) · [09](../../../PROGRESS/matrix.md#design-09) · [10](../../../PROGRESS/matrix.md#design-10) · [S03](../../../PROGRESS/matrix.md#design-s03) · [S04](../../../PROGRESS/matrix.md#design-s04)

`Editor.drop` converts a drag to local XY through
[`flat_local_delta`](../../../engine/render/transform.blood). Inspector
[fields](../../../editor/transforms.blood) also edit Z, rotation and scale.
[`Draft.params`](../../../editor/rpc.blood) binds edits to the selection,
catalog, project revision and content generation. **New child** groups
creation and Transform in one batch. Cancel before submission and compare
the CLI snapshot with [the nested drag case](../../../editor/viewport_tests.blood).
Then race [review against a second writer](collaboration.md#conflict-and-undo).

The quiet grid and [saved graphics preset](../../../integration/graphics_tests.blood)
have separate controls. Mixed selection, visibility, sprite layers,
shape menus, snapping, gizmos and reset gestures remain studies.
[12](../../../PROGRESS/matrix.md#design-12), [13](../../../PROGRESS/matrix.md#design-13)
and [14](../../../PROGRESS/matrix.md#design-14) add no sunlight, framing or
collider tool to the preview camera. For [15](../../../PROGRESS/matrix.md#design-15),
keep one instance distinct from a reviewed set of placements.
