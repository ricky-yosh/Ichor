# Pay for the whole frame

[Routes](fixtures.md) · [Native probes](devices.md) · [Performance rules](../../architecture/performance-design.md)

**Proposed M7 screens, no measurements.** Start on a 16 GB M2 Mac mini
with a native arm64 release build and Metal if qualified. Repeat per
[device](devices.md). Pin OS, toolchain, storage, clocks, thermal state,
queues, in-flight limit, AA and resolution. Disable dynamic scaling.

- Randomize 30 fresh-process pairs per comparison. Warm a disposable
  copy for 2 s, restore and measure the 600 ticks at one tick per
  unpaced frame. Repeat paced at 60 Hz for missed presents. Separate
  cold start, first shader use, intentional cache misses and warmed
  runs. Declare storage and OS cache state. Capture correctness and
  heavy instrumentation separately.
- Record total CPU and calibrated GPU frame times. Break down CPU
  update, extraction, index maintenance, tests, sorting, submission,
  decoding and waits. Measure GPU intervals for
  depth, hierarchy, compaction, raster, shading, each shadow and reflection,
  copies and resolves. Include counts of candidates, survivors, switches,
  draws, triangles, overdraw and bytes requested, uploaded and evicted.
  Report overlapping queues separately without adding durations.
- Measure peak and settled allocations, residency, process footprint
  and pressure. Count shared storage once. Include hierarchy, impostor
  textures, pinned roots, pages, upload scratch and transition or reload
  overlap. Report build time, peak cook memory and installed bytes too.

## Example decision rule for M2

Report p50, p95, p99 and maximum completion intervals by route and event.
Fail median run p95 over 16.67 ms, any warm frame over 25 ms or a
switch spike over 4 ms above the matched uninterrupted tick. Track
each event through its final fence, including stalls after tick 599.
Also compare the identical turn or cut with detail preloaded to isolate
miss cost from a change in view. Report cold maxima separately. For
this M2 trial try a 512 MiB peak geometry cap including fallbacks.
Fail any peak over the cap or undeclared growth after ten unload cycles.

Claim speed only after [correctness](checks.md) and if the 95% bootstrap
interval for the median paired run p95 difference (candidate minus
control) lies below zero. A quality claim needs improvement on a
preregistered metric within budget. Missing required counters, cold
limits or target budgets leave qualification incomplete.

[Next · Register evidence](../../../PROGRESS/geometry.md)
