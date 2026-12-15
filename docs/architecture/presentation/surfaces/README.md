# Water and surface marks

[Presentation](../README.md) · [Comparisons](../../../research/surfaces/README.md) · [Proposed checks](../../../../PROGRESS/surfaces.md)

## Shipping target

Walk from a dry bank into a flowing river, dive into a lake and sail
out past the last loaded coastline. Keep the waterline, light and
reflections coherent from either side, through storms, split views and
changes of detail. Swim and float on the same tick in a rendered game
and on a server. Support a side-scrolling canal and a top-down estuary
with native 2D layers.

Paint a trail across terrain tiles, carry a symbol on a moving hull
and layer transient mud over worn paint. Return after streaming or a
restart to the right marks on the right objects. Keep necessary warnings
legible even on a device with limited texture and blending capacity.

**Proposed, unverified.** Build both features on the [same snapshot](../rendering-design.md).
Ichor owns IDs, units, receiver and material meaning, gameplay queries,
saved changes and a minimum readable representation. A renderer can
replace wave synthesis, reflection and projection techniques or caches.

| Follow the decision | Then test |
| --- | --- |
| [Water rules](../../simulation/water.md) → [surface](water.md) → [light paths](transport.md) | [Stream through a shoreline](../../../research/surfaces/shoreline.md) |
| [Decal attachment and blending](decals.md) → [ownership and budgets](marks.md) | [Carry paint across a reload](../../../research/surfaces/marks.md) |

Use [shared authoring](../../tooling/agent-authoring.md) for code, panel and
CLI edits. Preview a pinned revision, change a river spline or rebind a
mark with an expected revision, undo and recapture. Extend
[inspection](../../runtime/streaming/inspection.md) with the winning
volume or receiver, contributing IDs in order, remaining lifetime,
fallback reason, bytes and last GPU frame. Respect observer access.
A preview override never edits a save.

[Next · Compare options](../../../research/surfaces/README.md)
