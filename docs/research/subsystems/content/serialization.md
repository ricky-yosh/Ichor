# Serialization and persistence

**Recommendation for review.** Define compatibility separately for authored scenes, cooked data, game saves, and runtime checkpoints. Exercise a field rename and missing plugin across each boundary.

Serialization is a family of contracts, not one universal file format. Keep these products distinct while sharing type descriptions, stable IDs, validation, and migration tools:

| Product | Primary need | Likely representation |
| --- | --- | --- |
| Project, scene, prefab source | reviewable diffs, mergeability, authoring | canonical text or structured text plus external assets |
| Cooked runtime content | fast loading, compact storage, target-specific layout | versioned binary package/index |
| Game save and settings | durable user data across releases | game-owned versioned schema, optionally portable text or binary |
| Network/replay/checkpoint data | bounded cost, determinism and compatibility policy | dedicated protocol/snapshot formats; never assume project-file compatibility |

Do not persist raw ECS memory/layout as a long-lived contract. A diagnostic snapshot can capture transient runtime state, but durable scenes/saves must describe semantic fields and references. The same entity may have different runtime handles after load; persistent entity IDs and an explicit reference-remap pass preserve authored links.

## Architecture to design now

- Give every serialized type and field a stable identity independent of source spelling or component storage layout. Require explicit schema versions and ordered migrations for durable formats.
- Validate types, ranges, required references, duplicate IDs, and unsupported features before mutating the live world. Loading should be transactional or report exactly which partial changes occurred.
- Keep unknown optional fields when round-trip preservation is needed by older tools; do not promise this for every binary codec. Make unknown required data a clear error.
- Support selective game saves: game code chooses durable state and can migrate it. Engine-owned settings and project data have separate versioning policies.
- Define canonical text output and deterministic ordering for stable diffs. Make format conversion and validation callable headlessly and through typed tooling operations, with structured path/field diagnostics.
- Preserve source-level scene/prefab overrides as explicit data. Resolve references only after the complete ID table is known, so ordering does not change meaning.

## Options and evidence

- **Text-first authoring (JSON/TOML/custom):** readable, diffable and easy for agents to inspect/edit; needs canonicalization, diagnostics, and care around large binary payloads. Godot demonstrates text scene/resource files alongside binary export formats and built-in recursive resources ([Godot resources](https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html)).
- **Schema-driven binary:** compact and suitable for network or package boundaries, with generated schema tooling. Protobuf documents compatibility rules, including never reusing deleted field numbers and reserving them ([schema evolution](https://protobuf.dev/programming-guides/proto3/), [best practices](https://protobuf.dev/programming-guides/dos-donts/)). FlatBuffers is another option when direct access to serialized buffers matters, but imposes its schema/compiler and layout model ([evolution](https://flatbuffers.dev/evolution/)). Neither automatically supplies scene semantics, migrations, or a human-friendly authoring workflow.
- **Serde-style data model plus formats:** compile-time adapters can avoid reflection overhead and support multiple formats ([Serde design](https://github.com/serde-rs/serde)). This is a Rust precedent, not a Blood dependency recommendation; Blood's reflection/code generation/interoperability is unknown.
- **ECS snapshots:** useful for debugging, rollback, and replay experiments, but couple to component registration and lifecycle. Treat replay and netcode snapshots as explicit versioned protocols; test determinism separately from save compatibility.

## Dependencies and boundaries

Requires stable type/field identifiers, reflection or generated descriptors, scoped persistent entity IDs, asset IDs, module/plugin registration, validation diagnostics, and a migration registry. Asset cooking consumes the authoring schema; networking and replay may reuse type descriptors but need independent wire/version policies. GUI inspectors and agent RPC should consume the same descriptors and validation results rather than inventing parallel schemas.

## Decisions now

- Keep source authoring, cooked packages, saves, and runtime snapshots as separate products.
- Require semantic schemas, stable IDs, validation, and explicit migration policy for durable data.
- Make serialization inspectable, callable, and testable without a GUI; no raw-memory persistence promise.

## Open questions

- Which project source format best balances human/agent editing, merge conflicts, custom types, and performance? Is text the source of truth with generated binary, or do some resources need a database/container?
- Are game saves primarily game-defined schemas, selected reflected components, or a layered model?
- What compatibility promise applies across engine releases, mods, network peers, and replays? How are unknown fields retained?
- What does Blood provide for reflection, generated code, stable type names, filesystem access, and allocator ownership? Those affect implementation and codec selection; the contracts above do not need to wait.

## Research links

[Godot resource serialization](https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html) · [Protobuf evolution](https://protobuf.dev/programming-guides/proto3/) · [FlatBuffers evolution](https://flatbuffers.dev/evolution/) · [Serde](https://github.com/serde-rs/serde)
