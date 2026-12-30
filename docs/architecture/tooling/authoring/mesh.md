# Interactive 3D mesh editing

Interactive 3D mesh editing and returning to an unfinished edit from
Scene are approved. The operations, limits and checks below are proposed.
See the [shared edit and publication rules](README.md). The
[mesh guide](../../../../engine/mesh/README.md) describes the implemented
command shapes, element identity and publication path. The acceptance
checks below still require evidence on each target.

[Tools](#source-and-tools) · [UVs and normals](#uvs-and-normals) · [Workspace](#scene-to-mesh-and-back) ·
[Checks](#acceptance) · [Fixture](#mesh-rowboat-v1) · [UI evidence](#running-editor)

## Source and tools

**Target.** One asset can serve many objects, as in [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-meshes-in-unreal-engine).
Show authorized uses and the shared effect before Apply.
Shared edits preserve placement and surface bindings. For an isolated
change, fork the source under a fresh asset ID, map its elements and
rebind only the selected object in the same project edit. Check grants
and delegated scope on each read, write and reversal. Permission to move
an object grants no right to edit its mesh.

**Source.** Preserve original bytes, rights and provenance. The
[OBJ cooker](../../../../engine/content/mesh.blood) loses polygon boundaries
and normal values. Save ordered loops, corner UVs, shading and persistent
vertex, edge and face IDs per asset incarnation. Retain unchanged IDs.
Report fresh and retired IDs and map replacements, including caps. Never
reuse a retired ID for new geometry. Restore selection on rejection.
Flag reimport conflicts without retargeting.

**Select.** Pick the closest [visible element](https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Basics/files/GUID-72C0C337-FBA7-4009-9D91-57D0587A17BA.htm)
of the active kind. Bind hits to the displayed revision, draft, camera
and viewport. Reject stale hits. Break ties by ID. Support keyboard and
box selection, add, subtract, toggle and clear. Show hover, count and
active ID. New modes start empty. Follow [edge loops](https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Modeling/files/GUID-EB713BC6-3402-4BE6-8475-BB9FF53439AA.htm)
through opposite edges at four-edge interior vertices until closure or
ambiguity. Grow face regions across smooth shared edges up to sharp edges.

**Transform.** Expand selected edges or faces to distinct vertices. Move
in local metres. Rotate in degrees or scale by positive factors about the
centroid. Show axis, pivot and units. Base drag and numeric previews on
the same coordinates. Escape restores the pre-gesture draft. Discard
clears it. Only Apply commits a reviewed edit.

**Reshape.** Use [mesh connectivity operations](https://doc.cgal.org/latest/BGL/group__PkgBGLEulerOperations.html)
with an explicit result selection. Check the entire affected neighborhood.

- Split an edge between triangles at an interior fraction. Join the new
  vertex to both opposite corners and select it. Interpolate UVs per side.
- [Weld](https://help.autodesk.com/cloudhelp/2026/ENU/Maya-Modeling/files/GUID-FD1D82F9-7F99-4375-98DB-98D71758CCBD.htm)
  an endpoint to its neighbor. Select the target. Keep its ID, position
  and UVs per island. Remove collapsed incident triangles. Refuse ambiguous
  seam merges and loss of additional faces.
- Connect opposite quad corners and select the new diagonal. Dissolve a
  shared edge into a selected quad only across compatible UVs and shading.
- Delete faces and newly orphaned edges and vertices. Clear removed IDs.
  Fill a triangular or convex quad hole. Select the consistently wound
  new face and preview its projected UVs.

**Extrude.** Follow [Maya’s joined extrusion](https://help.autodesk.com/cloudhelp/2026/ENU/Maya-Modeling/files/GUID-2D20D2B8-4B0D-465C-A244-67A9BC608663.htm).
Move one face or connected coplanar patch along its unit normal. Replace
it with selected caps preserving winding, internal edges and UVs. Bridge
each boundary edge once. Mark walls sharp. Unroll them by cumulative
boundary length and extrusion height. Recheck UVs against the whole mesh.

**Validate.** Separate [topological and geometric tests](https://doc.cgal.org/latest/Polygon_mesh_processing/index.html).
Use triangles and planar convex quads. Require one fan per vertex and
one or two faces per edge with opposite winding on shared edges. Reject
missing or repeated elements, extrusion without a boundary or displacement,
nonfinite values, degeneracy and self-intersections. Reject warped or
concave quads by ID. Offer a diagonal split before deformation. Check
changed triangles against each other and the rest of the source, including
disconnected parts. Use bounds to exclude distant pairs. Allow contact
only on their shared elements. Pin tolerances and limits.

## UVs and normals

Address a UV by face and corner. [Cut or stitch](https://help.autodesk.com/cloudhelp/2026/ENU/Maya-Modeling/files/GUID-578193DB-7EE7-4C60-A26F-9187DF8614A3.htm)
seams explicitly. Move a corner or transform an island with numeric or
drag input. Preview [packing with gutters](https://help.autodesk.com/cloudhelp/2022/ENU/Maya-Modeling/files/GUID-21CFF911-9C21-4019-B676-766ACA3BC889.htm)
at target resolution. Before painting reject missing, out-of-range,
degenerate or overlapping UV triangles, including hidden faces. Check
gutters against the filter footprint. UV edits invalidate paint plans.
Require review before remapping artwork.

Preserve [authored corner normals](https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Modeling/files/GUID-9C257D44-924D-4B3F-ADEF-C71FAA98EAB1.htm).
Set and lock a unit normal. Require explicit unlocking before replacing
it. Compute unlocked normals by area within each smooth fan
before [splitting render vertices at UV seams](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Mesh.RecalculateNormals.html).
After shape, normal or UV changes rebuild [tangents and handedness](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#meshes)
where needed. Reject an undefined tangent basis for normal mapping.

[Cook](../../delivery/content-design.md) quads on diagonal 0–2, rebuild bounds
and picks and check materials. Preserve authored colliders and gameplay.

## Scene to mesh and back

Keep both contexts private to the person and project. Use [personal editor
identities](../canvas-layout.md#vocabulary-and-ownership) in the originating
and destination workspaces. Resume the actual editors, including a detached
view. A layout preset cannot substitute for suspension.

1. **Scene → Edit model.** Retain the selected object and generation, camera,
   layout, focus, tool and unfinished inspector text. Read the source via
   the service. A missing or denied source leaves Scene intact.
2. **Mesh → Scene.** Suspend camera, mode, active and selected IDs, tool,
   pivot, focus, field text, preview and base revisions. Freeze an active
   drag at its last sample as an editable preview. If suspension fails,
   stay in Mesh with the draft intact. Restore Scene with its draft.
   Show committed geometry, publication status and pending work.
   Switching never applies or discards drafts.
3. **Resume.** Verify identities, bindings, grants and revisions. Restore
   the suspended selection, context and unfinished edit exactly on a match.
   Disable Apply offline or without write access. On reconnect require a fresh
   snapshot before redisplay. Ignore obsolete preview replies. Preserve
   pending Apply identities and [reconcile outcomes](README.md#one-edit-through-two-clients)
   before another submission. Compare stale drafts and replan explicitly.
   Never select a replacement object automatically.
   [Purge protected state](../canvas-layout.md) on read loss or user change.

## Acceptance

- `MESH-001` — M4 backend and regular CLI, after AUTHOR-001 and AUTHOR-002. Run
  [mesh-rowboat-v1](#mesh-rowboat-v1) through typed JSON-RPC and a real CLI.
  Inspect bounded selections by ID. Plan transforms, extrusion, topology
  repairs, UV and normal edits. Validate source and binding revisions.
  Check both [shared and forked rails](#one-boat-or-both).
  Compare IDs, attributes, bindings and history after restart,
  Undo and Redo. On denial, error, cancellation or conflict require no write.
- `MESH-002` — M5 backend, after MESH-001 and AUTHOR-002. Load the published
  fixture headlessly. Check CPU ray hits, triangle counts, bounds, normals,
  tangents and UVs on both instances in both ownership cases.
  Check old pins, failed publication
  and explicit adoption. Repeat the cold package check at M7.
- `MESH-WORKSPACE-001` — M6 GUI, after GUI-FOUND-001 and MESH-001.
  Exercise [S05](#scene-to-mesh-and-back) through Scene → Mesh → Scene →
  resume. Compare both selections, working contexts and unfinished edits.
  Repeat mid-drag, with a lost reply and after reconnect, conflicting edits,
  replacement and revocation.
  Require zero writes from the switch and no silent draft loss or retargeting.
  Repeat with [unfinished work](README.md#keep-unfinished-work-in-rune) across workspaces.
  [Kill and reopen](../draft-recovery.md#kill-and-reopen) with two protected drafts.
  Recover only the chosen input. Verify neither edit was applied.
- `MESH-003` — M6 GUI, after MESH-WORKSPACE-001 and MESH-002.
  Exercise [18 in Rune](#running-editor) with pointer and keyboard. Compare
  selections, transforms, extrusion, repairs, UVs and normals with the CLI.
  Test previews, cancellation, errors, colors, Undo, Redo and reopening.

## mesh-rowboat-v1

Pin build, limits, camera and licensed rowboat scene. Two boats 4 m apart
along X share a rail and orientation. Isolate the rail for numeric checks.
Compare positions, UVs and unit normals within `1e-6`.

- Use a closed box in local metres. The upper corners are `A=(-1,1,-0.5)`,
  `B=(-1,1,0.5)`, `C=(1,1,0.5)`, `D=(1,1,-0.5)`. Place matching lower
  corners at Y = 0. Wind five quads outward. Give each a full UV square.
  Set top-left UVs on triangles ABC and ACD to `(0,0) (0,1) (1,1)` and
  `(1,1) (0,0) (0,1)`. Keep AC smooth, other edges sharp.
  Use an unlit 2×2 texture with nearest sampling, red and green above
  blue and white. The overlapping triangles must fail paint validation.
- Begin each transform on a fresh copy. Move A, then separately edge AB
  by +0.1 m in Y. Only selected vertices reach 1.1. After moving A alone,
  check matching normals across AC despite the UV seam. Scale both top
  faces by 0.5 in X and check X = ±0.5 with shared points moved once.
  Rotate all points +90° around Y by the right-hand rule. A reaches
  `(-0.5,1,1)`. Preserve IDs and both object transforms.
- Select the smooth region from ABC. Extrude both triangles by 0.08 m.
  Expect counts `8/13/7 → 12/21/11` for vertices/edges/faces, triangles
  `12 → 20`, maximum Y `1 → 1.08`. Loop from original AB around ABCDA.
  Require four walls, no wall on AC, no hidden base and two selected caps
  with +Y normals and both UV assignments. The AB wall faces −X. Repeat
  with ABC alone for three walls, `11/19/10` and 18 triangles.
- For the joined edit at M5 cast CPU rays along −Y from local Y = 2. On
  each boat at `(X,Z)=(-0.5,0.25)` hit ABC at Y = 1.08, UV `(0.25,0.75)`.
  At `(0.5,0.125)` hit ACD at the same height with UV `(0.25,0.375)`.
- Save and restart. Compare IDs, loops, seam, source digest and bindings
  through a new client. Undo and Redo restore each state at fresh revisions.
  Reject reversal after conflicting topology changes. Lose an Apply reply
  and reconcile its key after restart. Require one extrusion.
- Reject a collapsed edge, third incident face, reversed cap, zero distance,
  unknown ID and nonplanar or concave quad. Add a disconnected closed box
  within X,Z = ±0.2 m and Y = 1.04…1.12 m. The +0.08 m cap crosses its
  sides. Reject the extrusion even with valid local connectivity.
  Race a second writer and revoke
  write access separately. On refusal or cancellation compare unchanged
  source, revision, history, events and catalog.
- Fail a cook and reject current export. Retry and publish. Both rails
  stay at 12 triangles until adoption of 20. At M7 cold-launch the package
  without project or cache. Match bounds, CPU hits and UVs. Repeat rendered
  checks on presentation targets. Exclude editable sources, drafts, test
  tools and traces.

### One boat or both

On fresh copies apply the joined edit once. Editing the shared source
keeps its ID and takes both rails from 12 to 20 triangles after adoption.
Forking gives the first placement a new source and element identities.
After reopening and adoption expect 20 and 12 triangles, with top hits
at 1.08 and 1 m respectively. Preserve the second placement's material
and source hash. Undo the fork and rebind together. Redo and verify the
recorded mapping. Deny copy, source write and rebind separately. Require
no new asset, geometry or binding on each applicable refusal.

### Topology and paint checks

Try dissolving AC across its seam and require rejection. On a fresh box,
set ACD UVs to `(0,0) (1,1) (1,0)` and stitch AC. Run this sequence.
Verify IDs and winding after each step. Old AC IDs never select the new edge.

| Operation | Vertices/edges/faces | Selection |
| --- | --- | --- |
| Split AC in half | 9/16/9 | Midpoint O at (0,1,0) |
| Weld O to A | 8/13/7 | Original A |
| Dissolve AC | 8/12/6 | Quad ABCD |
| Connect A and C | 8/13/7 | Fresh AC |
| Delete ABC | 8/13/6 | Empty |
| Fill ABC | 8/13/7 | Fresh ABC facing +Y |

On a normal-mapped copy lock ABC’s A normal to `(0,0.8,0.6)`. Change
only ACD’s A to UV `(0.875,1)`. Reopen with ABC unchanged. Mirror U on
ACD and require a tangent sign flip. Reject zero normals and collapsed UVs.

For painting, give one boat a dedicated rail, material and texture. Extrude
both faces. Drop each face’s constant axis. Center each island’s bounds at
25 texels/m in a 256×256 atlas. Use 64×64 cells from top left in row order
for five original quads by ID, caps ABC and ACD, then walls AB, BC, CD and DA.
Require ≥4 texels of inset per cell and no overlap. Wall centers AB and BC
map to `(224,96)` and `(32,160)` in texels. Change only AB’s swatch from
black to white. BC stays black. The other boat retains its original rail.

## Running editor

At M6 match blue then red in the rendered top view at the two ray hits.
View each wall head-on. Compare full-window screenshots of the running app
with [18](../../../../PROGRESS/matrix.md#design-18). Match boat framing,
selection mode, outline, extrusion distance and Apply feedback.
Gizmo and snapping controls remain open. Check empty and selected Vertex,
Edge and Face states around 0–2, 3–5 and 5–8 s. Assert IDs independently.

Follow [S05](../../../../PROGRESS/matrix.md#design-s05) from the selected boat
at 1–2 s through Mesh at 2–6 s and back at 6–8 s. Leave a partial name
and 0.08 m unapplied. Check the name on return, resume Mesh and complete
the edit. Switch during a 0.04 m drag and double it on resume. Force a
suspension failure with no workspace change. Switch again with Apply
pending, drop its reply, reconnect and require one receipt and one edit.
Repeat after a CLI edit and reconnect. [Record](../../../../PROGRESS/evidence.md#ui-acceptance)
screenshots, differences and separate interaction results including
resume, cancellation, conflict and recovery beyond the clips.

Measure p95 pick, drag-to-preview and Apply latency plus peak memory at
the declared profile limit. For a 16,384-triangle limit, try 1,365
disjoint boxes in one source. The connected edit exceeds the limit by
four triangles. Refuse it before allocation and keep Cancel responsive.
Repeat with 1,364 boxes for success. Record thresholds before testing.
See the [large source route](../../../../engine/mesh/README.md#large-source-input)
and [process and timing witnesses](../../../../integration/README.md#mesh-at-the-source-limit).
[Linux measurements](../../../../PROGRESS/work.md#linux-dev-continuation)
cover selected CPU and owner paths. Native screenshots, display latency
and target qualification remain open.
