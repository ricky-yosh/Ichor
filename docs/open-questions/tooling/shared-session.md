# Which shared-session policies still need review?

[One backend and JSON-RPC control](../../decisions-made/engine-control.md)
are agreed. Try [two local writers](../../getting-started.md#work-with-separate-writers)
or inspect the [edit pilot](../../../verification/README.md#scope).
Review the [proposed session protocol](../../architecture/tooling/session-design.md)
at [P0.3](../../architecture/decision-queue.md). Use two CLI clients at M3
before repeating with the editor at M6.

- Read a light, change it from the other client, submit the stale edit,
  then lose an acknowledgement and reconnect. Start with the [client
  and recovery defaults](../../architecture/tooling/client-authority.md).
  Measure conflicts and retention before narrowing revision checks or
  extending the retry window.
- [Inspect and reverse an agent edit](../../architecture/tooling/session-design.md#concurrent-edits-undo-and-redo).
  Who can grant that authority, how long do inverses survive, and what
  happens when the author disconnects?
- Which live changes may become persistent project edits, with what
  explicit approval and provenance? Which named overrides belong only to
  [disposable Debug targets](../../architecture/tooling/agent-debug.md#disposable-test-setup)?

The [Point & Tell](../../decisions-made/point-and-tell.md) and
[playable preview](../../decisions-made/playable-previews.md) commitments
have a [proposed correction rule](../../architecture/tooling/point-and-tell.md#correction-across-clients).
Review delegation lifetime and who can accept another writer's proposal
against the [creator cases](../../../PROGRESS/creator-workflows.md).
Trial acceptance commits the reviewed proposal. Promotion of arbitrary
runtime state remains a separate question.

Review transport, schemas and Blood support separately. A [dense preview
experiment](../../research/engine-protocol/transforms/README.md) cannot
change the command or history contract.
