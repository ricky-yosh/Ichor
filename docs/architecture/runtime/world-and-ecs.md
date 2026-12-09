# World state and ECS

## Proposed direction

Use an engine-owned world as the authoritative runtime model. An entity handle identifies a live entity within its world. Components are typed data; systems query and transform that data. Include first-class relationships/hierarchies and non-entity resources because transforms, ownership, and shared engine services are not all naturally represented as flat component bags. Prefer data-oriented storage for hot iteration, while keeping the public model understandable to game authors and tools.

Expose a reflection/metadata layer for registered component types, fields, constraints, and presentation hints. That metadata feeds inspectors, JSON-RPC schemas, serialization, validation, and agent-readable capability discovery. Typed Blood APIs remain the normal programming interface; reflective access is a companion interface for tooling and dynamic content.

## Alternatives

- **Archetype ECS (Bevy-like):** strong iteration locality and access-based parallel scheduling; structural changes may move rows and invalidate assumptions.
- **Entity/component graph (Flecs-like):** relationships, queries, and runtime type metadata are expressive; broad dynamic query features can complicate a smaller static-language authoring API.
- **Object hierarchy with components:** familiar for scene workflows, but risks making ownership/hierarchy the only composition model and encouraging per-object update loops.

Use Bevy’s ECS as a code-first composition reference and Flecs as a reference for relationship semantics and introspection, not as a decision to adopt either implementation wholesale ([Bevy ECS](https://docs.rs/bevy/latest/bevy/ecs/index.html), [Flecs relationships](https://www.flecs.dev/flecs/Relationships.html)).

## Dependencies and open questions

World inspection requires reflection, stable IDs, and change events. Persistence and network replication require explicit identity and reference remapping. GUI/agent edits need validation and transactional mutation APIs. Decide later whether hierarchy is a built-in relation, a dedicated transform graph, or both; how queries express optional/excluded components; and how component registration maps to Blood types.

## Blood-dependent

Blood’s type metadata, generics, value layout, ownership, and runtime module model determine how ergonomic a typed ECS API can be and whether user components can be reflected without code generation. Keep the conceptual entity/component API language-neutral until those facts are published.

[Read the comparative subsystem research](../../research/subsystems/core/world-identity.md)
