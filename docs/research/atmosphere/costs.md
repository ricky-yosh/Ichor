# Price the weather in a game frame

[Scenes](fixtures.md) · [Performance contract](../../architecture/performance-design.md) · [Device probes](../character-shading/devices.md)

**Proposed lab screens only.** No Ichor results or hardware commitment.
Start on a 16 GB M2 Mac mini, native arm64 release, testing Metal if
qualified. Repeat the reduced path on an 8 GB dual-channel UHD 620
laptop. Fix OS, device, power and thermal state, build, shader hashes,
queues, frames in flight, render and display sizes. Compare within each
target. Report actual settings and every fallback.

| Trial | Whole-frame p95 | Atmosphere GPU p95 | Worst warm frame | Peak atmosphere allocations |
| --- | ---: | ---: | ---: | ---: |
| M2, 1920 × 1080 at 60 Hz | 16.67 ms | 3 ms | 25 ms | 192 MiB |
| Integrated, 1280 × 720 at 30 Hz | 33.33 ms | 5 ms | 50 ms | 96 MiB |

## Paired runs

Use 30 order-randomized pairs per shot in fresh processes. Separate cold
load, first shaders and first tables. Warm a disposable copy for 2 s
and restore the common start. Measure unpaced completion intervals and
repeat paced for missed presents. Advance one tick per frame at 60 Hz,
two at 30 Hz. Keep full-rate correctness captures separate.

- Record CPU extraction and submission, calibrated whole-frame GPU time
  and intervals for sky tables, environment refresh, shadow maps, fog
  density, lighting and integration, cloud marching and shadows, aerial
  perspective, transparency, reconstruction and composite. Include waits
  and transfers. Use the union of atmosphere GPU intervals across queues.
  For fused work report enclosing time and a matched effects-off delta.
- Report p50/p95/p99 and max. Fail a median run p95 above its column
  or any warm maximum above its limit. For every cut, switch, table
  rebuild and streaming event through the last fence give the worst
  frame and largest increase over a same-tick uninterrupted control.
  Fail a warm event increase over 4 ms on M2 or 8 ms on the laptop.
  Include overlap and deferred cleanup. Report cold maxima separately.
- Track peak and settled allocations, residency, process footprint and
  pressure. Count shared bytes once, including transient grids, histories
  and old plus new products. The same peak cap applies during overlap.
  Fail peak excess or non-cache growth after ten load/unload cycles.
  Missing required counters mean incomplete.

[Next · Decide what evidence advances each milestone](../../../PROGRESS/atmosphere.md)
