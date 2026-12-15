# Large-world streaming

[Runtime](../README.md) · [Evidence](../../../research/streaming/README.md) · [Fixtures](../../../research/streaming/fixtures.md) · [Milestones](../../../../PROGRESS/streaming.md)

## Shipping target

Race across a native 2D tile world or drive from a mountain pass into
a 3D city. Keep ground, routes, actors and landmarks continuous through
turns, portals and memory pressure. Redirect a teleport in flight. Arrive
once at the chosen destination with working collision and gameplay on
the first tick. Come back after eviction and find the same changed world.
An artist or agent can explain a stall without loading the missing cell.

**Proposed, unverified.** Support worlds larger than memory with bounded
working sets and explicit failure when a safe transition cannot fit.
Keep game rules identical in a server, a replay and a rendered game.

## Three independent questions

| Question | Evidence for yes | Scope |
| --- | --- | --- |
| Can a proxy be drawn? | A conservative coarse product for this approved generation has valid bindings, coverage and completed upload. It can replace the distant region in this view. | Observer and view |
| Is it playable? | The authority has committed the [complete gameplay set](activation.md) at a named tick. Collision, required actors, saved changes and any required navigation are queryable together. | World, cell and gameplay profile |
| Is full detail loaded? | All products in the pinned visual target for this view are resident, usable and published. A cheaper fallback reports degraded. | View, target and frame |

Report each answer independently. A distant district can be drawable
and inactive. A server can play with both visual lanes absent.
A close view can refine after play starts. Record first actual presentation
separately from readiness. Reevaluate changing demand under a new target.
Invalidate incompatible proxies on edits or withdrawal. Apply
[observer permissions](../../simulation/weather.md) to previews and
cached views before drawing.

## Who decides

Game code declares travel rules, required actors and routes, persistence
and acceptable waits. Ichor owns demand tracking, safe publication,
identity, resource accounting and inspection. Keep spatial indexes, I/O,
compression, storage and adapter implementations replaceable.

Use [conventional LOD and distant proxies](../../presentation/geometry/lod.md)
with the [renderer handoff](../../presentation/geometry/streaming.md)
from `e81151c`. Geometry paging is optional. The [preview presets](../../presentation/presets/README.md)
can vary refinement demand while preserving gameplay admission.

[Next · Divide the world and request it](partition.md) · [Inspect a stalled request](inspection.md)
