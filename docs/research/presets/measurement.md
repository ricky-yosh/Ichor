# Price the first input and the worst frame

[Targets](targets.md) · [Shared limits](../surfaces/measurement.md) · [Evidence](../../../PROGRESS/presets.md)

**All numbers are proposed, unmeasured screens.** Freeze the workload,
cache states, comparisons, thresholds and variance rules before running.
Repeat on each [device](../surfaces/devices.md). Keep degraded paths
and failed requests separate. Never rank a run missing required work.

## Time to playable

Start at the user's Play request before queuing or preparation. Stamp
drawable, [gameplay commit](../../architecture/runtime/streaming/activation.md),
first correct interactive display, first accepted movement, its visible
response and full detail separately. Inject the same first-step action.
Stop the playable clock at the later of the first displayed frame
with required cues and safe gameplay and acceptance of that input.
Require one correct visible response and time it separately. A splash
screen or ready proxy earns no credit.

On the M1 Air try Fast Preview p95 ≤5 s from cold prepared products
and ≤2 s on warm reopen for each ordinary scene. Compare with Balanced.
Verify cold reads with empty pipeline caches and prebuilt asset products.
For warm reopen prime the same scene in each fresh process, close it
and time Play again. Log cache state. Separately time first launch from
source including all cooking and shader work. Fail required timeouts.

## Everyday edit

In a separate Balanced run keep the 1080p quay and a 640 × 360 second
view on the same lamp. At 180 double its decorative intensity through
the shared backend. Undo at 300. Repeat from the other client.
Time request to acknowledgement and to the correct displayed change
in both views. Propose p95 ≤100 ms to both displays for this warm,
live edit. Reject a stale light, focus change, gameplay divergence
or memory excess. Price the extra view separately.

## Matched runs

For the three-way comparison use 30 blocks per device, trace and
cache condition. Shuffle five copies of the six tier orders. Start a
fresh process with equivalent caches for each arm. Pair 30 switches
per direction with fixed-tier controls. Run 30 edits per client.
Follow the [streaming statistics](../streaming/protocol.md) for
warm-up and paired 95% intervals. Claim faster startup only if the
interval for median paired Fast Preview minus Balanced time lies
below zero. At 30 starts report every sample, p95 (rank 29) and
maximum. Sample p99 equals that maximum.

For each run report frame p50/p95/p99, worst hitch with tick, cause and
duration, input latency, missed presents and unresolved work. Include
deferred cleanup. Apply the [whole-frame limits](../surfaces/measurement.md)
including the stricter collapse window, paced runs and 20-minute repeat.
Measure CPU and GPU work and simultaneous peak backing through retirement.
Trial caps are 3 GiB on M1, 5 GiB on M2 and 6 GiB on the PC including
at most 4 GiB local GPU. Never sum pass peaks. Missing required counters
leave the comparison incomplete.

[Next · Record what remains open](../../../PROGRESS/presets.md)
