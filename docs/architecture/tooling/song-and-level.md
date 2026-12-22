# Change the ending for one level

[Composition](music-authoring.md) · [Trial](playable-previews.md) ·
[Checks](../../../PROGRESS/creator-workflows.md#music-authoring)

**Proposed test, unrun.** Start with project P10, theme A and catalog
generation G4 adopted by the game. Another level also uses A. Each
run uses fresh IDs. Prefix all labels below with `direct/` for M4 and
`trial/` for M5. Compare semantic diffs across copies.

## Save the edit

1. In a private draft compose ending B. Keep A available. Pin editable
   inputs, rights, dependencies and render settings. Edit only this
   level's completion event. Compare the opening and changed ending.
   A tool's own Save leaves P10 and G4 unchanged.
2. Review one [project change](agent-authoring.md#source-choices-and-product-references)
   adding B and selecting its source revision for this event. Inject a
   missing stem and a stale level revision separately. Neither half saves.
   At M4 use direct apply. At M5 first play the proposal privately and
   discard it, then repeat and Accept. Trial playback and temporary
   products never cross over. Try binding the unpublished product via
   `author.asset.reference` in both copies. It must fail without importing.
3. In each copy one transaction T1 yields P11. The other level still selects A.
   Reopen P11 without the trial or draft. Revise B again from source.
   Keep this further edit private during the remaining checks.

## Interrupt the cook

Run this section in both copies. Request a cook explicitly with the edit.
Interrupt after save and before
job dispatch. Retry with the original key. Require T1 once and recover
one [job](agent-interface.md#long-running-work-and-artifact-retrieval) J1.
Fail J1. Show **P11 saved, cook failed, catalog G4, world G4**. Keep the
edit undoable. Block current export using the old product (`CONTENT-023`).

Start J2 with a new attempt key. Undo T1 to P12 while J2 is pending.
Restore both the source graph and level selection together. Redo to P13.
Finish J2 late while B again has identical bytes. Reject publication.
Repeat with revoked publish rights and an intervening catalog change.
In a separate run add a dependent level before Undo. Require a conflict
without partial edits.

## Hear what the game uses

In each copy cook P13 afresh. Publish a complete G5. At M4 check a
session pin and stop. At M5 audition A from G4 and B from G5 under the
offline comparison profile. Leave the running world on G4
until [explicit adoption](../delivery/content-design.md#invalidation-cooking-and-hot-reload).
Trigger before adoption, carry the voice across the switch under lease,
then trigger again. Compare A then B at the dry output against the two
published auditions. The other level
still plays A. Refuse an unsupported live switch and try a reload.
If publication wins a race with Undo, preserve the publication record.
Undo changes the project only. It cannot rewind a voice or change a live pin.
