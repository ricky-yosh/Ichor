# What to request

[Target](README.md) · [Partition evidence](../../../research/streaming/partition.md) · [High-speed route](../../../research/streaming/crossing.md)

**Proposed baseline.** Use a signed XY chunk grid in native 2D and an
XZ grid for 3D exteriors. Add explicit vertical bands for stacked spaces,
room groups and portal links for interiors. Include world, region and
layer in each key. Keep always-live services separate. Allow a dense
city block to use smaller products than a sparse hillside. Measure
fan-out before introducing adaptive partitions.

At cook time index each placement once. Neighbours reference spanning
objects by ID and bounds. Keep storage bundles, gameplay cells, render
batches and navigation tiles independently sized. A versioned manifest
ties each cell to its [content closure](../../delivery/content-design.md),
border samples, generation recipe, required actors, links, collision,
optional visuals and byte estimates. Group cyclic hard dependencies.
Reject unbounded closures, duplicate owners and missing required products
before publishing. Budget the whole group.

## Demand over time

1. Pin current players, ongoing interactions, swept motion and required
   neighbours. A portal or explicit teleport adds a destination and its
   safety margin. A remote camera may request pictures only.
2. Start with a surrounding ring. Compare extending it along the velocity
   and reachable paths of each traveller. A starting lead distance is
   speed bound × measured request-to-playable tail time plus stopping
   distance, body extent and a scheduling margin. Include acceleration
   in the bound. Resample on turns. Prediction can miss.
3. Union demand from independent sources by cell and compatible product
   generation. Preserve each owner's purpose, deadline and cancellation.
   Age waiting work. Use a larger release radius and expiry grace to
   avoid oscillation. Drop speculative work first under pressure.

If safety cannot be established before entry, constrain movement at
the last safe point or use the game's declared wait transition. Report
the miss. Declare how to [handle blocked movement](../../simulation/input.md#when-movement-is-blocked)
in the profile. Never step into absent collision or silently discard input.

[Next · Make boundaries agree](seams.md) · [Budget the overlap](residency.md)
