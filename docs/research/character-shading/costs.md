# Price the complete character frame

[Shots](fixtures.md) · [Failure checks](checks.md) · [Device probes](devices.md) · [Performance contract](../../architecture/performance-design.md)

**Proposed screens, no measurements.** Use release builds. Compare the
same [shots](fixtures.md) on each device, including the low-cost path
at close range. Rank within a device at equal output size and quality
requirements. A failed or unsupported technique wins no timing comparison.

| Lab target | Output and pacing | Whole-frame p95 | Worst warm event | Extra switch cost |
| --- | --- | ---: | ---: | ---: |
| M2 Mac mini, 16 GB, native arm64 | 1080p60 | 16.67 ms | 25 ms | 4 ms |
| RTX 4060 desktop, 8 GB | 1080p60 | 16.67 ms | 25 ms | 4 ms |
| Core i5-8250U, UHD 620, dual-channel 8 GB | 720p30 | 33.33 ms | 50 ms | 8 ms |

Reject a normal run set that exceeds a column. Judge deliberate overload
separately for bounded memory, visible fallback and recovery. Record
both groups' worst frames, including simultaneous promotions. Preregister
GPU and memory caps per target. Pending caps block qualification.

## Paired traces

- Use 30 randomized pairs in fresh processes. Separate cold load and
  first shader use. Warm for two seconds on a copy and restore the common
  start. Run unpaced and paced, sampling every tick at 60 Hz or every
  second tick at 30 Hz. Preserve event timing. Collect correctness captures
  separately. Repeat with live simulation to price the integrated frame.
- Record CPU submission, whole-frame GPU time, presentation intervals
  and missed presents. Time deformation, shadow production, skin lighting,
  diffusion, hair visibility, shading, armor reflections, compositing
  and reconstruction. Keep the armor in both dialogue runs.
  Include transfers and waits. Calibrate queues and report overlap.
  Summing pass times double-counts concurrent work.
- Report p50/p95/p99 and maxima. Compare median run p95 against the
  proposed screen using unpaced completion intervals. For each event
  retain worst absolute frame and largest same-tick increase over a
  no-switch control through retirement. Report cold spikes separately.
- Report peak incremental and total bytes versus the same scene with
  character effects disabled. Count maps, shadow layers, fragment pools,
  histories, scratch and both generations. Include [hair motion](../physics/hair/costs.md)
  once. Repeat ten load, switch and unload cycles. Fail an exceeded
  registered memory cap or retained non-cache resources after final fences.

Require a visible correction on a named failing shot or a reproducible
cost saving. For speed claims require a paired 95% bootstrap interval
for median p95 difference below zero versus the best passing control.

[Next · Verify what the device can measure](devices.md)
