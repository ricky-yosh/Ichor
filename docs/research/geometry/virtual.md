# What shipped with Nanite?

[Decision table](README.md) · [Ichor experiment](../../architecture/presentation/geometry/virtual.md)

## Engine design and shipped game

Karis, Stubbe and Wihlidal's [SIGGRAPH 2021 course](https://advances.realtimerendering.com/s2021/)
explains the original UE5 design. In [Nanite, a Deep Dive](https://github.com/152056239/NaniteInUE5.5.4/blob/0115411e490a611aac2da3e19cd8b8790d38ad08/Karis_Nanite_SIGGRAPH_Advances_2021_final.pdf),
PDF pages 31–46 group and simplify adjacent clusters to avoid cracks.
Pages 75–77 explain the previous-depth test and current-depth retest.
Pages 124–127 keep root data and traversal metadata available, prioritize
missing pages and handle dependencies. Page 132 shows how independent
quantization can reopen seams between modular pieces.

Wihlidal's [GPU-driven materials talk](https://github.com/152056239/NaniteInUE5.5.4/blob/0115411e490a611aac2da3e19cd8b8790d38ad08/Nanite%2BGPU%2BDriven%2BMaterials.pdf),
pages 27–30 and 50–51, distinguishes the UE 5.1 programmable raster
path from the earlier limits. Masking and vertex offsets for wind
mattered. The Medieval Game conversion was a demonstration. Epic
reports shipping Nanite for grass, trees, landscape, buildings and many
props in [Fortnite Chapter 4](https://www.unrealengine.com/en-US/blog/fortnite-chapter-4-launches-with-unreal-engine-5-1).
These are author accounts. PDF links point to inspected archive copies.

This supports programmable raster for that game's foliage requirements,
including alpha masks and wind through world position offsets. It gives
no general result for skeletal animation, morphs, terrain editing or
performance on Ichor devices.

## Inspectable experiments

- [meshoptimizer's demo](https://github.com/zeux/meshoptimizer/blob/67a14bf4845963b35b67f857234ab3baf62260d9/demo/nanite.cpp#L23-L83)
  tests projected error on a hierarchy. This isolates detail selection
  from disk, eviction and upload.
- NVIDIA's [Vulkan sample](https://github.com/nvpro-samples/vk_lod_clusters/blob/5da505b45074243de8656f8f05ae63b64cec2211/README.md#L1-L39)
  separates rasterization and ray tracing and streams from RAM to VRAM.
  Its [group residency](https://github.com/nvpro-samples/vk_lod_clusters/blob/5da505b45074243de8656f8f05ae63b64cec2211/docs/streaming.md#L5-L33)
  and [two-pass visibility](https://github.com/nvpro-samples/vk_lod_clusters/blob/5da505b45074243de8656f8f05ae63b64cec2211/docs/raster_twopass_culling.md#L29-L66)
  are useful controls. They leave cold storage, Metal and Blood open.

An expensive streaming path earns nothing if partitioned conventional
meshes already fit and the dominant cost is shading. Measure build,
package and fallback duplication alongside runtime gains.

[Next · Native device evidence](devices.md)
