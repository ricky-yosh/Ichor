# What the preview presets must preserve

[Research](README.md) · [Four checks](audit.md) · [Scope](../../../PROGRESS/surfaces.md)

Use the [proposed presets](../../architecture/presentation/presets/README.md).
Vary one setting at a time before combining paths. Record requested and
effective values, unsupported cases, reason for fallback and the first
frame using the replacement. Keep inspection and preview choices out
of projects, saves and replay inputs unless explicitly authored.

| Adjustable presentation | Invariant to compare |
| --- | --- |
| [Water](../../architecture/presentation/surfaces/water.md) mesh spacing, bands, reflection source, size and refresh rate, refraction taps, fog samples, foam and wake resolution | Wet boundary, current, swim and breath transitions, forces, permitted targets and readable bank |
| [Marks](../../architecture/presentation/surfaces/marks.md) projection or attachment method, draw distance, material channels, texture scale, overlap, lifetime of expendable effects and atlas updates | Receiver and order of surviving marks, authored and saved IDs, warning duration, route facts and required legibility |
| [Lighting](light-room.md) map size, filter taps, probe cadence, reflection reach and bounce updates | Visibility permissions, light-triggered game events, stable blockers and readable interactions |
| [Particles](cues.md) count, shading resolution, sort method, cosmetic collision and CPU/GPU execution | Damage, timing, causal events, cue priority and 2D layer order |
| [Destruction](rubble.md) visible shards, dust rate, rubble mesh level and shadows | Damage, support, release tick, occupied space, contacts, route clearance and persistent ownership |

## Combined stress test

Run the [floodgate](combined.md) alongside both [ordinary workloads](devices.md).
Compare measured headroom and the [worst frame](measurement.md) only
after the same gameplay, visual and recognition checks pass. No setting
earns credit for removing required work. If no option fits, record the
unsupported use case and the failed limit.

For each device record the [effective combinations](../presets/measurement.md),
measured transitions in both directions, preserved cues, unsupported
lighting cases and usable rubble proxies by actor size.
Keep preview overrides separate from changes to game rules.

[Next · Check readiness](audit.md)
