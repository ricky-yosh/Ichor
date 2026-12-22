# Judge the frame the player receives

[Targets](devices.md) · [Floodgate](combined.md) · [Performance contract](../../architecture/performance-design.md)

**Trial limits only.** Measure time and memory together in each run.
[Isolated passes](costs.md) help locate a cost. Adding their times or
peaks cannot predict a frame.

## Pair the runs

For each device and trace use the [streaming protocol](../streaming/protocol.md).
Pin build, drivers, power, storage, temperatures, presentation queue,
camera, output and every effective setting. Use 30 randomized fresh-process
pairs. For warm runs restore after a disposable two-second lead-in.
Replay the same events with detail held constant in the control.
Compare the switch cost at matching ticks through final cleanup.
Separate cold launch, injected waits and capture overhead. Loop for
20 minutes to expose throttling. Check the same limits in the first
and last five minutes. Log the busiest frame and simultaneous peak.

## Proposed failures at 60 Hz

- For unpaced one-tick frames report per-run p50/p95/p99 and max. Reject
  a median run p95 above 8 ms for a simulation step, 4 ms for CPU
  extraction and submission, 14 ms for the union of calibrated GPU work
  per frame or 16.67 ms between completed frames. Include waits and
  transfers. Reject any warm interval over 25 ms or switch increase
  over 4 ms.
- From collapse request through last contact burst, dependent rebuild
  and retirement, **every** warm interval and simulation step must be
  ≤16.67 ms. Tag the worst immediate and deferred frames separately.
- Repeat paced. Record missed presents and input sample to first displayed
  response. Inject movement every 30 ticks in a paired input trace.
  Reject any lost cue frame or run p95 latency over 50 ms. Record
  actual display timestamps and clock uncertainty.
- Fail any [peak](devices.md) excess. Track simultaneous committed backing
  across CPU and GPU, staging, caches, history and retiring products.
  Count aliases once and distinct copies separately. Also record process
  footprint, residency, OS pressure and evictions. Fail undeclared growth
  after ten returns to equal occupancy.

Missing required counters, thresholds or traces are incomplete. Keep
fallback runs separate. Require the same scene outcomes before comparing
cost. Freeze limits and variance rules at [P1.4a](../../architecture/decision-queue.md).

[Next · Protect the warning](cues.md)
