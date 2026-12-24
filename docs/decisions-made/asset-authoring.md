# Author terrain, meshes, sprites, textures and cinematics

**D-ASSET-AUTHORING · Approved product scope, 24 December 2026.**
These five workflows and the scene–mesh round trip are required. The
[design catalog](../design/README.md) illustrates them. The proposed
algorithms, formats, controls and layouts remain open to refinement.

- **11 · [Sculpt terrain](../architecture/tooling/authoring/terrain.md).**
  Shape precise ground across streamed boundaries. Save and revisit the
  work. Rendering and collision must agree about the playable surface.
- **18 · [Edit a 3D mesh interactively](../architecture/tooling/authoring/mesh.md).**
  Select and reshape elements, including extrusion. Keep topology,
  normals, UVs and shared or individual ownership intelligible.
  **[S05](../architecture/tooling/authoring/mesh.md#scene-to-mesh-and-back) is required.**
  Move from Scene to Mesh, back to Scene and into Mesh again with both
  selections, working contexts and unfinished edits preserved.
- **19 · [Edit sprites](../architecture/tooling/authoring/sprite.md).**
  Work at pixel precision with selections, palette, transparency, layers
  and timed frames. Keep the editable work through asset exchange and play.
- **20 · [Paint textures](../architecture/tooling/authoring/texture.md).**
  Paint the selected surface across UV seams and material channels.
  Recover and revise the source behind the result in play.
- **29 · [Sequence cinematics](../architecture/tooling/authoring/cinematics.md).**
  Direct shots, cut between cameras and synchronize animation with audio.
  Scrub privately and reproduce the chosen timing at runtime.

A flat import or a rendered preview alone loses the decisions needed for
the next edit. Keep versioned sources and reversible changes even though
they cost storage, validation and rebuild time. Use the [shared service
and CLI first](engine-control.md), then the [native editor](native-storage-and-ui.md#editor).
Prove the [whole journey](../architecture/tooling/authoring/README.md)
through a cold game launch. The [neighboring studies](../architecture/decision-queue.md#authoring-review)
need separate review. This decision claims no implementation, device support
or gate approval.
