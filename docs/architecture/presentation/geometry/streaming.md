# Boundary with world streaming

[Target](README.md) · [Snapshot leases](../rendering-design.md) · [Pressure test](../../../research/geometry/flight.md)

**Proposed handoff.** [World streaming](../../runtime/streaming/README.md)
owns region activation, simulation lifetime and persistence. Rendering
owns asset detail residency.
Page misses never change gameplay admission or despawn an entity.
A GPU request cannot activate a gameplay cell.

| Across the boundary | Minimum information |
| --- | --- |
| World to presentation | Authorized cell, transform and origin revision, stable instance and asset IDs, generation, conservative bounds, required coarse products, activation or withdrawal and cancellation token |
| Presentation to loader | Product and generation, missing dependencies, view demand, projected error, priority, byte estimate and needed-by frame |
| Loader to presentation | Ready, late, cancelled, failed or superseded, product identity, sizes and completion token |
| Presentation to world and tools | Coarse readiness, effective fallback and reason, pressure, outstanding leases and safe retirement |

Require a validated drawable base before presenting a region. Hold the
last valid generation on failed replacement while still authorized.
If no base exists, report blocked readiness to the caller. See the
[admission and memory proposal](../../runtime/streaming/residency.md)
for protected sets and pressure handling.

Combine requests by product and generation. Reserve coarse coverage for
all admitted views. Limit requests per view, age deferred work and report
starvation. Cap outstanding bytes, uploads, scratch, page tables and
old/new overlap. Keep the last valid coarser cut until all dependencies
are decoded, validated and visible to the GPU.
Publish a complete mapping at a frame boundary. Drop obsolete completions
and stop drawing withdrawn content immediately in new snapshots. Retire
old mappings and data only after their last consuming fence. On device
loss invalidate GPU readiness and reacquire the base before refinement.

Through shared [inspection and edits](../../tooling/agent-authoring.md)
let artists and agents pin a view, force a preview level, change a
threshold with a revision check, undo and recapture. Trace an ID from
tick, generation, bounds and rejection reason through projected error,
requested and actual level, page ages, bytes and fences to its draw.
Report delayed GPU observations with their source frame. Keep overrides
out of saves. Expose allowed records only.

[Next · Evaluate the alternatives](../../../research/geometry/README.md)
