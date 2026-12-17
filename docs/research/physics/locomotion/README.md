# Character Control · per-character locomotion

**Research candidate [GAP-PHYS-LOCOMOTION](../../../../PROGRESS/scope-review.md).**
No approval, implementation, dependency or Ichor measurements. Start with
the [third-person character](../../../architecture/game-development-workflows.md#3d-third-person-action-game).

**Keep conventional control as the default.** A movement controller with
authored starts, turns and stops, foot IK and powered ragdoll recovery
gives designers direct control over timing. Prefer it for precise jumps,
scripted beats, large crowds and profiles with strict replay or CPU limits.
Qualify those limits even on the conventional path.

**First learned experiment.** Let an individual 3D humanoid opt into learned
balance corrections on a powered body. Keep the authored motion target and
get-up routine. A companion jostled on rough steps is a plausible use
when the direction of a stumble or fall affects play.
Measure whether learning prevents more falls than tuned rules on the
**same body**, then price the whole character against the default.
If full-body contact matters and the rules work as well, keep the rules.
Defer learned get-up and broader goal control until each adds a measurable
benefit. Keep native 2D movement and one-way platforms on their own fixtures.

| Question | Next |
| --- | --- |
| What do the Unity product, papers and example code establish? | [Evidence and limits](evidence.md) |
| Who selects the controller, drives the joints and handles failure? | [Per-character control](control.md) |
| Which data travel across rigs or solvers? | [Training and transfer](transfer.md) |
| How do we isolate policy quality from extra simulation? | [Matched trials](fixtures.md) |
| What would earn another prototype or disqualify a profile? | [Qualification and replay](checks.md) |

The [physics backend decision](../../../decisions-made/physics-backends.md)
still applies. Jolt is a 3D comparison baseline. DeepWoc is a Unity
reference only. No engine, model format or inference provider is selected.
