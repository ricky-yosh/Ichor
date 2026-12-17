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

The [candidate devices and workloads](../research/surfaces/devices.md)
apply this worksheet to two ordinary games and a [combined stress scene](../research/surfaces/combined.md).
The [trial limits](../research/surfaces/measurement.md) await prototype
measurements and profile review.

Pin the simulation clock, memory ceiling and workload for each profile.
For rendered profiles pin [requested and effective settings](presentation/presets/inspection.md)
and measure [matched runs across tiers](../../PROGRESS/presets.md).
A simulation-only profile records the headless measurements below and
excludes display metrics explicitly. For example, a 60 Hz frame and a
60 ticks/s simulation each have 16.67 ms deadlines. Measure each separately
because concurrent CPU/GPU work and catch-up ticks can overlap.

| Budget | Report | Fixture |
| --- | --- | --- |
| CPU simulation | Tick p50/p95/p99, catch-up count, system critical path, jobs/worker saturation | A preregistered fixture ID and revision (scene scale is profile input) |
| CPU presentation/GPU | Frame p50/p95/p99, missed deadlines, GPU pass timings, render scale, upload stalls | A preregistered capture fixture ID/revision with fixed camera and scripted movement |
| Memory | Peak and steady working set, allocations/tick, resident textures/buffers, streaming churn | Load, traverse, unload, repeat |
| Latency | Input-to-simulation tick and input-to-present, plus tool edit acknowledgement and visibility separately; each lane declares its timestamp source and calibration | Preregistered recorded input/edit stream and target profile |
| Content/tools | Cold/warm import and load, cache hit rate, package size, edit/undo throughput | A preregistered content fixture ID/revision |
| Headless | Ticks/s, real-time deadline misses and state digest correctness | A preregistered headless fixture ID/revision with the same scripted input |

Each profile must preregister fixture ID/revision, seed, asset versions, quality settings, device/driver, warm-up, repeat count, clock policy, required measurement lanes, and the acceptance thresholds or baseline revision before a run. Compare distributions, not one best run; report confidence/noise and exclude warmup by an explicit policy. Track baseline and worst-case scenarios (streaming transition, burst spawn, shader warmup). A required lane that cannot be measured is `incomplete`; a capability explicitly excluded by the profile is `unsupported` and cannot support a broader claim. Never hide regressions by silently changing quality or workload. No numerical budgets beyond illustrative timing math are implied until target and workload sizes are approved.

The preregistration record is the falsifiable test input: it names every fixture and revision, metric definition/unit, clock domain and calibration, sample policy, baseline/variance rule, threshold (or explicitly “threshold pending,” which blocks qualification), and allowed fallback/unsupported lanes. Fixture revisions and threshold records are immutable once a comparison starts.

## Future contract tests

| ID | Check |
| --- | --- |
| PERF-01 | A benchmark report includes configuration, fixture version, build ID, adapter versions, device and raw samples. |
| PERF-02 | Identical preregistered workload, settings, target/profile, hardware/adapter/driver and compatible environment compare against a pinned compatible baseline using thresholds and variance rules recorded before execution; pending thresholds produce `incomplete`, not pass. |
| PERF-03 | Timing distinguishes simulation, render extraction/submission and GPU completion; every timestamp records clock domain, calibration/resolution, queue/device, and availability. Required unavailable measurements are `incomplete`; profile-declared unsupported lanes are excluded and the resulting claim is scoped accordingly. |
| PERF-04 | Repeated load/unload settles within the preregistered steady-state memory bound; resource counts return to baseline except caches declared in that record. |
| PERF-05 | Enabling telemetry preserves simulation contract and reports capture overhead; expensive capture is bounded and opt-in. |
| PERF-06 | A quality fallback names the changed setting and is reported separately from baseline quality results. |

**Unresolved:** first device class and budgets, representative scene scales, acceptable variance, profiling format/retention and Blood integration. Pair fixture selection with [platform qualification](delivery/qualification-design.md).

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../research/architecture-evidence.md).
