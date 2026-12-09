# Performance budgets and observability

**Proposal, not measured results or hardware promises.** Use both approved [reference game genres](../decisions-made/game-targets.md) and the existing [physics benchmark plan](../research/physics/evaluation/benchmark.md). Do not choose a dependency on the basis of vendor throughput numbers or incomparable demos.

## Evidence and approaches

Primary references are evaluation leads, not freshly retrieved in this pass (external retrieval was restricted).

| Precedent | Relevant approach | Tradeoff |
| --- | --- | --- |
| [Perfetto trace format](https://perfetto.dev/docs/getting-started/other-formats) | Correlated timeline events and counters | Instrumentation overhead and clock correlation need measurement |
| [Tracy profiler](https://github.com/wolfpld/tracy) | CPU zones, GPU and allocation profiling | Binding cost, capture overhead and platform coverage |
| [Vulkan timestamp queries](https://docs.vulkan.org/spec/latest/chapters/queries.html) | GPU-side timings rather than CPU submission durations | Backend-dependent timestamp support and delayed results |
| [WebGPU query sets](https://www.w3.org/TR/webgpu/#queryset) | Capability-scoped timestamp instrumentation | Feature availability and query resolution overhead |
| [Google Benchmark user guide](https://google.github.io/benchmark/user_guide.html) | Repeated measurements and controlled microbenchmarks | Synthetic throughput misses whole-frame contention and latency |

Prefer traceable aggregate metrics and opt-in detailed captures over continuous expensive profiling. Keep CPU and GPU timelines independent until calibrated. Evaluate sampling, instrumented zones, and adaptive trace capture; decide instrumentation implementation only after Blood timing and threading evidence. Expose structured metrics to tools, not just GUI charts.

## Reference budget worksheet

Every target profile sets a fixed simulation rate, presentation goal, memory ceiling, content/scene scale and quality tier. For illustration only, 60 Hz presentation has 16.67 ms per frame, and 60 simulation ticks/s has 16.67 ms per tick. They are different deadlines: concurrent CPU/GPU stages and multiple catch-up ticks cannot be represented by summing all timings. A throughput target is not a latency guarantee.

| Budget | Report | Fixture |
| --- | --- | --- |
| CPU simulation | Tick p50/p95/p99, catch-up count, system critical path, jobs/worker saturation | 2D crowded room and 3D animated environment |
| CPU presentation/GPU | Frame p50/p95/p99, missed deadlines, GPU pass timings, render scale, upload stalls | Fixed camera plus scripted movement; identical quality tier |
| Memory | Peak and steady working set, allocations/tick, resident textures/buffers, streaming churn | Load, traverse, unload, repeat |
| Latency | Input-to-simulation tick and input-to-present when measurable; tool edit acknowledgement and visibility separately | Recorded input and edit streams |
| Content/tools | Cold/warm import and load, cache hit rate, package size, edit/undo throughput | Shared assets, dependency fan-out and large scene |
| Headless | Ticks/s, real-time deadline misses and state digest correctness | Same scripted input with rendering disabled |

Run release builds with fixed seeds, asset versions, quality settings, device/driver, warm-up, repeat count and clock policy recorded. Compare distributions, not one best run; report confidence/noise and exclude warmup by an explicit policy. Track both baseline and worst-case scenarios (streaming transition, burst spawn, shader warmup). Never hide regressions by silently changing quality or test workload. No numerical budgets beyond illustrative timing math until target and workload sizes are agreed.

## Future contract tests

| ID | Check |
| --- | --- |
| PERF-01 | A benchmark report includes configuration, fixture version, build ID, adapter versions, device and raw samples. |
| PERF-02 | Identical workload and settings compare against a pinned baseline using documented variance and regression thresholds. |
| PERF-03 | Timing distinguishes simulation, render extraction/submission and GPU completion; every timestamp records its clock domain, calibration/resolution, queue/device, and availability. Unsupported measurements are marked unavailable and excluded from cross-adapter regression comparisons. |
| PERF-04 | Repeated load/unload settles within the agreed steady-state memory bound; resource counts return to baseline except declared caches. |
| PERF-05 | Enabling telemetry preserves simulation contract and reports capture overhead; expensive capture is bounded and opt-in. |
| PERF-06 | A quality fallback names the changed setting and is reported separately from baseline quality results. |

**Unresolved:** first device class and budgets, representative scene scales, acceptable variance, profiling format/retention and Blood integration. Pair fixture selection with [platform qualification](delivery/qualification-design.md).

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../research/architecture-evidence.md).
