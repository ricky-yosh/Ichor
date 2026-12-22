# Check the device before trusting a timing

[Cost protocol](costs.md) · [Blood probes](../blood-experiment-plan.md) · [Milestones](../../../PROGRESS/character-shading.md)

**Candidate lab configurations only.** Pin CPU, GPU, memory, OS, driver,
build and shader hashes, precision, samples, queues, frames in flight,
display pacing, power mode and thermal state. Capture timestamp resolution,
calibration, disjoint intervals and query overhead. Missing required
timings or memory observations mean incomplete evidence.

## Apple Silicon

For a native Metal trial, query [device family, counter sampling, sample
counts, filtering and ray tracing](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L530-L583).
Compile and exercise the actual attachment formats, blending, fragment
atomics and synchronization. Compare the extra attachment stores and
reloads of screen diffusion with a local material. Stress strand overdraw
and atomic contention. A bounded fragment count alone places no bound
on bandwidth. Keep a raster path without hardware ray tracing.

For example, three full-resolution 32-bit depths at 1920 × 1080 occupy
23.7 MiB before transmittance, resolve targets, padding or view overlap.
Compare measured peak allocations with that arithmetic. Inspect a GPU
capture for tile stores, load actions and unplanned intermediates.

Use the available [timestamp mechanism](https://github.com/apple/game-porting-toolkit/blob/4f42344c90be22112f46becc3fb9687f423f2f88/game-porting-skills/skills/translating-to-metal4-api/references/gpu-queries-and-capabilities.md#L1-L28)
for the tested Metal version. Validate it with empty and known-work
captures. Compare allocated bytes, working-set guidance and process
footprint. [Unified memory and allocation queries](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L346-L356)
cannot establish residency alone. Count shared buffers once and record
pressure, copies and stalls.

## Windows controls

Try D3D12 on the discrete and integrated adapters if qualified. Resolve
[per-queue frequency and clock calibration](https://github.com/MicrosoftDocs/win32/blob/bc82a65f74ef2c4f2f44a3d7db5f7cfebfdc3583/desktop-src/direct3d12/timing.md#L11-L28).
Trace upload and copy queues. Sample local and nonlocal
[usage and OS budget](https://github.com/MicrosoftDocs/sdk-api/blob/656e9656bfaef34dd29cd7ee9e1146aec17e924c/sdk-api-src/content/dxgi1_4/ns-dxgi1_4-dxgi_query_video_memory_info.md#L53-L65)
alongside allocation lifetimes, residency and evictions. Avoid counting
integrated memory twice. Force the cheaper path on every adapter, then
repeat on the actual integrated device under pressure. Record fallback
reasons and the frame of recovery.

A supported API on one OS proves neither a Blood binding nor portability
to a different graphics stack. Requalify each claimed target.

[Next · Sequence tests and decisions](../../../PROGRESS/character-shading.md)
