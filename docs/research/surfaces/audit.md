# Four checks before assigning presets

[Quality controls](quality.md) · [Evidence sequence](../../../PROGRESS/surfaces.md#checks-before-presets) · [Matrix](../../../PROGRESS/matrix.md)

**Research proposal.** The four questions from `37f044f` now have test
designs. No device floor, test limit or runtime result is approved.
P0 affects every comparison. P1 applies wherever the feature is used.

## Shared envelope

**P0.** Measure one [combined scene](combined.md) on the same
[devices and workloads](devices.md) as the ordinary game frames.
Hold output and gameplay constant. Prototype resource accounting and
run the [timing protocol](measurement.md) on hardware. Carry actual
headroom, worst events and fallback costs into the preset comparison.
[Profile approval](../../architecture/decision-queue.md) still precedes M7.

## Lighting

**P1.** Use [independent light and dark regions](light-room.md).
A black frame cannot earn a leak pass. Calibrate [leak, flicker and
update limits](light-checks.md) on real captures before freezing them.
Pass along which lights, moving blockers and history transitions each
method supports. Preserve observer permissions on the first frame.

## Particles

**P0.** Protect [actionable information](cues.md) when a particle pool
fills. Verify the substitute in [final frames and a player task](readability.md).
Carry the approved meaning, timing, minimum readable form and measured
reserve into every setting. Density and execution method can vary.

## Destruction

**P1.** Compare [the same routes](rubble.md) against movement, planning
and [what the player can see](openings.md). Test real proxy transitions,
save recovery and delayed updates. Carry forward only reductions that
preserve the opening for each actor and disclose any temporary closure.

[Next · Run the shared comparison](combined.md) · [Compare the presets](../presets/README.md)
