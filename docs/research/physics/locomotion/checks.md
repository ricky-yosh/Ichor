# Qualification for four locomotion options

**GAP-PHYS-LOCOMOTION · uncontracted and unverified.** Use the existing
[milestones](../../../../PROGRESS/milestones.md). Register the [four arms](fixtures.md),
[scoring and limits](scoring.md) before a run. Every budget is provisional.

## M5 · Selection, authority and replay

Expose the two learned choices only in the research fixture's catalog.
Use ordinary authorized edits there. Repeat against a baseline profile
without the trial. Require both choices unavailable and a direct request
refused without changing the character. M6 editor parity and M7 package
trials are also experimental. Normal per-character availability needs
separate [qualification](../../../architecture/simulation/physics.md#character-control)
for each method and target.

1. Under [PHYS-CAP-001, PHYS-HANDLE-001 and PHYS-SNAPSHOT-001](../../../architecture/simulation/physics.md#fixture-profile-contracts)
   and [SVC-INPUT-001, SVC-ANIM-001 and SVC-ANIM-002](../../../architecture/service-contracts.md),
   discover the [candidate fields](../../../architecture/tooling/agent-discovery.md#example-catalog-entries-for-review)
   and override one of two instances. Try stale edits, missing weights, a wrong
   rig and unavailable motors. Check typed rejection or explicit fallback,
   no stale handles or shared histories, one transform writer and input
   release on focus loss.
2. Trace the actual inputs to each controller across the whole course.
   Require B/C's shared reference. Run D alone from a declared spawn
   with no runtime motion library or helper. Verify the action source on
   every tick through a fall, a changed command and recovery. Mark a clip,
   scripted recovery trigger or substitute as an assisted run. An early
   episode end cannot pass.
3. In separate development tests delay a batch, return the wrong tick or
   corrupt one slot. Check [failure handling](control.md#recovery-and-failure).
   Compare isolated peers with an intact run. Replay the recorded fault.
   Delay changes only timing. An authorized fallback changes one actor.
   A required failure advances none.
4. Follow [VER-RUN-001–003 and VER-REPLAY-001–005](../../../architecture/tooling/verification-design.md#testable-contract-ids).
   Pin inputs, perturbations, build, backend, content, weights, runner,
   precision, batch order and RNG. Recompute from tick 0 and checkpoints
   mid-turn, during a held target, in a fall and while rising. Restore
   physics, generations, contacts, command, mode, fallback, history, RNG,
   held actions and any clip, step or selector state. Compare observation
   and action ticks, canonical state and ordered events with uninterrupted
   play. Report the first divergence. Reject incompatible restores before
   advancing. Recorded joint playback isolates solver drift. It cannot
   qualify inference replay or another target.

## M6–M7 · Presentation, CPU and package

Check editor/CLI agreement on revision, requested/effective mode, action
source and reason. Capture [foot plants and response](scoring.md) with the
same camera. Test a [visual switch during recovery](../../presets/switches.md#exercise-the-boundary).
Measure input to first displayed response separately.

Use [30 fresh-process timings and 100 replays](../evaluation/benchmark.md)
on the proposed [8 GB M1 Air and 16 GB M2 mini](../../surfaces/devices.md).
Run native arm64 release CPU inference. Separate GPU and Neural Engine
trials. Log OS, threads, SIMD, power and thermals. Time cold load, sensing,
motion search, rules, inference, animation/IK, adapter, physics and waits.
Record actor and total CPU, p50/p95/p99 tick and frame time, worst hitch,
misses, allocations, peak memory and failure spikes. Compare one player,
one learned NPC added to an otherwise fixed roster and all matched crowds.

On the actual package include rendering under [PERF-01–06](../../../architecture/performance-design.md).
Repeat the [60 Hz trial](../../surfaces/measurement.md#proposed-failures-at-60-hz)
for 20 minutes. Flag median run p95 above 8 ms for whole simulation or
16.67 ms between completed frames. Report the largest passing roster.

For [EXPORT-001, EXPORT-002 and EXPORT-005](../../../architecture/delivery/distribution.md#export-contracts)
check hashes, rights and closure for each runner, model, motion asset
and allowed fallback. Exclude trainers and training sets. An A/B-only
build must run without inference. A D-only test must work without clips.

[Blood probes](../../blood-experiment-plan.md) B-01, B-02, B-04, B-05,
B-07 and B-08 cover builds, ownership, scheduling, schemas, target support
and measurement. Add B-03 for FFI and B-06 for module lifecycle where used.
Contact timing, quality, replay, packaging and costs await Ichor and hardware.
[Back to Character Control](README.md)
