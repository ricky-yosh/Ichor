# A seam can fail three different tests

[Choices](README.md) · [Edge rules](../../architecture/runtime/streaming/seams.md)

## Released techniques

- **Contact.** Box2D 3.1 explains [false internal normals](https://github.com/erincatto/box2d/blob/d5935a7a1853eb0f4aca92b369f37929d02c7e11/docs/collision.md#L151-L178)
  and [joining chains in scrolling worlds](https://github.com/erincatto/box2d/blob/d5935a7a1853eb0f4aca92b369f37929d02c7e11/docs/simulation.md#L895-L904).
  Adjacent vertices supply context. Test one-way winding, edge ownership
  and reversed travel for each 2D adapter. Its overlap count is specific
  to that representation.
- **Appearance.** OpenMW compares [neighbouring levels](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/components/terrain/quadtreeworld.cpp#L334-L367)
  and [generates transition indices](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/components/terrain/buffercache.cpp#L70-L104).
  Cesium Native [adds terrain skirts](https://github.com/CesiumGS/cesium-native/blob/288d9147a8ef4772564e0101deda643dac61b8bb/CesiumQuantizedMeshTerrain/src/QuantizedMeshLoader.cpp#L384-L450).
  Skirts need less neighbour coordination but can cover real openings
  and cannot repair missing physics.
- **Connectivity.** Detour connects [external tile links](https://github.com/recastnavigation/recastnavigation/blob/6dc1667f580357e8a2154c28b7867bea7e8ad3a7/Detour/Source/DetourNavMesh.cpp#L1023-L1057)
  and [disconnects neighbours on removal](https://github.com/recastnavigation/recastnavigation/blob/6dc1667f580357e8a2154c28b7867bea7e8ad3a7/Detour/Source/DetourNavMesh.cpp#L1271-L1297).
  The [Recast demo](https://github.com/recastnavigation/recastnavigation/blob/6dc1667f580357e8a2154c28b7867bea7e8ad3a7/RecastDemo/Source/Sample_TileMesh.cpp#L823-L860)
  pads the bake relative to walkable radius. Test actual traversal,
  both directions where allowed, plus a blocked edge. Baking a border
  alone proves none of these.

## Large coordinates

Just above 2²⁰ metres, adjacent binary32 positions differ by
2^(20−23) = 0.125 m. Adding a centimetre before converting to local
coordinates can lose the entire change. Repeat [the same crossing](crossing.md)
near zero and far away with a small offset.

Godot describes [double precision and origin shifting](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/physics/large_world_coordinates.rst#L115-L149)
and a [2D rendering exception](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/physics/large_world_coordinates.rst#L6-L11).
Jolt's [large-world mode](https://github.com/jrouwe/JoltPhysics/blob/0373ec0dd762e4bc2f6acdb08371ee84fa23c6db/Docs/Architecture.md#L618-L630)
combines double positions with relative query results and a float broad
phase. Compare local conversion against wider positions on real adapters.
Count rebase spikes, memory, query drift and broad-phase work. Neither
strategy removes the need for signed world keys.

[Next · Pressure and eviction](lifetime.md)
