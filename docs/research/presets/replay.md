# One input trace, three previews

[Targets](targets.md) · [Replay contract](../../architecture/tooling/verification-design.md#replay-and-determinism-contract) · [Timing](measurement.md)

**Proposed.** Within each device and build start every tier from the
same save. Pin the gameplay profile, products, source generation,
scripts, RNG registry, input frames, camera and external decisions.
Record every allowed visual variant and its exact hash per arm. Compare
different presentation manifests as paired trials. Exact replay of an
arm requires its own pinned products. First run each unmodified plan.
Log forced timing, capacity or shader variants as diagnostic controls.
A control outside the shipping recipe cannot stand in for Final.

## Two clocks

Run 600 steps at 60 Hz, extending through holds and retirement. Replay
the same assigned actions and [activation decisions](../../architecture/runtime/streaming/activation.md)
by tick. Stage early or wait between steps. Time every wait. Never
reassign input or let cosmetic RNG advance gameplay. Repeat each
same-build trace 100 times including a `none` reference. Use `null`
for graph checks, offscreen for captures and windowed for actual display.

Then remove artificial gates for the [native run](../streaming/protocol.md).
Keep the same requests and actions. Check safe holds, committed steps
and outcomes against the script. Replay each recorded authority schedule
across all tiers as well. A different arrival time can change wall cost.
It cannot excuse a changed hit, an unsafe crossing or a lost input.

## Compare to independent answers

At each barrier compare canonical gameplay hashes and semantic event
order per domain. Include contacts, route status, water samples,
observer permissions, targetability, damage and remaining inventory.
Check final state and restored continuation by persistent ID. Report
the first divergence. Compare across devices only within declared
numerical guarantees. Check these discrete answers independently so
a shared bug fails all three tiers.

- Run both [ordinary traces](../surfaces/devices.md). Check one pickup,
  door collision, sprite order and quay contact. Add the [lake](../surfaces/shoreline.md)
  and [XY variant](../surfaces/variants.md). Require wet 121–479, swim
  entry 140, exit 470, correct currents and the 3D cube's 4,905 ±1 N.
  These numbers refer to route indices. In the late branch hold
  sample 240 safely through tick 269. Resume it once on tick 270.
- Run the [3D floodgate](../surfaces/combined.md) with its
  [coverage and transfer controls](../surfaces/combined-checks.md).
  Require both direct and planar signs on 90–119 in every tier.
  Check [lighting](../surfaces/light-checks.md), [warnings](warnings.md)
  and the [two actor sizes](../surfaces/openings.md) independently.
  Validate native 2D warnings and rubble in their own fixtures.

## One concrete controller trace

In a floodgate branch start the small actor at x = 8, z = 22.5 m
facing +Z. Hold forward at 2 m/s on 120–359, with neutral input
otherwise. Disable auto-steering and sliding. Keep camera P fixed
through 360. Query the cached shortcut on 120 and every 30 ticks
through 330, then again at 340. Expect contact before the seam,
continued blockage by B alone, manual passage after 300 and a legal
shortcut surviving the stale result. Compare movement, path answers
and the flood probe hit. Restore after 239 and repeat the same suffix.

[Next · Force overload](warnings.md) · [Switch during collapse](switches.md)
