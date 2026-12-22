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
2. Resolve a [placement](agent-authoring.md#boundaries-and-identities)
   and surface or socket at the observed revision. For a viewport pick,
   also pin the displayed [frame and view](frontend-integration.md),
   including its camera, geometry and observation. If correspondence is
   lost, offer a fresh pick or an authorized list. For a [replay](verification-design.md#run-model)
   pin the run, tick, phase, emitter and event occurrence within its
   ordering domain. Two rings from one bell can share a tick.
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

## Correction across clients

**Proposed default.** Give each supervised task a private identity and
binding version at the backend. Scope its authority to the delegator,
writer, allowed actions, target, attachment, reach and expiry. Grant
planning first. Trial and commit need explicit authority. A replay or
generated object is evidence only. Require a current editable source,
instance override or game-declared rule before proposing a durable write.

Expose grant, inspect, correct and revoke through the authorized
[catalog](agent-discovery.md#shared-catalog-model). Return an opaque task
reference and binding version. Require both for delegated requests, including
resubmission without a plan token. Bind them to authenticated authority.
A reference alone conveys no rights. Revocation closes the grant.

Serialize correction with commit. Require authority, the expected binding
version and a [retry key](session-design.md#mutations-and-retries) to correct.
Until acknowledged, show correction as pending. A successful correction
advances only the binding version. Reject
old delegated work at the point of effect, including delayed work. After
restart recover the current binding or refuse the delegation. Never give
the supervised client an unrestricted alternative credential.

### Floor to railing

1. Disconnect B holding a floor plan. A corrects the target to the railing.
   Lose the reply and retry. Require one version advance and no project edit.
   Reconnect B and reread the binding. Require the railing.
2. At the same project revision try B's token, then its original list with
   the obsolete task version and a fresh key after token expiry. Strip the
   task context from a direct `edit.apply` too. Require zero edits, even
   if A later picks the floor again. Repeat after revocation. A separately
   authorized direct edit still works.
3. Reverse the order. B commits first and loses the reply. A then corrects
   the target. Recover B's original transaction by its retry binding.
   The lamp stays on the floor. Offer eligible [Undo](session-design.md#reversing-an-agent-edit).

At M5 repeat the first race with [a played proposal](playable-previews.md#finish-the-trial).
Only `SES-PREVIEW-024` checks acceptance of the obsolete trial.

[M3, M5 and M6 checks](../../../PROGRESS/creator-workflows.md#point--tell) ·
[Open interaction choices](../../research/creator-workflows.md#point--tell)
