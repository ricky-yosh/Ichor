# Playable previews before committing

[Approved capability](../../decisions-made/playable-previews.md) · Proposed design · Unverified

Try moving a crate out of a doorway. Walk through, take a pickup, save
and try again. The creator may keep the crate edit. The pickup, player
position, save and other consequences of play belong only to the trial.

## From a plan to play

The [plan](agent-authoring.md#plan-validate-and-commit) checks an edit
without running it. Start a separate, authorized trial through the normal
CLI or editor. Assign a private trial ID, even for two identical proposals.
Pin the project, base revision, content generation, build, candidate
digest and exact input references. Scope private products and temporary
identities to the trial. Apply the usual
[asset validation](../delivery/asset-workflow.md#added-end-to-end-assertions)
before use. Show which proposal is playing.

Drive an [isolated run](verification-design.md#run-model) with real game
systems. Replay matched inputs or take control. Route input, saves, events,
random streams and clocks to that run. Keep preview output local to the
requesting viewer or listener. Block or simulate external effects such as
network writes and achievements. Refuse play if isolation cannot be enforced.
Never publish trial changes as live state, project history or export inputs.

## Admission and isolation

**First comparison.** Start a separate world with its own service context.
Share only authorized immutable inputs under leases. Check isolation before
loading code or invoking extension hooks. A second world in one process
cannot contain arbitrary native file or network access. Require enforceable
isolation or refuse that configuration before any side effect.

Count private working sets, staging and retiring work across [all
views](../presentation/presets/resolution.md#when-two-views-disagree) and
worlds. Preserve active play's reserved needs. Defer or refuse a trial
that cannot fit. Explain the limiting resource. Never silently pause live
play or reduce required quality. Where streaming applies, test [competing reservations](../../research/streaming/pressure.md#competing-trial).

**Doorway check.** Attempt a write from initialization, during play and
from a callback held past discard. Observe the actual sinks and a second
client, including trial lookup by guessed ID. Check an unauthorized
request, a supported isolated run and an unsafe configuration refused
before initialization. Keep private activity out of shared history and
counts. Apply the [recording policy](copy-diagnostics.md#recording-policy)
to operational failures. Retain authorized test evidence separately.

## Finish the trial

- **Discard** closes the candidate. Cancel outstanding work, retire private
  resources safely and ignore late results. Failure, disconnect or restart
  cannot imply acceptance. No compensating Undo should be needed.
- **Accept** rechecks authority, any [delegated binding](point-and-tell.md#correction-across-clients),
  candidate identity, base revision, content
  and other pinned inputs at the [transaction boundary](session-design.md).
  Reject a changed proposal or stale base and require a fresh review.
  Commit only the reviewed authoring diff once. A private product cannot
  substitute for a published asset reference. Recover a lost reply by
  the same retry key. Resolve races with discard to one terminal outcome.
  [Publication](../delivery/content-design.md) and live adoption remain separate.

**Proposed recovery.** Bind the accept receipt and closure of that trial
to the same durable project commit. Serialize accept, discard, revocation
and expiry. Start by expiring unaccepted trials on owner disconnect or
restart. Drain callbacks and leases even after the trial closes. Scope
each completion to its original trial and check it before use.

Race two accept keys, then race accept against discard, revocation and
disconnect expiry separately. Crash either side of commit and reconnect.
If closure or a crash wins before commit, require no edit. Try a delayed
completion after restart. If commit wins, an authorized caller recovers
the [original receipt](session-design.md#mutations-and-retries) even after
trial cleanup. A second key cannot accept it again.
Check the [temporary ID mapping](agent-authoring.md#plan-validate-and-commit)
on a new crate. Its references and placement must match the reviewed diff.

The [accepted-edit comparison](canvas-events.md#showing-an-accepted-edit)
follows a commit. A failed post-commit preview (`AG-JOB-002`) cannot undo
it. A [graphics preset](../presentation/presets/README.md) changes appearance.
None of these operations accepts a trial or adds a review gate to ordinary edits.

[M5 and M6 checks](../../../PROGRESS/creator-workflows.md#playable-previews) ·
[Open isolation choices](../../research/creator-workflows.md#playing-the-second-edit)
