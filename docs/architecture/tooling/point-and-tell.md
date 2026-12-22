# Point & Tell

[Approved capability](../../decisions-made/point-and-tell.md) · Proposed design · Unverified

Point at the balcony and say “put the lamp here.” The creator sees that
the floor was picked, switches to the railing and keeps the same instruction.
On replay, “shorten this ring” should distinguish the buckle at one landing
from the bell that sounded on the same tick.

## What the creator and agent share

1. Pair the instruction with a bounded, authorized reference. Show the
   resolved target, attachment and proposed reach in the editor and as
   structured fields through the [regular CLI](agent-interface.md).
   Offer a keyboard-accessible way to review and correct it.
2. For a scene, resolve the [object and placement](agent-authoring.md#boundaries-and-identities)
   at the observed revision. Disambiguate a surface or socket within that
   placement. For a [replay](verification-design.md#run-model), pin the run,
   tick and phase. Show the event and emitter when needed to distinguish
   simultaneous occurrences. A historical handle cannot authorize a live edit.
3. Show whether the proposed change affects this take, one instance or
   a reusable rule. Require an explicit choice when ambiguous. Correcting
   the target invalidates the old plan. Re-resolve stale references and
   stop on missing or revoked ones. Never guess a replacement by name.
4. Pass the corrected reference to [ordinary planning](agent-authoring.md#plan-validate-and-commit).
   Pointing, recording speech or correcting the binding makes no project
   edit. A [playable trial](playable-previews.md) can follow.

Keep the creator's instruction and selection separate from committed
Activity. Use authorized reads for more context. Keep speech, transcripts
and scene data out of [support reports](copy-diagnostics.md#what-survives-restart).

[M3 and M6 checks](../../../PROGRESS/creator-workflows.md#point--tell) ·
[Open interaction choices](../../research/creator-workflows.md#point--tell)
