# Which neighboring gaps should move up?

[Research index](README.md) · [Apple Silicon protocol](measurement.md)

**Earlier research priorities.** The ranking below records the initial
risks to visibility, collision and saves. Use the current [streaming](../../../PROGRESS/streaming.md),
[water and decals](../../../PROGRESS/surfaces.md) and [fog](../../../PROGRESS/atmosphere.md)
checklists for scope, milestones and proposed tests.

| Rank | Start here | Alternative and evidence that would move it up |
| --- | --- | --- |
| 1. Terrain and world streaming | Keep small maps resident. Give the world authority over cell activation, the asset service over requests and the renderer over GPU residency. [OpenMW preloads cells](https://github.com/OpenMW/openmw/blob/d20ca568d/apps/openmw/mwworld/scene.cpp#L1145-L1200) separately from [terrain LOD](https://github.com/OpenMW/openmw/blob/d20ca568d/components/terrain/quadtreeworld.cpp#L40-L90). | Try cancellable tile/chunk prefetch and coarse parents if resident memory or traversal fails. A culled patch may still support the player. Terrain editing remains a separate authoring question. |
| 2. Decals | Start with ordered 2D overlays or bounded 3D surface marks for impacts and cracks. [Quake III clips mark geometry](https://github.com/id-Software/Quake-III-Arena/blob/master/code/renderer/tr_marks.c#L190-L267). | Project into material passes if curved surfaces need it. Check receiver masks, edge bleed and overlap cost. [Godot limits differ by renderer](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/3d/using_decals.rst#L259-L272). |
| 3. Volumetrics | Start with layered 2D haze and analytic 3D fog. | Add a view-aligned scattering grid if moving lights must illuminate local volumes. Budget history and bandwidth. [Godot documents reprojection trails](https://github.com/godotengine/godot-docs/blob/4.5/tutorials/3d/volumetric_fog.rst#L77-L89). |
| 4. Water | Animate a sprite or surface material with environment reflections. Keep gameplay depth, currents and buoyancy in simulation. | Try a [separate reflection camera](https://github.com/OpenMW/openmw/blob/d20ca568d/apps/openmw/mwrender/water.cpp#L238-L262) if nearby objects must reflect. Require a distinct [fluid comparison](../physics/multiphysics/coupling.md) only for physical interaction. |

These are existing engine techniques. Their priority and combinations in
Ichor are hypotheses. For example, hiding a persistent cracked wall must
not erase its damage even if its decal pool is empty.

## Proposed M6 → M8 test for the top risk

Cross a 4 × 4 grid of 2D rooms or 3D terrain patches, reverse during a
pending load, then teleport back. Compare all resident with a nine-cell
working set and one ring of requested metadata. Inject the same delayed
completion after eviction. Check collision, saved edits, seams and
generation IDs on every crossing. Compare peak bytes, settled bytes after
ten loops, worst transition frame and p95. Isolate decals, fog and water
in later runs.

**Fail** on a stale completion replacing newer data, missing collision
underfoot, an uncovered seam or a transition frame beyond a proposed
16.67 ms maximum, even if p95 passes. Require lower measured residency to justify paging this map.
If the destination is unavailable, hold at the last valid cell and report
wait time separately. A frozen camera cannot count as smooth traversal.
