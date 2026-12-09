# ECS storage, ownership, and identity

**Status: proposed design deep dive.** This document refines [world state and ECS](world-and-ecs.md), [object identity and ownership](../identity-and-ownership.md), and the [world-identity research](../../research/subsystems/core/world-identity.md). It does not select an ECS library or claim that Blood has a particular ABI. Ichor remains a general-purpose 2D/3D engine, uses the shared JSON-RPC control surface, and keeps game code behind Ichor's physics API ([accepted decisions](../../decisions-made/README.md)).

## Design boundary

The authoritative runtime is an isolated **world**. A world owns entities, component storage, relationship data, resources, change tracking, and the registry used to validate component types. A system reads and writes world state at a scheduler-defined point; tools and agents submit typed mutations through the same authoritative boundary. A world may be an edit world, play world, headless test world, or server world, but a live handle never silently crosses that boundary.

The public model is intentionally simpler than the storage implementation:

```text
World
  ├─ generational live entity handles
  ├─ typed components and non-entity resources
  ├─ typed relationships (including optional hierarchy)
  ├─ reflection/type descriptors and validation
  └─ deferred structural commands + change events
```

ECS is composition and query, not the sole ownership model. A parent-child transform relationship, an asset reference, and a shared service have different semantics and should not be forced into a flat component bag.

## Proposed storage and ownership model

1. **Dense hot data.** Store component values in a data-oriented layout suitable for dense query iteration. The first implementation should be allowed to use archetype/table, sparse-set, or a hybrid behind the same query contract. Storage locations and row indices are private and are never serialized or exposed as identity.
2. **Stable handles.** A live handle contains (or resolves through) a world identity, entity slot/index, and generation/version. The world identity includes a non-reused world incarnation/epoch (including across session restart, or an opaque session token is used). Destroying an entity invalidates outstanding handles; reusing a slot cannot make an old handle target the new entity.
3. **Relationships.** Keep parent/child hierarchy and general typed links queryable. Each relationship kind declares its ownership/deletion policy (detach, cascade with deterministic order, or reject), cycle policy, and cross-world policy. Relationship targets are handles at runtime and persistent IDs in authored data; a relationship must not become a dangling integer after load or deletion.
4. **Resources.** World-scoped resources are typed, singleton-like services/state and are distinct from entities. They participate in scheduler access declarations and snapshots according to their descriptor.
5. **Structural commands.** Spawn/despawn and add/remove component operations are deferred commands. They are applied at named scheduler barriers, with deterministic command ordering within a transaction. Ordinary field writes use the world mutation API and are validated before commit.
6. **Reflection as a companion API.** Registered descriptors expose stable type/field identities, value constraints, relationship kinds, and supported operations. Typed Blood APIs remain the normal game API; descriptors power inspectors, JSON-RPC, validation, serialization, and agent discovery.

This ownership model makes the live world authoritative without making a raw ECS layout a save format. It also permits an editor to maintain authored state separately from a play-world clone; promotion of play changes must remain an explicit edit.

## Identity layers

Identity is a lifetime contract, not one integer namespace.

| Identity | Owner and lifetime | Contract |
| --- | --- | --- |
| `RuntimeEntityHandle` | One world incarnation | Opaque, generational, world-scoped; stale, foreign, or prior-incarnation handles fail with a structured error. Never a durable scene/save key. |
| `PersistentObjectId` | Authored project/scene | Survives rename, reparent, move, save, and reload. Duplication allocates a new ID. Paths/names are selectors only. |
| `AssetId` | Project asset catalog | Stable across asset moves/renames; content/import revision is separate. |
| `NetworkEntityId` | Replication session/authority | Maps peer-visible entities and authority; need not equal either local handle or authored ID. |
| `SessionRevision` (target revision) | Authoritative target/session | Identifies the state read by a mutation for the named project, session, or world target. It detects stale writes; it does not identify an object or simulation observation tick. |
| `ComponentTypeId` / `FieldId` | Schema/type registry | Stable semantic IDs for descriptors and durable data; source spelling and storage layout may change. |

Scene instantiation produces an explicit mapping from `(scene instance ID, source PersistentObjectId, placement/override ID)` to exactly one live handle for that placement. Runtime-spawned objects may have no authored source. Nested instances and override layers must preserve the source identity while making each placement addressable; lookup of all placements returns a deterministic ordered set.

## Mutation, query, and schedule contract

Queries express required, optional, and excluded components plus relationship/resource access. A query result is valid only for the access scope in which it was obtained; structural changes are not performed through an iteration unless the scheduler explicitly supplies a safe command buffer. Systems declare or expose read/write access so scheduling can derive conflict edges. The scheduler's named sets and barriers remain the integration surface ([scheduling](scheduling.md)).

Reads and mutations return contextual identity and the observed target-level `SessionRevision`. A mutation includes the target identity, expected revision (when conflict detection is requested), and typed values. A state-dependent live-world write also includes a safe-point observation precondition (world epoch, observation sequence, simulation tick, safe-point ID, and scheduler phase); it is rejected as stale if the observation no longer holds. Validation occurs before a commit; failure reports missing/foreign/stale/invalid/conflict details and leaves the transaction unchanged. External edits enter at a synchronization point rather than racing a system.

Change events identify semantic entity/component/field changes, not storage moves. The proposed ordering domain is explicit per target and safe-point/barrier; events in one domain have a total sequence, while cross-domain order is not implied. Deterministic stepping and replay must record the domain and sequence rather than infer order from worker completion.

## Storage options and emerging approaches

| Approach | Strength | Cost / fit question |
| --- | --- | --- |
| Archetype/table | Dense multi-component iteration and natural access matching; Bevy and Flecs are precedents. | Add/remove can move rows; many component combinations can create archetype pressure. |
| Sparse-set pools | Straightforward independent pools, cheap component add/remove, dense per-component iteration; EnTT is a precedent. | Joins and query planning need explicit work; locality for wide joins must be measured. |
| Hybrid | Use tables for stable hot compositions and pools/side stores for sparse or editor-heavy data. | More invariants, migration paths, and diagnostics; easy to choose by intuition instead of workload. |
| Object hierarchy plus components | Familiar authoring and lifecycle hooks; Unreal is a precedent. | Per-object ticking and hierarchy-centric ownership can undermine data-oriented scheduling. |
| Runtime graph / relationship-first ECS | Rich links, reflection, and dynamic query semantics; Flecs is a precedent. | Broad dynamic query language may overcomplicate a smaller typed Blood API. |

The recommendation is to benchmark archetype, sparse-set, and a narrowly scoped hybrid against representative 2D crowds/projectiles, 3D render sets, editor structural churn, and replay/snapshot workloads. No implementation choice is justified until Blood's value layout, reflection, generics, callbacks, threading, module loading, and allocator ownership are known.

## Testable contracts

These IDs are proposed contract IDs for headless tests, RPC conformance, and future design reviews. They describe observable behavior, not a particular encoding.

| ID | Contract and minimum test |
| --- | --- |
| `ECS-WORLD-001` | A handle from world A is rejected by world B; a destroyed handle is rejected after slot reuse; a handle from a prior world incarnation is rejected after restart/recreation. |
| `ECS-ID-001` | Rename, reparent, save, reload, and file move preserve `PersistentObjectId`; duplicate allocates a distinct ID. |
| `ECS-ID-002` | Two scene placements resolve the same source object to distinct live handles, and `(instance, source, placement)` lookup is unique and discoverable. |
| `ECS-ID-003` | Runtime handle values are absent from durable scene data; load remaps references through persistent IDs. |
| `ECS-ID-004` | Asset move preserves `AssetId`; reimport changes content revision without changing the reference. |
| `ECS-COMP-001` | Registering a component exposes stable type/field descriptors, constraints, and queryability to typed code and JSON-RPC. |
| `ECS-COMP-002` | Add/remove components and spawn/despawn apply only at the declared barrier; no iterator observes a partially applied structural edit. |
| `ECS-QUERY-001` | Required/optional/excluded component and relationship queries return the same semantic set regardless of storage backend. |
| `ECS-OWN-001` | A relationship deletion follows its declared policy (detach, cascade, or reject); it never leaves an unresolved target. |
| `ECS-MUT-001` | Invalid typed writes and invalid references produce structured diagnostics and no partial transaction. |
| `ECS-MUT-002` | A mutation with an old expected `SessionRevision` returns stale/conflict and does not overwrite newer state. |
| `ECS-SCHED-001` | Conflicting system access is ordered or rejected; independent systems may run in parallel without changing contract-visible results. |
| `ECS-SCHED-002` | Opaque/native systems without enforceable runtime access tracking run on an exclusive scheduler lane (or are rejected); a declaration alone cannot authorize concurrent world mutation. |
| `ECS-REL-001` | A relationship descriptor declares deletion, cascade order, cycle, and cross-world policy; deletion follows it without unresolved targets. |
| `ECS-OBS-001` | A state-dependent live-world write with an old world epoch/observation sequence/tick/safe-point/phase precondition is rejected at its safe point and does not partially commit. |
| `ECS-EVENT-001` | Events carry an explicit target/barrier ordering domain and sequence; replay never relies on incidental worker completion order. |
| `ECS-CHANGE-001` | A component value change reports semantic identity and field, not a table row or storage address. |
| `ECS-SNAP-001` | A diagnostic snapshot can round-trip semantic state while allowing different live handles after reload. |

## Unresolved choices and gates

- Choose archetype, sparse-set, or hybrid only after benchmark workloads and Blood integration tests.
- Decide whether handles are a compact `(world, index, generation)` value or an opaque token resolved by a session service; both must satisfy `ECS-WORLD-001`.
- Decide whether edit mode and play mode share a world or use an explicit clone; define promotion and conflict behavior either way.
- Specify generic relationship query syntax, hierarchy transform ownership, and concrete relationship deletion/cascade/cycle/cross-world policies.
- Select object-level revisions, field revisions, or explicit transactions with merge rules.
- Define deterministic iteration ordering and replay guarantees (same machine, same build, cross-platform, or network lockstep); retain explicit per-target/barrier event ordering domains.
- Determine whether descriptors come from Blood reflection, generated metadata, or explicit registration, and how plugins migrate component schemas.
- Define durable ID encoding, collision handling, network remapping, and unknown-field preservation with serialization/networking designs.

## Evidence and verification status

Primary references used for the comparison are [Bevy ECS and Entity](https://docs.rs/bevy/latest/bevy/ecs/index.html), [Flecs relationships](https://www.flecs.dev/flecs/Relationships.html) and [queries](https://www.flecs.dev/flecs/Queries.html), [EnTT ECS guide](https://github.com/skypjack/entt/wiki/Crash-Course%3A-entity-component-system), [Unity entity versions](https://docs.unity.cn/Packages/com.unity.entities%401.0/manual/systems-version-numbers.html), [Unreal Actors](https://dev.epicgames.com/documentation/en-us/unreal-engine/actors-in-unreal-engine), and [Godot ResourceUID](https://docs.godotengine.org/en/stable/classes/class_resourceuid.html). These are precedent and behavior sources, not selected dependencies.

At review time, the GitHub EnTT URL redirected successfully, but the environment's network proxy returned HTTP 403 for the docs.rs, Flecs, Unity, Unreal, and Godot hosts. The links are therefore recorded as primary-source evidence to recheck during implementation review; claims above also preserve the existing repository research rather than treating unavailable fetches as verification.

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
