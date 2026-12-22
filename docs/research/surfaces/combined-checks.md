# Check what the floodgate run exercised

[Timeline](combined.md) · [Coverage controls](controls.md) · [Measurement](measurement.md)

**Proposed controls.** Preflight an independent full-detail reference.
Before occlusion, projection at 1080p gives about 12.3% of the frame
for the water rectangle x = −4…4, z = 11…17, 46 px of vertical extent
per pad and 93 px between jambs at z = 24.5. Check these estimates
against reference masks.

On 90–149 require visible lake coverage ≥10% of P's frame, both pads
≥32 px on their shorter projected axis and eight visible animated
characters. Require projected jamb separation ≥64 px through 360.
Measure the [remaining gap](openings.md) separately. Pin expected IDs
and poses. Apply [detail limits](../geometry/checks.md) and check both the
direct and planar reflection masks of Gate.A and Gate.W on 90–119.
Require [readability](readability.md) in P's view. Compare reflection
strokes to their own reference. Test the lamp shadow and HUD as well.

In separate capture forks cover Pad.H from P with an opaque screen
on 110–129, then repeat with a permission withdrawal instead. On 130
restore visibility. Test each reflected ray against its own geometry.
A revoked contribution must disappear from every affected view and
history. Keep an authorized second observer unchanged.

## Pressure and timing arms

At 96 enqueue eight independent 16 MiB decoded replacement textures
together. Keep the same requests in the fixed-detail control. Pin old
backing until the complete replacement is usable. Expect at least
256 MiB of distinct old and new backing together before release.
Count it inside the [whole workload](devices.md), including any extra
staging. A late result cannot change the requested mesh level.

First hold one transfer through 120 to test ordering. Then remove all
artificial waits. In native runs require outstanding transfers at
108 and 120, with timestamps and bytes. Preregister a 16-texture variant
(512 MiB overlap) as a separate run. Report both. A run that drains
early supplies no evidence for that contention claim. Unexercised
reference witnesses mean incomplete. Lost candidate witnesses fail.

[Next · Measure through retirement](measurement.md)
