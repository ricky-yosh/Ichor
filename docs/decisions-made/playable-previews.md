# Playable previews before committing

**D-PLAYABLE-PREVIEW · Approved product commitment, 22 December 2026.**
The [preview service](../../engine/preview/) and [Rune editor](../../editor/README.md)
support isolated play and explicit acceptance. See [remaining creator checks](../../PROGRESS/creator-workflows.md#playable-previews).

Can the creator try a change before it enters the project? Ichor will let
them play the proposal in isolation, then explicitly accept or discard it.
Only the accepted edit can enter project history. Trial play must leave
the live game, saves and shared history alone.

A valid doorway edit can still block the player. Playing after commit
and using Undo exposes the change to other clients and may trigger effects
that Undo cannot reverse. Isolation costs extra state and requires a
freshness check when accepting.

[Trial and acceptance](../architecture/tooling/playable-previews.md)
preserve ordinary authorized editing. The isolation mechanism and lifetime
remain [open](../research/creator-workflows.md#playing-the-second-edit).
