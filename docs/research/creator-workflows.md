# How should creators point, play and compose?

The [three workflows are approved](../decisions-made/README.md).
These comparisons preserve open questions from the design discussions.
They are untested ideas. Use the [acceptance plan](../../PROGRESS/creator-workflows.md)
as the common baseline for any approach.

## Point & Tell

Compare direct picking, a timeline marker and a searchable list of
events. How quickly can a creator correct the railing or buckle in the
[two examples](../architecture/tooling/point-and-tell.md) without repeating
the request? Try two overlapping targets, a moved surface and a replay
with no isolated sound source. Which context actually helps the agent?
Keep the gesture, shortcut, reference format, speech processing, consent
and retention policy open. Test the typed path with the microphone denied.

The [proposed binding check](../architecture/tooling/point-and-tell.md#correction-across-clients)
borrows the generation check in [Chubby, section 2.4](https://static.usenix.org/events/osdi06/tech/full_papers/burrows/burrows_html/).
Cancelling local work cannot recall a second client's list. A server check
can stop it before a write. Compare approval per edit if agents only prepare
plans and never need delegated execution. No lock service is required.

## Playing the second edit

Compare an isolated copy with an overlay on pinned inputs for the
[same trial](../architecture/tooling/playable-previews.md). Measure time
to control, peak memory, cleanup and the cost of a second change. Start
with [expiry on disconnect](../architecture/tooling/playable-previews.md#finish-the-trial)
and acceptance by the authorized trial owner. Compare resumable leases
or delegated acceptance if interruptions or handoffs lose significant work.

Try adding a floor while keeping a hand-painted sign, entrance and route.
Compare agent-operated tools, shared source parameters and direct procedural
representations. When a wall splits, can the creator reattach the sign
and play again? A second case lengthens a coat during a boarding attempt.
Compare the bell event, isolated sound and final mix to separate a missed
trigger from masking. Keep the original inputs and deadline fixed.

## Composing for play

Compare an integrated studio, a connected DAW and other tool exchanges
on the [same editable theme](../architecture/tooling/music-authoring.md).
Count manual transfers, lost musical edits, stale renders and time to
hear the revision in play. Decide which edits should travel between tools.

[FMOD's bank workflow](https://www.fmod.com/docs/studio/fmod-studio-concepts.html)
separates authoring from loading built content. The [transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
illustrates recovering work requested with a durable save. Neither proves
[Ichor's handoff](../architecture/tooling/song-and-level.md). Compare
publishing first and reviewing a separate binding if a creator requires
every accepted change to have a playable product immediately.

- **Same band, new song.** Do the players respond recognizably to new
  phrasing? Compare a fixed recording, editable arrangement and live part.
- **One take or a reusable idea.** Turn a played object into an instrument.
  Quote a whistle in a flute phrase, then change the whistle. Should the
  phrase remain independent or inherit the change?
- **Two routes to the same ending.** Interrupt the music for a warning.
  Compare finishing, restarting or dropping the phrase. Record what
  actually played on both routes. Judge the musical effect by listening.

These are design probes. They select no adaptive music rules, model,
vendor or engine dependency.
