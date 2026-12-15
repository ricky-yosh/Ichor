# What extra water detail buys

[Target](../../architecture/presentation/surfaces/water.md) · [Crossing](shoreline.md) · [Costs](costs.md)

## Evidence

- **Shipped game.** Quake III samples [contents at different heights](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/game/bg_pmove.c#L1205-L1238)
  and has [water movement](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/game/bg_pmove.c#L471-L530). This supports a
  gameplay query, with no claim about floating hulls.
- **Released engine.** OpenMW offers [simple water or reflection and optional refraction cameras](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwrender/water.cpp#L536-L566).
  Its [shader](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/files/shaders/compatibility/water.frag#L141-L155) uses Fresnel and damps distortion
  in shallow water. [Texture size](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/docs/source/reference/modding/settings/water.rst#L25-L39) trades detail for work.
- **Engine documentation.** Unity HDRP separates [ripples, agitation and swell](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/water-water-system-simulation.md#L26-L39)
  and [analytic and volumetric underwater views](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/water-underwater-view.md#L3-L17).
  Its [current map](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/water-create-a-current-in-the-water-system.md#L1-L5) can steer waves at constant speed.
  That cannot describe a still eddy for swimming. Its [limitations](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/water-capabilities-of-the-water-system.md#L44-L56)
  motivate temporal and stacked-transparency tests.
- **Reference implementation.** Crest exposes [FFT and Gerstner waves](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/docs/user/waves.rst#L14-L19),
  [mesh patches](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanBuilder.cs#L18-L37), [depth-driven foam](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/docs/user/water-appearance.rst#L445-L450)
  and [asynchronous queries](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/docs/user/collision-shape-and-buoyancy-physics.rst#L31-L57). A late result cannot
  establish current-tick buoyancy. No Ichor binding or timing follows.
- **Native 2D.** Godot documents [overlapping screen reads](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/shaders/screen-reading_shaders.rst#L91-L103)
  using the same source and [undefined reads outside the copy](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/shaders/screen-reading_shaders.rst#L142-L147).
  For sprite refraction, budget an explicit copy with distortion padding
  or stay with masked layers.

## Comparisons to run

| Need | Pay for detail selectively |
| --- | --- |
| Stylized pond | Painted depth and a sky probe avoid another view. Screen samples recover nearby detail but miss hidden objects. Compare a clipped half-resolution reflection for a nearby calm surface. Price another visibility and lighting pass. A single plane misplaces steep waves. |
| River or lake | Compare scrolling normals with directed flow and depth foam on the same bend and inlet. Distort valid submerged samples only. Test analytic absorption against shadowed volumes when backlighting matters. Watch fill, bandwidth and trails. |
| Ocean | Compare a small directional wave sum with multi-band inverse FFT on identical rings, wind, energy and view distance. Measure repetition, horizon shimmer, transform and history costs. Neither solves breaking surf or conserves river discharge. |

Keep [two-way fluids](../physics/multiphysics/coupling.md) separate.
[Next · Compare marks](decals.md)
