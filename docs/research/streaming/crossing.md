# A · Cross at speed

[Controls](fixtures.md) · [Boundary rules](../../architecture/runtime/streaming/seams.md) · [Costs](costs.md)

**Proposed track.** Start at x=−150 m. Command +1 m per tick through
tick 300, then −1 m per tick through 600. Use a swept controller
0.8 m wide and 1.8 m tall. Never warp it to the expected position.
Cross x=−128, −64, 0, 64 and 128 twice. Follow the
[fixed camera and readiness schedule](edges.md). Repeat with a 1 cm starting
offset near zero and translated by ±2²⁰ m in X. Force an origin
change at tick 150.

- **2D.** Feet at y=0, upper edge of tile row −1. Stitch the solid
  run across chunks. Pan a half-speed backdrop and an overlapping canopy.
  Check layer order, filtered edges and pivots at 1× and 2×. Repeat with
  a one-way span over x=0. Jump through from below and land from above.
- **3D.** Follow z=8 on a continuous strip. Sample height
  `max(0, abs((z mod 16) − 8) − 2) / 4` metres with nonnegative modulo.
  Alternate 1 m and 2 m grids, lock collision to the fine surface and
  film at a grazing angle. Require a walkable route through the centre
  and a closed side gate. Repeat an edge edit with one stale neighbour.

## Decide the result

Compare one surrounding ring with the same ring plus a forward column.
Log late cells and unused bytes on reversal.
In the unshifted run without the offset delay column 0 gameplay data
until tick 162 as a separate fault.
Expect x=−1 from ticks 149 through 161. Hold the last complete safe step,
flag the wait at 150, then enter at 162. Record each blocked movement
frame on 150–161 as expired. Only fresh input at 162 moves the actor.
Release at 161 in a separate run and require no move at 162. Contrast
the [pending route sample](../surfaces/shoreline.md#controlled-arrivals).

Fail any normal-run hold, fall, snag, duplicated contact effect, open
crack, wrong route or stale border. Proposed limits are 1 mm local
position or support error against the resident track and 1 px of edge
drift. Sweep edge and four-cell corner probes on both sides of the
origin change. Include the worst registration and rebase frames.

[Next · Change destination](teleport.md)
