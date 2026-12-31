# Editing a mesh source

Use the [source service](../../docs/architecture/tooling/authoring/README.md)
to inspect, plan, apply or reverse edits. The [command schemas](commands.blood)
are shared by the service and Rune. Discover them with `control.discover`
for `author.source.plan`. The regular CLI and the socket take the same
parameters. The [process fixture](../../integration/mesh_tests.blood)
shows both routes on the same project.

## Large source input

When one request cannot hold the initial mesh, stage the UTF-8 bytes
of one `mesh.create` object in order as verified source blocks.
Use `source.create`, the indexed `source.block` tokens and
`{"op":"mesh.import","format":"mesh.create/1"}` in the same gesture.
The [reader](../author/mesh_import.blood) accepts at most 4 MiB and
uses the normal topology checks. Existing geometry rejects replacement
blocks. Inspect the compact plan, then apply as the same writer and
profile. [Exercise both clients](../../integration/mesh_limit_tests.blood).

Version 1 [omits default flags](storage.blood) only when the full
encoding would exceed 4 MiB. A missing `sharp` means true. Missing
`locked` and `seam` mean false. IDs, nondefault flags, normals and
source size limits still apply on Undo and Redo.

## A first edit

Inspect the object and its mesh first. Keep the project, scene, object
generation, catalog, content generation and source revision from that read.
For a large source, collect consecutive `author.source.read` pages at the
inspected source revision before using any elements. An element belongs to
one asset ID, creation revision and kind. A newly created asset with the same
name can have a different vertex 1.

Here is the `commands` array for a new rail on an existing object named
`root`. The origin and permissions must describe your actual asset.

```json
[
  {"op":"source.create","kind":"mesh","name":"Rail","license":"CC0","notice":"Ichor test rail","placements":["root"]},
  {"op":"mesh.box","min":[-1,0,-0.5],"max":[1,1,0.5]}
]
```

For a tapered harbor post, replace `mesh.box` with `mesh.profile`. Profile
samples are `[height_m, radius_m]` pairs in strictly ascending Y order.
Segments are bounded to 3…128 and both cap flags are explicit. The generated
quads and cap triangles use ordinary persistent vertex, edge and face IDs,
so subsequent inspection, selection, edits, Undo and publication use the same
source APIs as hand-authored meshes.

```json
[
  {"op":"source.create","kind":"mesh","name":"Harbor post","license":"CC0","notice":"Ichor sample","placements":["root"]},
  {"op":"mesh.profile","profile":[[0.0,0.34],[0.18,0.34],[0.22,0.28],[1.75,0.20],[1.82,0.16]],"segments":12,"cap_bottom":true,"cap_top":true}
]
```

The side surface has one quad per segment and profile interval. UV U runs
around the post with a seam at the first longitudinal edge; V follows height
from zero to one. Shading is smooth around the post and keeps the profile
creases sharp. Each cap is a UV-mapped triangle fan with outward winding.
The top cap starts selected when present, ready for a group extrusion.
Omit both caps by setting their flags to false for a hollow tube.
The command rejects nonfinite or nonpositive radii, unordered or repeated
heights, and meshes over the existing triangle limit without changing source
state.

For a new asset choose a fresh `asset_id`, set `source_revision` to 0,
`schema` to 1 and `scope` to `shared`. Include the pinned `project_id`,
`scene_id`, `expected_revision`, `content_generation` and `catalog`.
Review the plan, then submit the same input with the returned digest and
a fresh idempotency key to `author.source.apply` as the same writer. Keep the
receipt. If the reply is lost, reconcile that key before submitting again.

Inspect the saved rail. The split top has two triangles, faces 6 and 7.
To raise both by 8 cm on every placement, plan with `scope` set to `shared`
and use the newly inspected revisions.

```json
[{"op":"mesh.extrude","faces":[6,7],"distance_m":0.08}]
```

To raise only the first boat's rail, keep the original asset in the request,
choose `scope` of `fork` and use this array instead.

```json
[
  {"op":"source.fork","asset_id":"port","object_id":"root"},
  {"op":"mesh.extrude","faces":[6,7],"distance_m":0.08}
]
```

A fork copies existing local IDs into the new asset. On this fresh rail,
both versions of the edit replace faces 6 and 7 with caps 8 and 9 and add
four walls. Inspect `data.change` for the result selection, replacements,
retired IDs and start of each allocation range. The corresponding `next_*`
counter is the exclusive upper bound. Undo restores the original elements
and preserves the high water marks for subsequent edits.

## Working in Rune

From Scene select a placed mesh and choose **Edit model**. Keep partial
inspector text in Scene while editing the mesh. Switch among Vertex, Edge
and Face, pick the surface, or use **Next** to walk the IDs. A drag started
off the mesh selects visible elements within a box. **Smooth region** stops at
sharp edges. **Edge loop** follows the opposite edge until the path closes
or reaches an ambiguous junction.

Use **Extrude** with a signed distance in metres. Move, rotate and scale
act on distinct selected vertices about their centroid. Enter local metres,
degrees or a positive factor. A vertical drag changes the same numeric field.
Escape restores the input from before a drag. **Back to Scene** freezes the
last drag sample without applying it. Reopen the same object to resume.
Check the authorized uses and choose shared or fork before review. Review
and Apply are separate actions. Stage and publish the saved source to make
a new product available to play. An older running world retains its pin.

If another writer changes the source, inspect the current version. Replan
explicitly only after checking that the original element IDs still describe
the intended operation. Replacement objects and recreated assets require a
fresh selection. A denied read clears the protected view.

## Topology, shading and limits

- `mesh.create` takes `positions` in local metres and `polygons` of three
  or four ordered corners. Each corner names a 1-based `vertex` and numeric
  `u` and `v`. The top left is (0, 0). Quads must be planar and convex.
  Connect opposite corners before a change that would warp a quad.
- Each edge belongs to one or two faces and each vertex to one connected
  fan. Adjacent windings must agree. Intersections with disconnected parts
  are checked too. An extrusion needs a connected coplanar patch with a
  boundary and nonzero displacement. Quads cook on diagonal 0–2.
- Split and weld work on triangle neighborhoods. A compatible diagonal
  can dissolve into a quad. To dissolve a UV seam, match both endpoint
  assignments in one **Face UVs** edit with `mesh.uv_face`, then stitch
  using `mesh.seam` with
  `enabled` set to false. Deletion removes orphaned elements. Fill takes an
  ordered triangular or convex quad boundary.
- `mesh.normal` locks a unit vector at a face and vertex. Use `mesh.unlock`
  before replacing it. Smooth fans share area-weighted directions across
  UV seams. Cooking retains the face ID and corner normal and rebuilds
  the tangent frame from UVs. Legacy OBJ geometry keeps flat shading.
- **UV island** takes five numbers in a JSON array. Enter offsets U and V,
  scale factors U and V and the angle in degrees. Each island transforms
  about (0.5, 0.5) until a seam. **Mirror U** uses `[0,0,-1,1,0]`.
- `mesh.pack` projects each face separately. The fixture uses 25 texels per
  metre, a 256-pixel atlas and a four-texel gutter. Check the remapping
  before using old artwork. A textured mesh can have overlapping UVs.
  Painting requires the [stricter overlap and gutter checks](shading.blood).
- Source version 1 uses coordinates up to 1,000,000 metres in magnitude
  and at most 16,384 triangles after triangulation. The service's encoded
  request and source limits apply independently. See [geometry](geometry.blood)
  and [topology](topology.blood) for numeric tolerances and error IDs.

See [mesh-rowboat-v1](../../docs/architecture/tooling/authoring/mesh.md#mesh-rowboat-v1)
for the numeric checks and the separate running-editor acceptance procedure.
