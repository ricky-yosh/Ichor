# Native 2D settings

[Intent](README.md) · [3D settings](matrix.md) · [2D workload](../../../research/surfaces/devices.md)

**Proposed.** Keep the game's logical resolution, camera mapping,
pixel anchors, painter order, masks and readable UI in all three.
A pixel-art project may require the very same atlas and integer scale
throughout. Select only products that preserve those requirements.

| Feature | Fast Preview | Balanced | Final · example Mac target |
| --- | --- | --- | --- |
| Hair and skin on sprites | Authored colours, coverage and baked animation | Add painted directional and thickness masks | Shipped sprite atlas, palette and normal layers |
| Atmosphere | Parallax haze planes | Layered fog masks and moving cloud shadows | Authored layers and selected light masks |
| Water | Clip a tint and split sprites at the waterline | Flow, foam and mirrored layers | Masked ripples and mirrored scenery on named layers |
| Geometry | Batch tiles and use coarse backgrounds | Finer vector curves and background mips | Cooked tile meshes and matching edge padding |
| Streaming | Fetch visible chunks and required neighbour borders first | Prefetch likely art layers along the pan | Packaged atlas pages and the game's visual cache limit |
| Particles | Fewer motes and a reserved warning sprite | More ribbons and batched sprites | Bounded ordered emitters with a warning substitute |
| Lighting | Direct masked lights and polygon shadows | Softer shadow edges and cached spill | Target blocker resolution and direct lighting |
| Destruction and marks | Few visual chips and a masked opening | Layered dust, attached marks and finer edges | Cooked broken tiles, persistent marks and bounded debris |

Never infer depth from sprite order. Keep tile collision, route
clearance, currents, line of sight and authorized cues independent of
the cache. Preserve a moving mark's local anchor through flips.

A pure sprite view marks strand solvers, screen-space skin diffusion
and 3D fog volumes inapplicable. A 3D portrait rendered into that view
receives a separate [3D plan](matrix.md). Account for both views.

[Switch and cache faults](../../../research/presets/tile-switch.md) ·
[Next · Resolve applicable fields](resolution.md)
