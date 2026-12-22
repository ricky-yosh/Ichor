# Runtime architecture

**Design proposal.** A Blood application composes modules that register
types, systems and services. The runtime owns world state. A [project
edit](../tooling/agent-authoring.md#boundaries-and-identities) need not
change a running world. Observe committed changes through the authorized
view of the named target.

| Capability | What it supplies to other subsystems |
| --- | --- |
| [Project and build](code-workflow.md) | Pinned source, candidate catalog and explicit activation |
| [World state and ECS](world-and-ecs.md) | Entity identity, component queries, relationships, type descriptions, and change tracking |
| [World streaming](streaming/README.md) | 2D chunks, 3D cells, playable boundaries, residency and persistent changes |
| [Scheduling](scheduling.md) | Execution order, read/write conflicts, controlled clocks, and a point to apply pending edits |
| [Serialization](serialization.md) | Scene references, schema versions, migrations, and game-owned save data |
| [Scripting and extensibility](scripting-and-extensibility.md) | Registration and lifecycle contracts for game code, engine plugins, and optional mods |

[ECS storage and identity deep dive](ecs-design.md) · [Execution and composition deep dive](execution-design.md)

[Pause and Step](../tooling/session-design.md#pause-and-step) · [Recover a failed tick](step-recovery.md)

**Design first.** Trace a component from registration through inspection, editing, save, and reload. This tests the proposed runtime boundary before we choose an ECS implementation. [Object identity and ownership](../identity-and-ownership.md)
