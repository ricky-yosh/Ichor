# World state, ECS, and object identity

**Recommendation for review.** Compare archetype and sparse-set storage with both hot iteration and frequent edits. Specify what an authored reference and a live handle mean before selecting their representation.

This note maps the engine-wide world model and the identity layers that let code, assets, serialized projects, runtime instances, and tools refer to the same things. It is research and a recommendation for Ricky to decide; it does not select an ECS library or settle representation details.

For object lifetime across unloaded regions, see the
[streaming comparisons](../../streaming/README.md).

## Capability map

| Capability | Engine responsibility | Depends on |
| --- | --- | --- |
| World/context | Own runtime state, services/resources, lifecycle, and isolation between simulations or play sessions | Application/module lifecycle; platform memory model |
| Entities and components | Compose game state from typed data; query and mutate it | Blood type/layout/reflection model; scheduler access rules |
| Relationships and hierarchy | Represent parent-child transforms, ownership, references, and other typed links | Transform propagation; scene serialization; deletion policy |
| Structural mutation | Add/remove components, spawn/despawn, and apply deferred edits at defined boundaries | Scheduler; change tracking; tool transaction model |
| Discovery and reflection | Enumerate registered types, fields, constraints, and operations for GUI, CLI, RPC, validation, and agents | Blood metadata or generated schema; plugin registration |
| Identity and references | Resolve objects consistently within a world, project, asset catalog, network session, and saved data | Serialization; asset registry; replication; session revisions |
| Deterministic state access | Snapshot, compare, replay, test, and debug state | Stable iteration/order policy; controlled clocks; serialization |

## Architecture patterns in established engines

| Pattern | Evidence and useful lesson | Cost / fit question for Ichor |
| --- | --- | --- |
| Archetype/table ECS | Bevy and Flecs group entities by component composition, enabling dense table iteration and cached matching queries. Bevy makes systems and access declarations the normal code-first model; Flecs adds broad runtime relationships and query language. [Bevy ECS](https://docs.rs/bevy/latest/bevy/ecs/index.html) · [Flecs queries](https://www.flecs.dev/flecs/Queries.html) | Component add/remove can move rows and invalidate assumptions about storage locations. Archetype count can grow with many combinations. Check structural-change frequency, query shape, and reflection needs against real workloads. |
| Sparse-set ECS | EnTT uses opaque entity identifiers with a version and sparse-set component storage. This can make component changes and independent pools straightforward while keeping iteration over selected pools dense. [EnTT ECS guide](https://github.com/skypjack/entt/wiki/Crash-Course%3A-entity-component-system) · [entity version implementation](https://github.com/skypjack/entt/blob/main/src/entt/entity/entity.hpp) | Multi-component joins and scheduling/access metadata differ from archetype tables. Evaluate cache behavior and whether the library's language/runtime assumptions fit Blood. |
| Actor plus components and scene hierarchy | Unreal Actors are spawnable world objects with Components; SceneComponents provide transform-bearing attachment hierarchy, while Actor Components represent behavior/capabilities. [Unreal Actors](https://dev.epicgames.com/documentation/unreal-engine/actors-in-unreal-engine) · [Unreal Components](https://dev.epicgames.com/documentation/unreal-engine/components-in-unreal-engine) | Familiar object-oriented authoring and direct lifecycle hooks, but per-object tick and identity become tempting default abstractions. Ichor can retain understandable authored objects without making every runtime operation object-centric. |
| ECS with world-scoped entity handles | Bevy and Unity expose entity identifiers whose validity is tied to a World/EntityManager. Unity documents index reuse guarded by a version number. [Bevy Entity](https://docs.rs/bevy/latest/bevy/ecs/entity/struct.Entity.html) · [Unity entity versions](https://docs.unity.cn/Packages/com.unity.entities%401.0/manual/systems-version-numbers.html) | Correct for fast runtime references, but not a durable project/save/network identity by itself. A handle should communicate its owner/lifetime and fail cleanly when stale. |

These patterns are compatible at the conceptual layer: an engine can expose entity/component composition, explicit relationships, and authored hierarchy while choosing different storage internally. A hybrid is plausible, but should be justified by measured access patterns rather than selected to avoid the tradeoffs of any one model.

## Identity layers and proposed semantics

Treat “object ID” as a family of identities with documented lifetimes. Do not expose storage indices as durable identity.

| Identity | Lifetime / owner | Meaning and expected behavior |
| --- | --- | --- |
| Runtime entity handle | One world instance | Fast opaque handle; validates world ownership and generation. Destroying an entity invalidates the old handle, even if storage is reused. Never serialize as a durable project reference. |
| Persistent authored object ID | Scene/project data | Survives rename, reparent, save/reload, and file relocation. Duplication creates a new ID. Paths and names remain useful human-readable selectors, not keys. |
| Asset ID | Project asset catalog | Stable reference to an asset despite moves/renames; content/import revision tracks changed data separately. |
| Network identity | Replication session or authority | Maps an entity across peers and handles spawn/despawn/authority semantics. It need not equal a local runtime handle or authored ID. |
| Session revision | Shared authoritative editing state | Identifies the state a mutation was based on. Enables conflict detection without changing object identity. Object-level revisions are simpler; field-level merge requires explicit conflict semantics. |

Recommended conceptual rule: persistent IDs resolve authored objects; world-scoped generational handles resolve live objects; paths/names are selectors; revisions detect stale writes. Scene instantiation must explicitly map authored IDs to one or more live handles. The engine should expose this mapping to tests and tools so agents can unambiguously say “edit the placed object” or “change this particular running instance.” This is a recommendation, not an approved decision.

### Tool and agent workflows

- A schema/discovery call lists worlds, registered component types, fields, relationship types, constraints, and supported mutations; generated CLI help and GUI inspectors use the same metadata.
- Reads return both the opaque identity and contextual labels/path, plus the world/session revision. Mutations specify identity, expected revision, and typed values, then return success or a structured stale/missing/invalid/conflict error.
- Runtime writes enter through the authoritative mutation boundary at a safe scheduler point. A separate development-only debug CLI can expose traces, validation, snapshots, and controlled stepping without adding those controls to shipped player interfaces.
- Headless tests create isolated worlds, seed state through typed APIs, run the same schedules, and assert by persistent/runtime identity. Snapshot/replay support requires the engine to define deterministic state and ordering separately from ID encoding.
- No agent needs to operate the GUI for routine creation, inspection, mutation, test, or debugging. GUI and agents are clients of shared world/session state.

## Decision order and dependencies

1. **Lifetime and identity contract** (decidable now): distinguish runtime handles from durable authored and asset identity; define stale-handle behavior, rename/duplicate semantics, and which references survive save/reload.
2. **World boundaries and mutation authority** (decidable at the conceptual level): identify independent worlds/sessions and the boundary at which code, GUI, CLI, RPC, and agents commit edits.
3. **Relationship semantics** (mostly decidable now): define hierarchy/parenting versus general typed relationships, ownership, and what happens to children/references on deletion.
4. **ECS storage and query API** (defer final choice): evaluate archetype/table, sparse-set, or hybrid approaches against intended workload and Blood integration constraints.
5. **Reflection and component registration mechanism** (Blood-dependent): decide whether metadata is compiler-provided, declared in Blood, generated, or supplied by registration descriptors.
6. **Wire/storage ID encoding, schema migration, and replicated IDs** (partly Blood-dependent): choose only after serialization, asset catalog, networking, and Blood ABI/module boundaries are understood.

## Blood unknowns

The project has no published Blood specification or usable toolchain evidence yet ([Blood research log](../../blood.md)). Therefore keep this API language-neutral until the language establishes: value layout and ownership; type reflection and stable type names; generics/constraints; FFI and callback rules for reusable ECS libraries; compile/module/plugin loading; atomic/task/thread support; target architectures and integer widths; and generated-code support. None of these unknowns should shrink the intended engine scope. They affect implementation and interoperability choices, not whether Ichor needs worlds, components, relationships, stable authored references, serialization, or tool-visible state.

## Open questions for review

- Should a world handle be a pair `(world/session, entity generation)` or an opaque token resolved by the shared session service? The former is compact and direct; the latter hides representation and can support remote clients.
- Is the authored scene model also the editor's live world, or does edit mode maintain authored state separately from a play-world clone? Either way, promotion of play changes must be explicit.
- How should nested scene instances map authored IDs when the same source appears many times? Candidate: `(instance ID, source object ID)` composite identity, with a separately addressable override layer.
- Are generic relationships first-class queryable data, or should only transform hierarchy be built in initially? Preserve generality in the model, then assess ergonomics and implementation cost.
- What consistency policy is required for concurrent edits: whole-object revision checks, field revisions, or transactions with explicit merge rules?
- Which representative workloads should benchmark storage: 2D crowds/projectiles, 3D rendering entities, editor-heavy structural changes, and simulation/replay? Game examples validate a general engine; they do not bound its scope.

## Primary references

- [Bevy ECS guide](https://docs.rs/bevy/latest/bevy/ecs/index.html) and [Bevy Entity API](https://docs.rs/bevy/latest/bevy/ecs/entity/struct.Entity.html)
- [Flecs queries](https://www.flecs.dev/flecs/Queries.html) and [Flecs relationships](https://www.flecs.dev/flecs/Relationships.html)
- [EnTT ECS guide](https://github.com/skypjack/entt/wiki/Crash-Course%3A-entity-component-system) and [entity identifier source](https://github.com/skypjack/entt/blob/main/src/entt/entity/entity.hpp)
- [Unity entity version numbers](https://docs.unity.cn/Packages/com.unity.entities%401.0/manual/systems-version-numbers.html)
- [Unreal Actors](https://dev.epicgames.com/documentation/unreal-engine/actors-in-unreal-engine) and [Components](https://dev.epicgames.com/documentation/unreal-engine/components-in-unreal-engine)
- [Godot ResourceUID](https://docs.godotengine.org/en/stable/classes/class_resourceuid.html), an asset-reference precedent for stable identity distinct from file path.
