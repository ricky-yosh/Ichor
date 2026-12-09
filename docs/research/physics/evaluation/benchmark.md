# Physics backend benchmark

This is a proposed, backend-neutral evaluation protocol for Ichor's full 2D/3D physics architecture. It is a plan, not a result or dependency decision. The suite compares only workloads a backend actually supports, reports capability gaps separately, and never combines unlike workloads into a misleading “winner.”

## Fairness rules

- Keep versioned scene manifests, command streams, initial state, geometry, units, timestep, and measurement windows identical. Publish the manifest and raw tick-level results with every run.
- Use common envelopes (body types, shape/query semantics, event meanings, world scale) and adapter conformance tests. Backend-specific solver settings may differ only to meet the same stated quality thresholds; report every setting. Compare both quality-matched throughput and quality-versus-cost curves. A backend that cannot meet a threshold is recorded as such, not silently tuned to an easier task.
- Use each candidate's supported optimized build and normal recommended threading. Record compiler, optimization, floating-point mode, job/thread count, SIMD, GPU driver/runtime, device power mode, and thermal state. Do not compare debug builds or count shader compilation in steady-state timing.
- Separate cold start, asset/collider cooking, first-use/JIT/shader compilation, warm-up, and steady-state costs. Run isolated repetitions in fresh processes; randomize backend order and repeat on the same machine. Report raw distributions and failures, not a lone FPS or mean.
- Divide results into 2D rigid, 3D rigid, deformable, and mixed-coupling suites. Do not rank a backend for a capability outside its scope. State whether an apparent feature is native, adapter-built, experimental, or unsupported.

## Shared settings and quality envelope

Unless a case overrides them: SI units; gravity `(0, -9.81)` or `(0, -9.81, 0)`; fixed timestep `1/60 s`; no variable stepping; sleeping enabled where supported; deterministic seed `0x1C40_2026`; 10 seconds of measured simulation unless the scene specifies a longer duration. Warm the executable for 2 seconds on a disposable copy, then reload the identical initial scene before measuring tick 1. Use 30 fresh-process repetitions for performance, and 100 identical replays for repeatability. Record substeps, solver iterations, CCD policy, worker count, contact tolerances, and all backend defaults explicitly. Run a sensitivity sweep at `1/30`, `1/60`, and `1/120 s` for the small common cases.

Quality is measured against analytic expectations or a high-accuracy reference run, not assumed equal because settings match. Report max/RMS position and orientation error where a reference exists, penetration depth and duration, constraint drift, missed/duplicate event counts, energy drift for conservative cases, and completion/failure status. For contact scenes, disclose reference construction and tolerance; do not treat visual plausibility as correctness. Use common tolerances declared per scene before seeing results.

**Scenes.** Use the [shared fixture specifications](fixtures.md) for rigid bodies, queries, CCD, characters, vehicles, cloth, fluid, coupled bodies, and learned solvers.

## Hardware and execution matrix

Report CPU and GPU results as separate lanes. At minimum, use one named Apple Silicon system with its integrated Apple GPU and one named NVIDIA CUDA system; record exact SoC/GPU, memory, OS, driver, runtime/API, and power mode. Also run CPU backends on both hosts where available, reporting compiler/ISA and using the same scene manifests. Never compare an Apple GPU result to CUDA as though the devices were interchangeable; compare their own speedup against their own host CPU and report portability and quality beside it.

GPU workloads must include upload/readback and synchronization costs required by the public Ichor contract, while separately reporting device-only time. Do not silently move part of a scene to CPU for one backend. If a candidate has no Apple GPU path or no CUDA path, mark that cell `unsupported`; do not substitute a different scene. Treat GPU warm-up, compilation, queueing, and memory transfer as distinct metrics. Capture power/thermal throttling and repeat after thermal stabilization.

## Repeatability, save, and multiplayer replay

Test three claims separately: (1) same-process manual stepping, (2) same-build fresh-process replay on one machine, and (3) cross-run/platform replay. Each replay uses a recorded ordered command/input stream with tick numbers, stable IDs, RNG seeds and external-result payloads. Execute 100 runs per same-build case, recording both raw-bit hashes in stable object order for same-build replay and tolerance-based state differences across platforms. Preserve event order separately from sorted event membership. Compare per-tick canonical hashes and the first divergence tick; include state diffs at divergence. Test snapshot/restore at ticks 0, 60, 300, and 600, then continue to the end and compare state and ordered events. Distinguish portable engine-authored snapshots from backend-native snapshots.

For multiplayer-relevant cases, run two peers from the same input log, then perturb packet arrival order/delay while preserving authoritative tick inputs. Measure divergence, rollback/re-simulation cost if supported, and state correction size. Do not call fixed-step or same-build repeatability “cross-platform deterministic”; document compiler/architecture/backend limits and only claim a guarantee that the complete game-level stack actually meets.

## Measurements and artifacts

Per tick and per operation, capture wall-clock latency and (where available) CPU thread time, GPU device time, allocations, peak resident/device memory, body/contact/joint/query counts, worker utilization, and missed frame-budget count at 16.67 ms and 8.33 ms. Report p50/p90/p95/p99/max, median-of-run p95, confidence interval across process repetitions, and full raw samples. Include setup/cooking, first-use and steady-state separately. Record correctness/quality metrics for every timing configuration so the fastest invalid run cannot appear best.

Every run emits a machine-readable manifest and result bundle containing schema version, source revision, backend and adapter revisions, build flags, hardware/software inventory, exact settings, scenario hash, command log hash, repetition ID, timings, quality metrics, errors, and unsupported capabilities. Headless CLI invocation must select a scenario/manifest, backend/config, hardware lane, repetition count, and output directory without a GUI. The output should include structured per-tick CSV or JSONL plus a summary JSON and replay bundle, so agents can run, inspect, compare, and reproduce failures using typed tools. Keep development-only diagnostics (contact traces, broadphase/solver counters, debug geometry) out of shipping runtime APIs.

## Decision rule

Do not compute an aggregate score until Ichor has approved explicit workload weights and minimum capability/quality gates. Present a per-capability matrix first: supported scope, quality pass/fail, repeatability class, platforms, latency distribution, memory, integration/adapter cost, license, and maintenance evidence. A candidate that wins one scene is not a general-purpose winner. Record missing cells and uncertainty; repeat anomalous results; keep raw data and benchmark revisions so later candidates can be added fairly.

## Primary references

- [Jolt Physics performance-test guide](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/PerformanceTest.md): repeated runs, CSV output, recording, and validation are useful prior art; its own scenes are not a cross-backend verdict.
- [Jolt determinism documentation](https://jrouwe.github.io/JoltPhysics/): documents the stated same-binary and cross-platform conditions and costs; guarantees do not automatically cover Ichor gameplay or networking.
- [Box2D documentation](https://box2d.org/documentation/): documents supported 2D behavior and its own testbed/benchmark facilities; useful for defining semantics, not cross-engine parity.
- [Rapier user guide](https://rapier.rs/docs/): documents 2D/3D features, snapshots and optional determinism; verify guarantees against the specific version/build being evaluated.
- [NeDO paper](https://zhoujingyu.com/nedo.pdf) and [author code](https://github.com/zhojyu/nedo): research evidence for learned deformable solving and solver-iteration tradeoffs, not production performance across devices.
- [tinyNeDO project](https://github.com/wrong-nebula/tinyNeDO): source, examples and benchmark artifacts are a reproducibility lead; its published comparisons require independent scene/device/quality matching.
- [Apple Metal performance guidance](https://developer.apple.com/documentation/xcode/analyzing-the-performance-of-your-metal-app): primary guidance for GPU timing and workload profiling on Apple hardware.
- [NVIDIA CUDA events](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#using-cuda-gpu-timer): device timing method for CUDA lanes; report host/device timing separately.
