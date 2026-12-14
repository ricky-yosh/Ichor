# Streaming latency, memory and stalls

[Fixtures](fixtures.md) · [Performance contract](../../architecture/performance-design.md) · [Device evidence](lifetime.md)

**Proposed Apple Silicon trial. No measurements.** Start with a 16 GB
M2 Mac mini, native arm64 release, Metal if qualified, 1920 × 1080,
fixed AA and 60 Hz. Record OS, storage and cache state, toolchain,
power, temperature, queues and clock calibration. Repeat on the lowest
intended device before setting any supported profile.

## Three clocks

- **Request to playable.** Measure elapsed time from authority acceptance
  before any budget wait to the first committed safe tick. For a teleport
  include the player move even if the destination was already active.
  Count retries. Report queue, read, decode, save overlay, collision,
  actor and route preparation, and barrier wait. Report cancelled, blocked and
  timed-out requests separately, including age and bytes wasted.
- **Proxy to full.** For the same pinned view, generation and target,
  measure first proxy readiness to full readiness and first coarse frame
  to first full frame separately. Report request to first view as well.
  Record direct-full, superseded, permanently degraded and server-only
  cases explicitly. A missing endpoint cannot count as zero latency.
- **Frame.** Measure CPU steps, extraction and submission, GPU passes,
  transfers, waits and completed-frame intervals through final retirement.
  Include worst stalls at crossings, swaps, eviction and save publication.
  Never sum overlapping queues. Track peak reservations, actual allocations,
  residency, process footprint and settled caches.

## Trial limits

For warm local I/O try 250 ms p95 to playable on travel or reload,
500 ms p95 proxy to full and zero normal crossing holds. Fail a warm
whole-frame p95 over 16.67 ms or any warm frame over 25 ms. Try 1 GiB
peak streaming allocations. Include resident and retiring products,
CPU reads, decode and upload scratch, GPU backing and transition
overlap. Count shared backing once and distinct copies separately.
Report OS pressure, process footprint and cold, injected-delay and
low-memory maxima separately. Check ten load/unload cycles for
retained resources.

Use the [paired protocol](protocol.md). Unset profile limits or missing
required timing lanes leave qualification incomplete.

[Next · Compare runs](protocol.md)
