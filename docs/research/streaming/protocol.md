# Evidence for a streaming win

[Fixture inputs](fixtures.md) · [Trial limits](costs.md) · [Geometry comparison](../geometry/costs.md)

**Proposed controls.** Run identical scripts in two modes.

| Mode | Vary | What counts |
| --- | --- | --- |
| Controlled completions | Release order, failures, origin change, destination revisions and [synthetic pressure](pressure.md) | Exact first playable tick, no stale activation, trace and byte accounting. Do not convert these delays into hardware performance. |
| Native path | Real storage, scheduler, adapter, device and eviction cost | Tail latency, stalls, memory and quality. Observe actual commit and fence times. Keep the same safety and uniqueness assertions. |

In native runs issue the same requests and edits. Remove artificial
completion gates. Trigger contention while the earlier job is pending
and record overlap. If a job finishes too early to exercise the race,
report that case separately. Do not move the start clock to omit waits.

Use 30 randomized, fresh-process pairs per route, dimension and policy.
Separate first launch and cold reads from a warmed run with a disposable
two-second lead-in and restored fixture state. Fix outstanding work
limits. Measure unpaced one-step frames and repeat paced for missed
presents. Take instrumented captures separately. Repeat recorded
same-build simulation traces 100 times, including presentation disabled.

For frame intervals report p50, p95, p99, maximum and sample count.
Compare the median run p95 and worst individual frame. For one travel
or reload per run show all 30 samples. Nearest-rank p95 is observation
29 in sorted order. The p99 is the observed maximum. Use this as a
screen only. Require a larger preregistered sample and confidence bounds
before making a tail guarantee. Record missed deadlines and unresolved
operations even if no frame completed. A timeout on a required success fails.

Compare one change at a time against a fixed ring, conventional detail
and oldest eligible eviction. Claim a speed gain only when the 95%
bootstrap interval for the median paired difference in the preregistered
run metric lies below zero, with the same visual and gameplay checks
passing. Report the change in wasted reads and build size too.

[Next · Sequence evidence](../../../PROGRESS/streaming.md)
