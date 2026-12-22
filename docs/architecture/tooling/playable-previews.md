# Playable previews before committing

[Approved capability](../../decisions-made/playable-previews.md) · Proposed design · Unverified

Try moving a crate out of a doorway. Walk through, take a pickup, save
and try again. The creator may keep the crate edit. The pickup, player
position, save and other consequences of play belong only to the trial.

## From a plan to play

The [plan](agent-authoring.md#plan-validate-and-commit) checks an edit
without running it. Start a separate, authorized trial through the normal
CLI or editor. Identify the base revision, content generation, build,
candidate digest and exact input references. Give any private products
and temporary identities their own scope. Apply the usual
[asset validation](../delivery/asset-workflow.md#added-end-to-end-assertions)
before use. Show which proposal is playing.

Drive an [isolated run](verification-design.md#run-model) with real game
systems. Replay matched inputs or take control. Route input, saves, events,
random streams and clocks to that run. Keep preview output local to the
requesting viewer or listener. Block or simulate external effects such as
network writes and achievements. Refuse play if isolation cannot be enforced.
Never publish trial changes as live state, project history or export inputs.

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

The [accepted-edit comparison](canvas-events.md#showing-an-accepted-edit)
follows a commit. A failed post-commit preview (`AG-JOB-002`) cannot undo
it. A [graphics preset](../presentation/presets/README.md) changes appearance.
None of these operations accepts a trial or adds a review gate to ordinary edits.

[M5 and M6 checks](../../../PROGRESS/creator-workflows.md#playable-previews) ·
[Open isolation choices](../../research/creator-workflows.md#playing-the-second-edit)
