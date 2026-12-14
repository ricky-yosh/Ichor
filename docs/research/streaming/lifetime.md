# Which bytes can actually be reused?

[Choices](README.md) · [Admission policy](../../architecture/runtime/streaming/residency.md) · [Measurements](costs.md)

## Cache limits and queue limits

OpenMW 0.49 [checks preload count and age](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwworld/cellpreloader.cpp#L258-L288)
before aborting an old job or skipping a new request. This limits
speculation cheaply. Equal cell counts can hide very different byte
costs. Cesium Native controls [concurrent loads and prefetch](https://github.com/CesiumGS/cesium-native/blob/288d9147a8ef4772564e0101deda643dac61b8bb/Cesium3DTilesSelection/include/Cesium3DTilesSelection/TilesetOptions.h#L99-L119).
Its [cache target](https://github.com/CesiumGS/cesium-native/blob/288d9147a8ef4772564e0101deda643dac61b8bb/Cesium3DTilesSelection/include/Cesium3DTilesSelection/TilesetOptions.h#L193-L202)
explicitly permits required render tiles to exceed the target. A cache
goal alone cannot guarantee enough room for both endpoints of a trip.

Godot's [threaded resource getter](https://github.com/godotengine/godot/blob/4.5-stable/doc/classes/ResourceLoader.xml#L110-L126)
can still block its caller. Microsoft's [DirectStorage guidance](https://github.com/microsoft/DirectStorage/blob/1a68f632f0c88cb69d393b02343d0f5bddc932a7/Docs/DeveloperGuidance.md#L144-L162)
illustrates compressed and uncompressed staging constraints on that API.
Keep I/O replaceable. Bound scratch, completion work and queue depth
separately even on fast storage.

## Ichor comparison

Run [the redirect](teleport.md) and [repeat visits](return.md) with identical
pins, workload and limits. Compare oldest eligible entry first with
eviction by reclaimable bytes relative to expected reuse and reload cost.
The latter can recover space with fewer reads but spends CPU estimating
the wrong future on a sudden reversal. Count stalls, cancellations still
holding bytes, cache hits, wasted reads and per-owner wait time.

On Apple Silicon query [allocation and unified memory](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L346-L356),
[working-set guidance and counter support](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L530-L559)
and [completion and GPU times](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLCommandBuffer.hpp#L128-L141).
These headers establish API surface only. Record process footprint,
actual pressure and retirement delays separately. Never add two views of
the same shared allocation or treat a recommendation as a hard process cap.

[Next · Preserve changes](storage.md)
