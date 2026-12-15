# A · The shop window

[Controls](fixtures.md) · [View rules](../../architecture/presentation/geometry/visibility.md) · [Scoring](checks.md)

**Proposed scene.** Build 16 blocks on each side from z=20 at 8 m
intervals. Set façades at x=±6, height 12 m. Repeat 128 individually
tagged props per block behind opaque returns, open alleys, glass and
slatted screens. Use a directional sun, two shadow cascades and a planar
mirror. Keep the following sight lines clear of other geometry.

## Three independent witnesses

Hold the eye at (0, 1.6, 0) through tick 119.

- Move a sphere of radius 0.4 from (14, 5, 10) to (14, 5, 11). With
  direction toward the sun (2, 1, 0), its initial shadow lands at
  (4, 0, 10). The caster lies outside the eye frustum. Track its moving
  receiver mask and caster ID.
- A vertical mirror at z=15 spans x=−4 to −2 and y=0 to 3. A beacon at
  (−6, 1.6, −5) appears at virtual z=35. Its ray crosses the pane at
  x≈−2.57. Require the reflection ID and its final mirror pixels.
- An opaque gate across x=±1 at z=12 hides a marker at (0, 1.6, 18).
  Lift it clear at tick 60. Require the marker on that frame. Repeat
  with an edited wall, an invalidated proxy and a narrow opening.

From 120–479 move to z=116. Interpolate yaw from 0° through alternating
±45° keys every 60 ticks, positive toward +X. At 480 cut back to the
initial pose, gate open. Retract the marker at 120 and restore it at
480 to keep the route clear. Repeat with the second viewport resized
and with the caster crossing a cascade boundary. Remove each witness
individually to prove the matching reference actually changes.

## Break the visibility proof

Compare scan, index and frustum individually. At fixed detail toggle CPU
occluders, current depth and temporal scheduling. At 60 offer the previous
gate depth to the retest after building current depth. Also overflow the
deferred list. The snapshot stays immutable. Reject stale data and draw
unresolved work immediately. Repeat with a shutter crossing the mirror
ray and the sun path. Check first-frame recovery against each view's
reference. Measure second-pass draws and waits. Glass and holes must
never seal an alley.

[Next · An open-ground control](ridge.md)
