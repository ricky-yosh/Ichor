# Create, split and cut pieces again

[Destruction](README.md) · [Evidence](../../../research/rendering-simulation/destruction-evidence.md) · [Wall test](../../../research/rendering-simulation/destruction-scenes.md#a-the-2d-wall)

**Proposed, unverified.** Keep an immutable cooked asset and a per-instance
record of changes. Give each authored piece a durable local key. Scope
live lineage by world, persistent instance and placement. For a cut, record
the parent, unique operation and assigned child keys in the accepted result.
Retire the parent. Never reuse an array position or physics handle as a
piece ID. Record topology revisions separately from cumulative damage.

## What supplies a replacement?

- **Authored.** Cook hand-drawn seams or generated cells, hierarchy, bonds,
  anchors, exposed surfaces and compound proxies. A variant can prepare
  pieces at spawn if its latency and artifact identity are acceptable.
- **Impact-conditioned.** Select a pattern or project an impact into a
  precomputed basis. Declare what cuts it can actually express.
- **Live.** Intersect the current surviving geometry with the requested
  cut in a declared local frame. Permit new interiors, new bonds and a
  second cut on an already detached piece. Start trials with a line or
  plane. Concave, hollow and multi-material inputs require separate cases.

| Native geometry | Checks before publication |
| --- | --- |
| 2D polygons, holes and tile contours | Close loops, preserve winding and one-way edges, repair adjacency across tile seams, decompose into valid convex fixtures, integrate area mass and planar moment. |
| 3D solids | Validate closed, oriented surfaces, cap cuts with interior material and UVs, check volume, center of mass, inertia tensor, convex proxies, gaps and overlap. Declare open surfaces separately. |

Map old attachments and damaged bonds onto the surviving interfaces.
Distribute capacity and residual damage by the declared material rule.
A new seam cannot silently heal an old crack or duplicate an anchor.
Reject ambiguous attachment mappings. Derive child velocities from the
parent's linear and rotational motion. Account for impulses, lost material,
mass and linear/angular momentum within declared tolerances.

## What if preparation fails?

Pin request, parent state, generator version and due tick. Reject tangencies,
non-finite inputs and invalid slivers or use a declared merge rule and
revalidate. Recheck stale jobs at publication. Worker completion order
cannot choose a gameplay tick. A synchronous profile can stall and fail
its timing test. A delayed profile exposes pending state and intact collision
until the scheduled boundary. Record any authority-chosen reschedule or
fallback for replay. An arbitrary opening cannot fall back to a fixed swap
that changes clearance.

[Next · Evaluate support](support.md)
