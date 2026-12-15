# What a device must prove

[Geometry choices](virtual.md) · [Cost protocol](costs.md) · [Blood experiments](../blood-experiment-plan.md)

**Evidence boundary.** Apple's Metal headers expose
[family and counter queries](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L530-L559)
and [indexed indirect and mesh draws](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLRenderCommandEncoder.hpp#L162-L171).
These are distinct paths. Recheck [Epic's macOS requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine?application_version=5.6)
for any UE comparison. Only a [third-party archive of the UE 5.6 table](https://github.com/yarnovo/unreal-engine-knowledge-graph-mcp/blob/e91f715a0456ce2b40ac7ee4fcf1445d4cc5807b/sources/docs/documentation_zh-cn_unreal-engine_macos-development-requirements-for-unreal-engine.md#L87-L91)
was available for this review. It lists M2+ beta support for Nanite and
Virtual Shadow Maps. Neither a mesh API nor another engine's support
floor qualifies an Ichor path.

## Proposed native probes

1. Start with CPU selection and ordinary indexed instancing. Remove
   optional features in turn and verify the declared conventional assets
   and a useful diagnostic on the actual device.
2. Exercise storage buffers, compute compaction, indirect argument limits,
   barriers, depth sampling, multiview queues, readback and counter
   calibration. Overflow a draw or traversal buffer. Require a conservative
   retry or fallback, never silent truncation.
3. Separately test mesh threadgroup payloads and limits. For a hybrid
   raster experiment test the exact atomic format and width under
   contention, depth ties, masked coverage, derivatives, velocity and
   antialiasing. Count extra tile stores and reloads on Apple Silicon.
4. Force memory pressure, delayed upload, reload and device loss. Validate
   leases through the last fence. Repeat on a discrete GPU with transfers
   measured separately and on the weakest proposed conventional target.

Blood must qualify ownership, ABI and callback lifetimes, jobs, asset
schemas, reload, viewport, device errors and clocks. A successful build
or a `null` graph cannot qualify pixels, indirect submission or residency.
Unmeasurable required lanes stay incomplete.

[Next · Freeze a fair comparison](fixtures.md)
