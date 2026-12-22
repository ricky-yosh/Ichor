# Which client can act or see a result?

**Proposed defaults · P0.3 · unverified.** Exercise the [session
contract](session-design.md#mutations-and-retries) with two CLI clients
at M3. Repeat the visible cases with the editor at M6.

## Writers and retries

- Give each writer an authenticated logical client identity. A new CLI
  process may explicitly resume that context within its lifetime. A shared
  login or display name alone cannot claim another agent's Undo chain.
  Record who proposed, authorized and committed a delegated edit. Show
  only permitted attribution in [history](agent-discovery.md#committed-edit-lookup).
- The operation ID names the method. One scoped retry key identifies one
  intended call. A new exchange can use another JSON-RPC ID. A receipt
  identifies the resulting transaction or job. A travel sequence orders
  competing destinations. Never substitute one for another.
- Authenticate and check current access first. For an identical retry,
  recover a retained result before checking an expired plan or superseded
  [task](point-and-tell.md#correction-across-clients). After restart only
  durable project outcomes survive. An old volatile request returns
  `session.restarted`. Resuming a writer cannot renew an expired key.
- For new work pin the operation and field semantics inspected by the
  caller. Start with a session catalog and restart for incompatible changes.
  In the [extension case](../decision-queue.md#end-to-end-acceptance-fixtures)
  change seconds to beats with the same numeric shape. Refuse an old
  direct call and a resubmitted list. Recover a committed project result
  without invoking the replacement. A help-text edit alone is compatible.

**History check.** A and B share an account. Lose A's edit reply. Resume
A from a second process and retry with the original key and payload.
Require the same receipt and one effect. Undo as A. B cannot Redo it.
Repeat with an authorized human [reversal](session-design.md#reversing-an-agent-edit)
and a racing dependency change. Only the writer of a successful reversal
can Redo it.
Test expired history separately from durable receipt recovery.

## When the occurrence itself is private

Distinguish permission to observe a transaction from permission to read
its values. A redacted notification still reveals that something happened.
Use the normal revisioned stream only for callers permitted to know this.
For stricter scopes start with filtered reads and scoped history cursors.
Withhold global revisions, subscriptions and writes that would disclose
hidden activity through counts, gaps or conflicts. Deny an unsupported
scope consistently before looking up the hidden change.

Extend the [paired history case](agent-discovery.md#scoped-history-fixture)
to snapshots, subscribe/resume, attempted writes, receipt lookup after
reply loss and artifact retrieval. With the same restricted rights require
indistinguishable visible results with and without the hidden write.
Revoke access to the result between commit and retry. Require denial
without receipt metadata or a second effect. Check [queued deliveries](canvas-events.md#redaction-and-unauthorized-changes)
and invalidate cached views too. Separately exercise a reader entitled to a redacted
update and a fully authorized writer receiving a real conflict.

[Session checks](session-design.md#testable-contract-ids) ·
[Open retention decisions](../../open-questions/tooling/shared-session.md)
