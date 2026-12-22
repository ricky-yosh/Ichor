# One continuous boundary

[Partition](partition.md) · [Precision evidence](../../../research/streaming/terrain.md) · [Crossing tests](../../../research/streaming/crossing.md)

**Proposed rule.** Address positions by checked signed cell coordinates
and a bounded local offset in a half-open interval. With span 64, −1
maps to cell −1, offset 63. Use floor division on both axes. Reject
overflow. Persistent transforms stay in world space. Subtract a nearby
origin before narrowing to device precision.

Choose local frames per view and simulation domain. At a rebase barrier
translate current and previous transforms, physics queries, joints,
navigation, particles and bounds together. Preserve velocities, sleep,
contacts and stable IDs. Tag local data with an origin revision. Convert
or reject old results. Reproject history only when valid. Distant players
may need separate local domains or higher precision. Require a tested
interaction handoff before claiming both can simulate independently.

## Shared edge, distinct products

- **2D.** Cook tile edges from one source with a neighbour border for
  autotiling, filtering and collider generation. Preserve pixel anchors,
  parallax, painter order and lighting beyond chunk bounds. Join solid
  and one-way contours with neighbour directions and one contact owner.
  Test corners, slopes and undersides. Draw padding cannot add a collider.
- **3D.** Share decoded height samples and normal inputs at a common
  boundary. Stitch coarse and fine indices including corners, or hold
  compatible levels. Morph matching edges together. A skirt may hide
  a gap but supplies no ground. Use a stable collision surface across
  visual changes. Check overhangs and bridge decks separately.
- **Routes.** Where required, validate traversable clearance, filters,
  directed links and both endpoints for the declared agent. Remove links
  and invalidate paths before a neighbour withdraws. Block queries into
  unloaded space explicitly.

An edge edit invalidates both sides. Keep the last compatible set until
new neighbours agree. Publish collision and route changes together.
Invalidate affected horizon tests and stale proxies before showing the
new edge.

[Next · Decide the first safe tick](activation.md)
