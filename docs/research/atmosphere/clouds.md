# Cloud layers, profiles and fly-through volumes

[Front design](../../architecture/presentation/atmosphere/clouds.md) · [Shadow test](front.md)

## What Guerrilla shipped

Andrew Schneider's [Nubis³, SIGGRAPH 2023](https://advances.realtimerendering.com/s2023/Nubis%20Cubed%20%28Advances%202023%29.pdf)
describes several generations. Page numbers below use the [inspected
speaker-notes copy](https://github.com/Pentalimbed/cloud-render/blob/0c5307c8cd408b0874c43505e2fbf834eac0f297/ref/Nubis%20Cubed.pdf), counting the cover.

- **Earlier Decima work** (pp. 10–16, 40, 53) reconstructs 3D density
  from authored 2D fields. Vertical profiles and bounded envelopes
  address different shapes. The *Horizon Forbidden West* superstorm
  precedes the voxel prototype.
- **Burning Shores** (pp. 66–73, 85–87, 198, 218) brought immersive
  voxel clouds into the shipped world. Artists combined shapes offline.
  The renderer added detail to a coarser profile derived from signed
  distance. The comparison on p. 198 distinguishes apparent movement
  from evolving weather. A flyable cloud need not simulate a storm.
- **Author measurement** (pp. 182–184). One cloud example dropped
  from 4 ms at 960 × 540 to 2.1 ms with a 480 × 270 near pass and a
  higher-resolution far pass. Sharp features showed more pixelation.
  These figures cover a specific cloud workload, with no Ichor reproduction.

## What to compare

Unity HDRP documents [layer wind and projected shadows](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/cloud-layer-volume-override-reference.md#L31-L39)
and [cloud maps, shaping and erosion](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/understand-clouds.md#L14-L29).
Wicked Engine v0.72.156 samples weather for [visible density](https://github.com/turanszkij/WickedEngine/blob/v0.72.156/WickedEngine/shaders/volumetricCloud_renderCS.hlsl#L208-L223)
and [sunward shadow integration](https://github.com/turanszkij/WickedEngine/blob/v0.72.156/WickedEngine/shaders/volumetricCloud_shadow_renderCS.hlsl#L32-L68).
Both are implementation precedents. Alignment still needs measurement.

Start with a moving layer for distant coverage. It can cast shadows
cheaply but flattens in side views. Compare profile-based volumes for
fronts, parallax and changing light. Thin steps miss wisps if spaced
too far apart. Test adaptive stepping and conservative empty-space
skips. Reserve authored voxels for navigable shapes that profiles cannot
represent. Include authoring, streaming and peak residency in the choice.

[Next · Measure a moving front](front.md)
