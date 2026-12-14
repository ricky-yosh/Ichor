# Skin evidence and tradeoffs

[Decision to test](../../architecture/presentation/character-shading/skin.md) · [Comparison plan](fixtures.md)

## Local approximations

A baked shadow or blush is stable on a fixed portrait but follows the
face when a light moves. Prefer baking geometric inputs such as curvature
and thickness for relightable characters. NVIDIA's [FaceWorks SDK](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/README.md#L17-L24)
draws on a demo. Its [pre-integrated response](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/README.md#L59-L65)
uses a [curvature lookup](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/include/GFSDK_FaceWorks.hlsli#L100-L140).
That lookup cannot spread a moving lock's shadow by itself. FaceWorks
also consumes a [wide shadow filter](https://github.com/NVIDIAGameWorks/FaceWorks/blob/1624b67e26b984d393f053fbf2761e5c6207b44e/include/GFSDK_FaceWorks.hlsli#L123-L139)
for colored penumbrae. Check the extra sample cost.

[Filament v1.82.0](https://github.com/google/filament/blob/v1.82.0/shaders/src/surface_shading_model_subsurface.fs#L1-L18) uses a local approximation involving
thickness and view direction. The [occlusion TODO](https://github.com/google/filament/blob/v1.82.0/shaders/src/surface_shading_model_subsurface.fs#L35-L46)
illustrates why the blocked-ear control matters. Start here in complexity
for distant characters, with a separate visibility check.

## Screen diffusion

The authors' [separable SSS demo](https://github.com/iryoku/separable-sss/blob/b2174689ab22d90647825fdbada7bbd08e7e4e49/README.md#L1-L16)
filters in two passes. Compare that cheaper separable kernel with a
profile-sampled filter at matched projected radius. Watch anisotropic
blur around small curved shadows and bandwidth as faces fill the screen.

Unity HDRP exposes [scale and albedo placement](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/diffusion-profile-reference.md#L12-L24),
[thickness remapping](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Documentation~/diffusion-profile-reference.md#L55-L58)
and [irradiance, depth and profile inputs](https://github.com/Unity-Technologies/Graphics/blob/09e812d2cbd497aa507fe67c07319cd9e384388c/Packages/com.unity.render-pipelines.high-definition/Runtime/Material/SubsurfaceScattering/SubsurfaceScattering.compute#L64-L80).
[Blender EEVEE 4.5](https://github.com/blender/blender/blob/v4.5.0/source/blender/draw/engines/eevee/eevee_subsurface.cc#L34-L56)
uses border and object IDs against bleeding. Neither mechanism supplies
missing off-screen samples. Try gated diffusion plus thin transmission
first for dialogue. Compare an expanded viewport and local fallback.
Rejecting taps protects silhouettes but can harden edges. Jitter can
hide sparse sampling in stills and shimmer in motion.

## If geometry still breaks the illusion

- A proposed UV-space irradiance atlas could include hidden surfaces if
  lit independently of the camera. It needs unique charts, seam handling,
  stretch correction and per-character updates even outside the frame.
- NVIDIA's [RTXCR SDK](https://github.com/NVIDIA-RTX/RTXCR/blob/9db7dd36cb322f67f0a4ceb1cb30ba503fd0bd86/docs/RtxcrSssGuide.md#L5-L27) pairs screen diffusion
  with ray-traced single scattering for thin geometry. Its [world-space
  kernel option](https://github.com/NVIDIA-RTX/RTXCR/blob/9db7dd36cb322f67f0a4ceb1cb30ba503fd0bd86/docs/RtxcrSssGuide.md#L51-L57) still needs valid light samples.
  Test the gain on ears against trace cost, geometry updates and noise.
- Use [Cycles random walks](https://github.com/blender/blender/blob/v4.5.0/intern/cycles/kernel/integrator/subsurface_random_walk.h#L18-L49)
  on closed meshes as an offline control. Fit material parameters and
  check convergence. A different transport model can bias the comparison.

[Next · Pin the scenes and references](fixtures.md)
