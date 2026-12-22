# Measure both fixtures through the last fence

[Shore](shoreline.md) · [Gate](marks.md) · [Controls](controls.md) · [Performance rules](../../architecture/performance-design.md)

**Proposed test limits. No measurements.** Start on Apple Silicon,
16 GB M2 Mac mini, native arm64 release, Metal if qualified, fixed AA,
1920 × 1080 at 60 Hz. Repeat on the intended minimum device with its
own approved limits. Pin build, OS, storage, thermal state, hashes,
camera, viewport, lights, waves, filters, caps, queues and fallback.
Keep separate records per technique, dimension and view count.

| Case | GPU p95 per active pass group in ms | Peak feature allocations |
| --- | --- | ---: |
| A | Waves and foam 0.4, reflection including extra scene draws 1.0, surface and refraction 0.7, underwater integration 0.5 | 160 MiB |
| B | Cull and bin 0.2, projection and blending 0.5, attached draws 0.3, atlas updates and transfers 0.3 | 64 MiB |

Follow the [streaming protocol](../streaming/protocol.md) for controlled
versus real arrivals, cold starts, 30 randomized warm pairs, unpaced
completion and paced misses. Compare one change at a time. Instrument
separately. For each event subtract the uninterrupted control's frame
interval at the same tick and view. Preload cell products or retain
them across withdrawal in the control, preserving logical visibility.
For switches hold the prior setting in the control. For the eight-slot
overflow case the candidate submits all 64 stamps and must record 58
evictions. The control submits only IDs 59–64. Keep both cues in each
run. Separate the submission spike from steady-state drawing.

- Record CPU tick, build, upload and submission, calibrated GPU intervals
  by pass and their union, waits and [streaming latencies](../streaming/costs.md).
  Report fused enclosing costs and matched feature-off deltas. Metal
  [command buffer times](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLCommandBuffer.hpp#L127-L133) alone cannot prove pass
  costs. Check [counter support](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L549-L559). Missing required
  samples are incomplete.
- Report p50/p95/p99/max. Fail a median run p95 above the listed
  group limit or 16.67 ms for whole frames. Across all warm unpaced
  runs fail any interval over 25 ms or paired increase over 4 ms from
  event request through final cleanup. Record both worst frames,
  ticks, causes, cold maxima and injected stalls separately.
- Count [shared backing](https://github.com/apple/metal-cpp/blob/8cdde68ae36a636c84cbb48ebcbc8f3b60251ea0/Metal/MTLDevice.hpp#L346-L356) once. Include renderer,
  CPU records, staging, history, old and new products. Record peak,
  settled bytes, residency and process footprint. Fail a peak over cap
  or undeclared growth after ten cycles.

[Next · Measure the combined frame separately](measurement.md) · [Quality controls](quality.md)
