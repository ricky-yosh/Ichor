# When would learned locomotion earn its cost?

**Proposed qualification for GAP-PHYS-LOCOMOTION.** Unverified. These are
review questions for the [three arms](fixtures.md) under the existing
[milestones](../../../../PROGRESS/milestones.md). All numbers are trial
settings or provisional thresholds. Register tolerances and budgets first.

## M5 · Headless outcomes

- From the assigned tick, time a ≥0.1 m/s rise along the new direction
  (drop in speed on stop) sustained for three ticks. Measure stopping
  distance until speed stays below 0.1 m/s for six ticks.
- Count a fall on torso or head support, or pelvis below half standing
  height for six ticks. Recovery needs 30 consecutive upright walking ticks
  with foot support, speed within 20% of target and heading error ≤15°.
  Report falls avoided and time to recover separately. Count timeout, reset
  or fallback as a failed trial even if the last frame looks good.
- Record per-foot slip while planted, peak penetration and duration, joint
  error, saturation, idle jitter, event chatter and secondary falls. Fail
  nonfinite state, missed collisions, duplicate authority or an uncommanded
  warp. Keep distribution tails and failed traces. Compare paired differences
  with 95% bootstrap intervals resampling whole paired scenarios.
- **Proposed advancement rule.** Require C to improve fall-free crossings
  by ≥10 percentage points over B on the shoved slope with a paired
  interval excluding zero. A crossing must advance ≥12 m along the slope
  in ten seconds inside a 3 m lane. Bracing in place cannot win.
  Allow at most one extra tick of p95 response and 10 cm extra p95 stop
  distance versus A and B. Require stair completion and recovery success
  at least as high as both, plus the target's stability, replay and cost
  limits. Keep A if only animation looks better. Test learned get-up on
  the same down starts if recovery is the remaining bottleneck.

## M5 · Selection and replay

1. Use [PHYS-CAP-001, PHYS-HANDLE-001 and PHYS-SNAPSHOT-001](../../../architecture/simulation/physics.md#fixture-profile-contracts)
   and [SVC-INPUT-001, SVC-ANIM-001 and SVC-ANIM-002](../../../architecture/service-contracts.md).
   Override one of two instances. Try a stale edit, missing model, mismatched
   joint and unavailable motor separately. Check typed rejection or explicit
   fallback, independent histories after respawn and rejection of old handles.
   Verify one transform writer and the configured release on focus loss.
2. In a development fixture delay a batch, return a previous tick's result
   and corrupt one slot separately. Check [fault handling](control.md#recovery-and-failure).
   Compare isolated peers with an intact run. Delay changes only timing,
   a permitted switch changes one actor, a required failure advances none.
   Replay the recorded fault at the same tick and compare continuation.
3. Follow [VER-RUN-001–003 and VER-REPLAY-001–005](../../../architecture/tooling/verification-design.md#testable-contract-ids).
   Pin content, model, runner, numeric mode, batch order, backend, build,
   inputs, perturbations and RNG. Recompute inference from tick 0 and from
   checkpoints during a held action, fall and recovery. Restore generation,
   RNG streams, phase, history, held targets, mode, fallback and physics
   state. Compare input, observation and result ticks, actions, canonical
   state and ordered events to the uninterrupted trace. Report first
   divergence. Reject incompatible checkpoints before
   advancing. Replaying recorded joint commands isolates solver drift but
   cannot qualify policy replay. Test other builds and platforms separately.

## M6–M7 · Presentation and cost

Match CLI and editor revision, requested/effective mode and reason. Inspect
fixed-camera clips blind for skating, limb clipping and recovery snaps.
Measure input to visible motion separately from simulation response.

Use the [physics protocol](../evaluation/benchmark.md) for 30 fresh-process
timings and 100 same-build replays. On the [8 GB M1 Air and 16 GB M2 mini](../../surfaces/devices.md)
run native arm64 release CPU inference with GPU and neural acceleration
off. Record SIMD use, OS, threads, power and thermal state. Split cold load,
observation packing, inference, animation/IK, adapter calls, physics and waits.
Report CPU time per actor and total, p50/p95/p99 tick and frame wall time,
worst hitch, missed deadlines, allocations and peak memory. Test sustained
load and fallback spikes. Use [PERF-01–06](../../../architecture/performance-design.md)
on the actual package, including co-scheduled rendering. Keep accelerator
results separate. Reuse the [60 Hz trial](../../surfaces/measurement.md#proposed-failures-at-60-hz)
for 20 minutes. Flag median run p95 above 8 ms for the whole simulation
or 16.67 ms between completed frames. Report the largest passing roster
and the extra CPU cost of one learned actor in a conventional crowd.

For [EXPORT-001, EXPORT-002 and EXPORT-005](../../../architecture/delivery/distribution.md#export-contracts)
inspect the clean package manifest, hashes and rights for each runner,
weight and motion asset. Reject missing or unlicensed products. Confirm
no trainer or training set ships and a conventional-only build runs without
the evaluator.

[Blood probes](../../blood-experiment-plan.md) B-01, B-02, B-04, B-05,
B-07 and B-08 cover builds, ownership, scheduling, schemas, target support
and measurement. Add B-03 for FFI and B-06 for module lifecycle where used.
Ichor and real hardware must establish contact timing, recovery, replay,
package closure and device budgets.
[Back to Character Control](README.md)
