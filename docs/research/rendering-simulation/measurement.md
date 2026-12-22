# How to compare a whole frame

[Research index](README.md) · [Performance rules](../../architecture/performance-design.md) · [Physics protocol](../physics/evaluation/benchmark.md)

**Proposed lab control.** No Ichor timings or captures exist for these cases.
Use one Apple M2 Mac mini with 16 GB unified memory, native arm64 release
build, Metal, 1920 × 1080 fixed internal and output resolution. Minimum
specs remain open. Record macOS build, toolchain, backend,
power and thermal state, render scale, AA, color, queue and display policy.
Compare variants within one dimension and workload. For example, both
barriers should open the same route as their respective authored reference.
Their polygon and solid-body timings cannot rank 2D against 3D.

1. Pin content hashes, seed, tick commands, camera, quality and variants.
   Advance one 1/60 s simulation step per rendered frame for the unpaced
   comparison. Warm a disposable copy for 2 s, reset, measure 600 ticks in
   each of 30 paired fresh-process runs, randomizing A/B order. Report
   startup, first use, streaming bursts and warmed runs separately.
2. Disable dynamic resolution and frame limiting for timing. Measure sustained
   frame intervals at completion with the same in-flight limit. Log CPU
   tick, extraction, culling, encoding, GPU passes, copies, fences and peak
   memory separately. Never add overlapping times. Repeat paced at 60 Hz
   for missed presents and viewing. Retain raw samples, p50/p95/p99, worst
   frame, per-view counters and the first divergence with surrounding frames.
3. Run instrumented captures separately from timing. Pin reference frames,
   object masks, event expectations, tolerances and memory limits **before**
   running. Check motion at full speed and frame by frame. For gameplay use
   100 same-build replays, ordered events and per-tick hashes, including a
   run with presentation disabled. Cross-device determinism needs new evidence.

**Example screening rule for this lab setup.** Reject a 60 Hz candidate
if the median of the runs' whole-frame p95s exceeds 16.67 ms or a lane's correctness
check fails. For speed claims, bootstrap paired run-level p95 differences
(candidate minus control). Require the 95% interval for the median paired
difference to lie below zero. Otherwise claim no speedup. A quality upgrade needs
better scores on its declared reference within budget. Record fallback
quality separately. A rare break or load stall can escape p95. Apply the
separate maximum tick or frame limits in those notes only to the named
events. All limits are proposed, pending approval under M7
`GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET` and [PERF-01–06](../../architecture/performance-design.md#future-contract-tests).

## What waits for Blood

Follow the [probe plan](../blood-experiment-plan.md). B-01/02 cover the
build and ownership, B-03/04 foreign buffers, callbacks and scheduling,
B-05 the typed asset and inspection schemas, B-07 surfaces, capture and
device loss, B-08 numeric replay and calibrated clocks. Include B-06 for
reloadable modules. Test compute, indirect draws, resource sharing and
readback on the actual path. Unified memory still needs synchronization.

| Proposed agent query | Evidence the runtime must supply |
| --- | --- |
| Why did this patch disappear? | View ID, bounds, selected LOD, rejection stage and age of depth data. Measure indirect buffers without forcing a synchronous read every frame. |
| Which guide crossed the shoulder? | Pinned pose, guide and follower errors, collision mode, GPU handoff and reset tick. |
| Why did this burst change? | Event ID and revision, emitter backend, spawn/drop counts, blend cost and an independent gameplay trace. |
| Why is this path still blocked? | Bond changes, live collider IDs, publication tick and restore class. |
| Which cell caused a stall? | Request and generation IDs, cancellation, residency, upload fence and activation time. |

For example, [Godot 4.5's Metal driver](https://github.com/godotengine/godot/blob/4.5-stable/drivers/metal/rendering_device_driver_metal.mm#L2467-L2492)
clears timestamp results. A zero from that path cannot establish free GPU
work. Missing required timing or pending thresholds mean **incomplete**.
Keep unsupported paths distinct in the [evidence record](../../../PROGRESS/evidence.md).
