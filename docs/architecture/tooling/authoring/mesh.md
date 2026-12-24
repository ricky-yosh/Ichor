# Interactive 3D mesh editing

Start shaping a rowboat’s rail, check the boat in the scene and
resume the unfinished edit. Interactive mesh editing and this round trip
are approved. The operations, limits and checks below are proposals.
See the [shared edit and publication rules](README.md).

[Source and tools](#source-and-tools) · [Workspace](#scene-to-mesh-and-back) ·
[Checks](#acceptance) · [Fixture](#mesh-rowboat-v1) · [UI evidence](#running-editor)

## Source and tools

**Name the target.** A scene object owns its placement and surface binding.
One mesh asset can supply many objects, as in
[Unreal’s static mesh workflow](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-meshes-in-unreal-engine).
Show the shared effect and authorized uses before Apply. Changing the source
leaves object transforms and bindings intact. For an isolated change, first
duplicate the asset and explicitly rebind the chosen object. Check current
grants and delegated scope for each read, write and reversal. Permission
to move a boat alone confers no asset write access.

**Keep topology editable.** Adopt a versioned project source from the
original polygons. Preserve imported bytes, provenance and rights.
The [OBJ cooker](../../../../engine/content/mesh.blood) emits triangle corners
with top-left UVs. It loses polygon boundaries and normal values. Never
reconstruct a selection by welding equal positions in that product.
Store ordered face loops, corner UVs, shading boundaries and stable vertex,
edge and face IDs scoped to the asset incarnation. Retain surviving IDs,
return created and retired IDs and map each original face to its cap.
Flag conflicts on reimport. Never give a new element a retired ID.

**Select.** Pick the nearest visible element of the active kind, using
[Maya’s camera-based selection](https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Basics/files/GUID-72C0C337-FBA7-4009-9D91-57D0587A17BA.htm)
as a precedent. Bind hits to the displayed revision, draft, camera and
viewport. Break ties by stable ID. Support replace, toggle and clear.
Changing kind starts empty. Distinguish hover, selection and the active
element by shape and label. Offer keyboard selection by ID. Reject stale hits.

**Transform.** Expand selected faces or edges to unique source vertices.
Translate in local metres. Rotate in degrees about a local axis or scale
by positive factors, both around the centroid. Show axis, pivot and units.
Derive drag and numeric previews from the same starting coordinates.
Release ends the gesture. Escape restores the pre-gesture draft. Discard
removes the draft. Only Apply commits the reviewed change.

**Extrude.** Move a face or one connected coplanar patch along its oriented
unit normal. Follow [Maya’s joined extrusion](https://help.autodesk.com/view/MAYAUL/2026/ENU/?guid=GUID-2D20D2B8-4B0D-465C-A244-67A9BC608663).
Replace the patch with the translated cap, share its internal edges and
bridge each boundary edge once. Keep cap UVs and winding. Map each new
wall to the unit UV square in boundary order. Mark wall edges sharp.
Recompute affected unit normals by area within each smoothing group before
splitting corners for rendering. [Unity documents the UV seam artifact](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Mesh.RecalculateNormals.html)
that can result from recalculating after a split.

**Validate.** Start with oriented triangles and convex planar quads.
Separate [topological and geometric tests](https://doc.cgal.org/latest/Polygon_mesh_processing/index.html).
Require one fan per vertex, one or two faces per edge and opposing
directions on shared edges. Reject missing or repeated elements, a patch
without a boundary, zero extrusion, nonfinite attributes, degenerate faces,
self-intersections and unsupported data such as custom normals that would
be lost. Pin tolerances and work limits. Return the failing rule and
permitted element IDs. Offer correction without automatic repair.

Cook from the reviewed revision, with a fixed 0–2 diagonal for quads.
Rebuild bounds and picking data. Check material references. Leave authored
colliders and gameplay untouched. Follow the [content lifecycle](../../delivery/content-design.md).

## Scene to mesh and back

Keep drafts private to the person, project and workspace. Match scene,
object and source identities before restoring either context.

1. **Scene → Edit model.** Retain the selected object and generation, camera,
   layout, focus, active tool and unfinished inspector text. Read the linked
   source through the service. A missing or denied source leaves Scene intact.
2. **Mesh → Scene.** Suspend the mesh camera, mode, active and selected IDs,
   tool, pivot, focus, exact field text, preview and base revisions. Restore
   Scene with its own draft. Label pending mesh work. Show committed geometry
   and its publication status. Switching never applies or discards either draft.
3. **Resume.** Restore the same mesh context within the authorized workspace.
   On disconnect disable submission. On reconnect verify identity, access,
   binding and revisions against a fresh snapshot before redisplay. Ignore
   old responses. Preserve authorized stale drafts for comparison. Require
   explicit reselection where needed and a new plan before Apply. Deletion
   or recreation cannot retarget a draft. Losing write access blocks Apply.
   Purge protected state on loss of read access or a change of principal
   under the [workspace rules](../canvas-layout.md).

## Acceptance

- `MESH-001` — M4 backend and regular CLI, after AUTHOR-001. Run
  [mesh-rowboat-v1](#mesh-rowboat-v1) through typed JSON-RPC and a real CLI.
  Inspect bounded selections by ID. Plan and validate transforms and
  extrusion against source and binding revisions. Apply once. Compare
  topology, attributes, bindings and history after restart, Undo and Redo.
  Denied, invalid, cancelled and stale operations leave the source intact.
- `MESH-002` — M5 backend, after MESH-001 and AUTHOR-002. Load the published
  fixture in a fresh world. Match triangle counts, bounds, normals, UVs,
  surface and picks for both instances. Check old pins, failed publication
  and explicit adoption. Repeat the cold package check at M7.
- `MESH-WORKSPACE-001` — M6 GUI, after GUI-FOUND-001 and MESH-001.
  Exercise [S05](#scene-to-mesh-and-back) through Scene → Mesh → Scene →
  resume. Compare both selections, working contexts and unfinished edits.
  Repeat after reconnect, conflicting edits, replacement and revocation.
  Require zero writes from the switch and no silent draft loss or retargeting.
- `MESH-003` — M6 GUI, after MESH-WORKSPACE-001 and MESH-002.
  Exercise [18 in Rune](#running-editor) with pointer and keyboard. Compare
  picked IDs, transforms, extrusion preview, cancellation, failures and
  accepted geometry with the CLI. Verify Undo, Redo and reopened results.

## mesh-rowboat-v1

Proposed fixture. Pin the build, limits, camera and a licensed rowboat
scene before running. Place two boats 4 m apart along X with identical
orientation and a shared rail asset. Use this isolated rail for exact
checks. Compare positions, UVs and unit normals within `1e-6`.

- Use a closed box in local metres. The upper corners are `A=(-1,1,-0.5)`,
  `B=(-1,1,0.5)`, `C=(1,1,0.5)`, `D=(1,1,-0.5)`. Place matching lower
  corners at Y = 0. Wind five quads outward. Use triangles ABC and ACD
  on top. Use top-left UVs `(0,0) (0,1) (1,1)` and `(1,1) (0,0) (0,1)`.
  Keep AC smooth and outside edges sharp. Bind an unlit 2×2 texture
  with red and green above blue and white. Use nearest sampling.
- Begin each transform on a fresh copy. Move A, then separately edge AB
  by +0.1 m in Y. Only selected vertices reach 1.1. After moving A alone,
  check matching normals across AC despite the UV seam. Scale both top
  faces by 0.5 in X and check X = ±0.5 with shared points moved once.
  Rotate all points +90° around Y by the right-hand rule. A reaches
  `(-0.5,1,1)`. Preserve IDs and both object transforms.
- Extrude ABC and ACD together by 0.08 m. Expect vertices/edges/faces
  `8/13/7 → 12/21/11`, triangles `12 → 20`, maximum Y `1 → 1.08`.
  Require four walls, no wall on AC, no hidden base and two selected caps
  with +Y normals and both UV assignments. The AB wall faces −X. Repeat
  with ABC alone for three walls, `11/19/10` and 18 triangles.
- After the joined edit, cast rays down −Y from local Y = 2 on each boat.
  At `(X,Z)=(-0.5,0.25)` hit ABC at Y = 1.08 and sample blue. At
  `(0.5,0.125)` hit ACD at the same height and sample red.
- Save, restart the service and inspect through a new client. Compare exact
  IDs, loops, seam, source digest and bindings. Undo restores the original
  rail and Redo the accepted one with fresh revisions. Reject reversal
  after conflicting topology changes. In a separate run, lose the Apply
  reply and reconcile the original key after restart. Require one extrusion.
- Reject a collapsed edge, a third incident face, a reversed cap, zero
  distance and an unknown ID. Race a second writer and revoke write access
  after planning in separate runs. Compare source, revision, history,
  events and catalog to the state immediately before each rejection.
  Cancel preview and check the same invariants. On a fresh copy, rebind
  only one boat to a duplicate and repeat the edit. Its sibling retains
  the original geometry.
- For the joined edit on the shared source, fail a cook and reject current
  export. Retry and publish. Keep the old world at 12 triangles per rail
  until explicit adoption. Check both placements at 20 triangles per rail.
  At M7 install and cold-launch without source or editor. Compare bounds,
  object picks and colors. Exclude source, drafts, test tools and traces.

## Running editor

Compare full-window screenshots of the running app with [18](../../../design/ui-images/03-assets/18-3d-mesh-face-extrusion.png).
Use the rowboat view for appearance. Compare the isolated textured surface,
mode strip, outline, gizmo, normal distance and Apply state. The toolbar
and optional controls remain illustrative. Follow the
[18 clip](../../../design/ux-videos/03-assets/18-select-mesh-vertices-edges-and-faces.mp4)
through empty and selected Vertex, Edge and Face states around 0–2, 3–5
and 5–8 s. Assert IDs independently of the highlight.

Follow [S05](../../../design/ux-videos/shared/s05-switch-between-scene-and-mesh.mp4)
from the selected boat around 1–2 s through Mesh at 2–6 s and back at
6–8 s. Leave an object name half typed and 0.08 m unapplied. Verify the
name on return. Reopen Mesh, inspect the distance and complete the edit.
Repeat with a CLI edit to the suspended rail and test reconnect. Capture
resume, cancellation, conflict and recovery beyond the clips. Follow
[UI acceptance](../../../../PROGRESS/evidence.md#ui-acceptance) to record
differences and separate interaction results.

Measure p95 pick, drag-to-preview and Apply latency plus peak memory at
the declared profile limit. For a 16,384-triangle limit, try 1,365
disjoint boxes in one source. The connected edit exceeds the limit by
four triangles. Refuse it before allocation and keep Cancel responsive.
Repeat with 1,364 boxes for success. Record thresholds before testing.
Fixture assets, process runs, screenshots and performance results are pending.
