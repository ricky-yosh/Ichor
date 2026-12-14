# Eviction without forgetting the world

[Identity](../ecs-design.md#identity-layers) · [Save ownership](../serialization.md) · [Return test](../../../research/streaming/return.md)

**Proposal.** Give each [placement](../../identity-and-ownership.md) one
durable key. Include instance, source persistent ID and placement or
override. Use stable game-assigned IDs for runtime spawns. A move keeps
its ID. Cell membership, load order and live handles can change.

## What survives

Keep the cooked base and its dependency hashes immutable. For generated
content pin generator, inputs and seed. The game declares which changes
persist, what sleeps or simulates elsewhere and how elapsed time applies.
Record versioned changes by save branch, cell, durable key and revision,
including spawned state, removed-object markers, property changes,
movement and any committed effect IDs needed to prevent replay.

A project edit follows the [authoring transaction](../../tooling/agent-authoring.md)
and invalidates dependent products. Runtime eviction cannot discard
pending authoring work. A play-world change enters the project only
through explicit promotion. Keep saves, undo history and replay separate.

## When a courier moves from A to B

Serialize moves per actor at a world barrier across all request sources.
Require the expected owner and owner revision to still match. A successful
move advances that revision. Reject conflicting moves before they
publish or emit effects. For recovery, key the transaction by branch and ID.
Stage A's removal, B's record and the owner index together. Require the
expected predecessor save revision at durable publication. A delayed
writer cannot overwrite a newer commit.

One durable commit record selects the complete change. Recovery selects
A before commit and B afterwards. Ignore unpublished fragments and
apply each transaction ID at most once. Either cell must consult this same index
before spawning, even if its neighbour is absent. Block activation if
the committed index and payloads disagree.

## Safe retirement and return

1. At a barrier stop admitting new users of the retiring set. Drain or
   explicitly reject pending edits. Capture a consistent revision.
   Keep the previous committed version recoverable through publication.
2. Acknowledge durability separately from a live edit. Release the dirty
   pin only if the acknowledged revision still matches. A racing write
   requires another save. On failure retain the state and report pressure.
   Retire links, events and handles together. Soft references report
   unloaded by stable ID. Hard dependants pin or retire together.
3. Load a compatible base plus the latest committed changes before
   activating. Reconcile ownership once, apply removals before spawning,
   resolve links and allocate fresh handles. Reject stale loads, duplicate
   IDs and unsupported migrations without overwriting a good save.
   Retrying recovery cannot repeat a pickup, reward or actor spawn.

[Next · Diagnose the wait](inspection.md)
