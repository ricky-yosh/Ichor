# One record, many visible fragments

[Attachment](decals.md) · [Persistence](../../runtime/streaming/persistence.md) · [Mark checks](../../../research/surfaces/mark-checks.md)

**Proposal.** Give each record a stable ID, source generation, revision,
binding and material inputs. Derive fragments, atlas slots and draw lists.

| Lifetime | On eviction and return |
| --- | --- |
| Authored | Reload the immutable placement plus valid overrides. Rebuild affected coverage after edits. |
| Saved | Commit creation, changes and removal by ID through the world save. Keep dirty state pinned on failure. Apply tombstones before drawing. Deduplicate replayed causes. |
| Temporary | Use a bounded pool with birth event and expiry tick. Release on receiver withdrawal or expiry. Never persist or restart a lifetime on reload. |

Index a crossing footprint in every touched cell. Keep one durable owner
and enough versioned data for a loaded neighbour to draw its part alone.
Retire only withdrawn fragments. A mark on a moving actor follows its
[ownership transfer](../../runtime/streaming/persistence.md#when-a-courier-moves-from-a-to-b).
Recheck branch, owner revision, binding, cell lifetime and generation
before publishing. Reject late loads and free old products after fences.
Invalidate baked pages on move, edit or removal. Never draw the same
contribution baked and live.

## Preserve meaning under pressure

Importance is independent of lifetime. Store route, danger and discovery
facts in the game. Reserve space for their permitted cues first, including
temporary warnings. Protect their footprint from overpainting or supply
an equally readable receiver symbol with the same occlusion. Reject an
unsupported configuration before play if neither fits.

Bound instances, per-tile overlap, projected pixels, atlas bytes and
uploads per frame. Within the remaining budget coalesce static layers,
fade distant decoration and recycle expendable marks by priority, age
then ID. Log substitutions, counts and reasons. Shedding a draw cannot
delete a saved change or expose hidden information.

[Next · Force the caps](../../../research/surfaces/marks.md)
