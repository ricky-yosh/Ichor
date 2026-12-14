# Serialization and persistence

Ichor needs distinct, versioned contracts for editable project/scene data, cooked runtime packages, game saves, and runtime snapshots or replay/network data. Share stable type descriptions and validation where useful, but do not make raw ECS memory a durable format.

**Direction:** stable semantic IDs, schema versions and migrations, reference validation, and headless serialization tools. Blood's reflection, code generation, and IO capabilities affect implementation and format selection, not these requirements.

The [game owns save semantics](../game-development-workflows.md#product-capabilities-surfaced-by-the-traces).
How it describes that schema, including whether it uses reflected or explicit
descriptors, remains open. So do the source format and compatibility windows
for mods, peers and old saves.

The [streamed cell proposal](streaming/persistence.md) follows a
persistent edit through retirement and a cold return.

[Detailed research, alternatives, dependencies, and evidence](../../research/subsystems/content/serialization.md) · [World and ECS](world-and-ecs.md) · [Asset pipeline](../delivery/assets.md)
