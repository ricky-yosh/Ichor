# Hair evidence and tradeoffs

[Decision to test](../../architecture/presentation/character-shading/hair.md) · [Comparison plan](fixtures.md)

## Released engine and pipeline code

- [O3DE 2610.0](https://github.com/o3de/o3de/blob/2610.0/Gems/AtomTressFX/Code/Rendering/HairFeatureProcessor.cpp#L49-L69) names both ShortCut and
  per-pixel linked-list passes. Its [parameter update](https://github.com/o3de/o3de/blob/2610.0/Gems/AtomTressFX/Code/Rendering/HairFeatureProcessor.cpp#L240-L247)
  fixes camera distance and passes `updateShadows = false`. That call
  provides no evidence for seamless detail changes or full self-shadowing.
- Unity HDRP documents [layered cards and sorting](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/understand-hair-and-fur.md#L1-L5).
  Its source separately models [pigment and absorption](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Hair/Hair.hlsl#L64-L92),
  [Marschner-style R, TT and TRT paths](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Hair/Hair.hlsl#L688-L809)
  and [dual scattering](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Hair/MultipleScattering/HairMultipleScattering.hlsl#L88-L141).
  One internal reflection in one fiber does not describe light bouncing
  between fibers. The latter estimate depends on [directional strand
  count](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Hair/MultipleScattering/HairMultipleScattering.hlsl#L14-L24).
  Check sensitivity to density and grazing angles on pale and dark locks.

## SDKs and reference implementations

- AMD TressFX shows [two shifted highlights and shadow attenuation](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdfb964e38522fda812bf23169bc5fa603/src/Shaders/TressFXLighting.hlsl#L159-L203).
  Estimating fiber count from the first light depth and spacing is cheap
  in storage. A gap and a solid tuft of equal depth can give the same
  estimate. Try a light-space opacity curve per texel if the fringe shadow
  fails. It costs additional layers, filtering and updates per light.
- [ShortCut](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdfb964e38522fda812bf23169bc5fa603/src/Shaders/TressFXShortCut.hlsl#L79-L111) keeps three front depths and
  aggregates transmittance. It bounds stored depths, while repeated
  rasterization and atomic contention still depend on overdraw. Deep
  layers lose color ordering. [Per-pixel lists](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdfb964e38522fda812bf23169bc5fa603/src/Shaders/TressFXPPLL.hlsl#L80-L99)
  retain fragments for sorting but can exhaust the pool and still have
  [resolve limits](https://github.com/GPUOpen-Effects/TressFX/blob/ba0bdacdfb964e38522fda812bf23169bc5fa603/src/Shaders/TressFXPPLL.hlsl#L187-L203). Force saturation before
  accepting either. Neither gives light-space visibility for free.
- [PBRT's fiber evaluation](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/src/pbrt/bxdfs.cpp#L303-L365) is a candidate reference
  for angle sweeps. NVIDIA describes the [Marschner and Chiang lineage](https://github.com/NVIDIA-RTX/RTXCR/blob/9db7dd36cb322f67f0a4ceb1cb30ba503fd0bd86/docs/RtxcrHairGuide.md#L12-L16).
  Its [RTXCR guide](https://github.com/NVIDIA-RTX/RTXCR/blob/9db7dd36cb322f67f0a4ceb1cb30ba503fd0bd86/docs/RtxcrHairGuide.md#L30-L47)
  trades highlight detail for less noise by averaging across a fiber.
  These model comparisons establish no interactive frame budget.

**Try first** cards with shifted highlights for the crowd, then bounded
strand visibility and richer lobes independently. Prefer the simpler path
where [motion, color and cost](checks.md) pass. Keep fragment lists as a
comparison until they show a visible win under a hard memory limit.

[Next · Compare skin mechanisms](skin.md)
