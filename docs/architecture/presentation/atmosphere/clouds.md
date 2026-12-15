# A front that moves through the world

[Weather tracks](../../simulation/weather.md) · [Graph](graph.md) · [Nubis and alternatives](../../../research/atmosphere/clouds.md)

**Proposal.** An artist draws a front in world space, sets a base,
thickness, shape profile and wind, then keys its coverage and evolution.
An agent can edit the same region by stable ID and inspect density,
shadow projection and the active representation at a chosen tick.

## One source of shape

- Move the coarse weather field by its integrated wind or a keyed
  trajectory. Preserve phase through speed changes. Interpolate continuous
  quantities and blend profile weights rather than interpolating type
  IDs. Keep breakup noise anchored to the moving air. Rebase large worlds
  without restarting coordinates.
- Cook a distant layer and a volume from shared coverage and vertical
  profiles. The volume adds internal shape, erosion and light transport.
  Allow local authored 3D density for a cloud bank the player can enter.
  A layer alone cannot qualify an interior. Keep a coarse volume or
  explicitly exclude that traversal on constrained targets.
- During streaming or a quality switch keep the last valid coverage
  and phase. Transition over a bounded overlap, matching optical depth.
  Avoid drawing two opaque cloud decks for one front. Budget both
  representations and their shadows until their last fences.

## Shadow and lighting agreement

For a cheap layer, project from each receiver **toward the sun** to the
layer height and sample the same moving field. For thick clouds compare
integrated extinction along that ray against a cached light-space map.
Account for receiver height and terrain intersecting the cloud. Include
casters outside the camera. Bound the map extent and use a continuous
fallback at its edge. At grazing sun angles cap the projection domain
and transition to the horizon solution. Below the horizon remove direct
sun and its shadow together.

Keep local lamps distinct from the attenuated sun. Feed the cloud's
effect on sky light into probes and reflections without dimming the
same direct light twice. Inspect shadow age, footprint and light vector
alongside the volume. A moving front should darken the same hill across
two views with different quality settings.

[Next · Measure alignment and transition cost](../../../research/atmosphere/front.md)
