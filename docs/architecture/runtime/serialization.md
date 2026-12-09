# Serialization and persistence

Ichor needs distinct, versioned contracts for editable project/scene data, cooked runtime packages, game saves, and runtime snapshots or replay/network data. Share stable type descriptions and validation where useful, but do not make raw ECS memory a durable format.

**Direction:** stable semantic IDs, schema versions and migrations, reference validation, and headless serialization tools. Blood's reflection, code generation, and IO capabilities affect implementation and format selection, not these requirements.

**Open:** text-first source versus a database/container; game-owned versus reflected save schemas; compatibility guarantees for mods, peers, and old saves.

[Detailed research, alternatives, dependencies, and evidence](../../research/subsystems/content/serialization.md) · [World and ECS](world-and-ecs.md) · [Asset pipeline](../delivery/assets.md)
