# Save, replay and replicate a changing structure

[Destruction](README.md) · [Physics snapshot classes](../physics.md#fixture-profile-contracts) · [Networking](../networking.md)

**Proposed, unverified.** Give each world a checkpoint at a published tick
and phase. Bind subsequent changes to their causal IDs and base/result
revisions. Compact changes into new checkpoints without losing live IDs,
deletions, pending work or the ability to reconnect.

Keep the replay archive separate from the bounded delivery log. Preserve
an epoch and sequence floor for expired commands so an old request cannot
become new after compaction. Pin acknowledgement, retention and resnapshot
rules per profile. Tool requests retain [session retry semantics](../../tooling/session-design.md#mutations-and-retries).

## What must cross a restart?

- Record schema, rule and asset versions, content hashes, instance and
  piece lineage, active clusters, bonds, anchors, damage, pending waves,
  scheduled operations and already consumed causes. Keep keyed changes
  against immutable authored assets for small saves.
- For new geometry retain canonical topology, interfaces, material and
  collision descriptions or a recoverable content-addressed artifact.
  A seed alone cannot reproduce a changed cutter. Include authoritative
  moving poses, velocities, rest state, proxy membership, blocked regions
  and ownership across cells. Rebuild indexes behind safe route guards.
- Validate and stage the entire restore. Rebind fresh live handles. Migrate
  missing pieces, changed bonds and cut artifacts only through a tested
  mapping. Reject incompatible data before replacing the current world.
  Test a save during a cut, between overload and release, in flight and
  after compaction. Continue each trace and check the next interaction.

## Three different promises

| Promise | Cost and check |
| --- | --- |
| Portable progression | Restore declared gameplay facts and passage probes. A game may allow settling to a known state at a checkpoint. Record the loss of motion explicitly. |
| Exact continuation in a pinned profile | Preserve needed contact caches, solver history, pending inputs, versions and numeric policy. Recompute from inputs and compare per-tick hashes and ordered events. Playing back recorded splits only tests outcome playback. |
| Authoritative multiplayer | Send validated outcomes and corrections. More bandwidth buys independence from cross-machine fracture determinism. Input-only lockstep needs separate cross-target proof. |

For a server or host profile, validate target, authority, time, rate and
operation preconditions. Replicate reliable ordered changes for damage,
cuts, membership and removals. Use replaceable pose samples keyed to the
matching topology. A joining client receives a consistent region checkpoint,
boundary dependencies and subsequent deltas. Buffer or resync on gaps.
Reject duplicate, stale and mismatched updates. Keep prediction cosmetic
until rollback of collision and gameplay effects is proven.

Test loss, reorder, duplicate commands, late join, interest changes and a
rewind over a break. Compare authoritative passage and damage after catch-up,
bytes and convergence time. Follow [effect commit and deduplication](../integration-workflow.md)
for audio and external intents. A sound already played cannot be undone.

[Next · Inspect the cause](authoring.md)
