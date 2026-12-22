# Destruction as persistent world state

[Simulation](../README.md) · [Alternatives and sources](../../../research/rendering-simulation/destruction.md) · [Milestones](../../../../PROGRESS/destruction.md)

**Proposed, unverified.** An optional service for code-first 2D and 3D
games. A developer can register a breakable asset and a damage policy,
apply a localized hit on a tick, query a passage and react to a released
cluster without choosing a particular solver or opening the editor.

Start from the [three scenes](../../../research/rendering-simulation/destruction-scenes.md).
The wall needs new geometry. The gallery can fail with all its original
pieces intact. The district needs a blocked route long after motion stops.
Keep those operations independent.

| Owner | Responsibility |
| --- | --- |
| Game code | Choose materials and damage laws, support rules, persistent interactions, required capabilities, authority and acceptable fallbacks. Decide whether a broken wall opens a route or a falling section causes gameplay damage. |
| Ichor | Own stable identities, versioned recipes, live topology, authoritative damage and pending work, tick ordering, query and event visibility, persistence and tooling. Validate and publish coherent changes. |
| Replaceable providers | Generate cut geometry and collision candidates, estimate loads or stress, integrate bodies and contacts, or rebuild routes. Keep acceleration structures, warm starts and native handles private. Supply typed results and declare any state needed for continuation. |

## One observable change

1. Collect ordered game requests and eligible earlier contacts against
   a pinned world observation. Prepare damage, [geometry and collision](fracture.md)
   off the live world. Evaluate [support](support.md)
   on the resulting graph, including severed and remapped attachments.
   Batch proposals by affected structure. If two edits touch the same
   bond, resolve them in declared order against the preceding result.
2. At the declared pre-physics boundary, validate the target incarnation,
   input revisions, content generation, authority and capacity. Stage
   topology, damage, body replacements, [route guards](rubble.md) and
   semantic events together. Unchanged objects keep their identity.
   Internal queries use the new set as a unit. Reserve replacement bodies and
   event space before retiring the parent. If the adapter cannot stage
   the swap safely, reject that capability. Test a failure on the last
   child and require the original structure and queries to survive.
3. Step physics. Publish the complete change with poses and current
   obstacle occupancy at the [successful tick boundary](../../runtime/step-recovery.md#broken-crossing).
   Contact callbacks only collect observations.
   Impact damage from this step becomes eligible on the next tick.
   Tag events with cause, affected IDs, revision, tick and phase. Render
   interpolated poses only across continuous samples.

Follow the [existing physics rules](../physics.md) and
[backend agreement](../../../decisions-made/physics-backends.md).
Negotiate dimensions, shape and cut classes, support model, budgets,
snapshot class and optional extensions before play. A crate swap proves
one transition. It cannot qualify a second cut, remote failure or saved
rubble.

[Next · Author and inspect](authoring.md) · [Save, replay and replicate](continuity.md)
