# When a faster run fails

[Wire profile](protocol.md) · [Delivery rules](delivery.md) · [Blood trials](blood.md)

**Proposed negative controls.** Cross old and new clients and services,
including JSON-only peers and both directions of a stream change.
Compare typed outcomes with the same logical trace. No runtime results
or new contract owners are registered here.

| Challenge | Reject the candidate if… | Related checks to extend |
| --- | --- | --- |
| Catalog drift, unknown required variant, optional extension, unsupported version, no common mode | A client guesses, invokes a hidden operation, silently changes semantics or cannot explain the negotiated profile. | [SES-CATALOG-013 and SES-DISC-001](../../architecture/tooling/session-design.md#testable-contract-ids) |
| Split headers, short reads, invalid UTF-8, duplicate keys, unbounded nesting, oversized length or missing chunk | Any partial change escapes staging, limits are exceeded or an invalid cursor advances. Treat valid fragmentation as normal. | [GUI-EVENT-001–004](../../architecture/tooling/canvas-events.md#contract-checks) |
| Exact integer limits, signed zero, nonfinite data, absent versus null, changed key order and replay across encodings | An accepted value changes meaning, an invalid value commits, or a duplicate changes state twice. Same key with changed payload must conflict. | [SES-TYPE-002, SES-RETRY-006, SES-ATOMIC-019](../../architecture/tooling/session-design.md#testable-contract-ids) |
| Competing edits, live edit on a stale safe point, undo after an intervening change and redo invalidated by a new edit | Wrong revision, history, error, pending intent or accepted-event sequence. Compare stored replay facts, never packet bytes. | [SES-CONFLICT-005, SES-OBS-017, SES-UNDO-009, SES-REDO-010](../../architecture/tooling/session-design.md#testable-contract-ids) |
| Stall one viewer, drop an ineligible transaction, overlap a summary, duplicate a cursor with different values or resume across a reset | A bad span is accepted, a required terminal outcome disappears, the fast peer blocks or a projection claims live before catch-up. | [SES-RESUME-007, SES-CURSOR-021](../../architecture/tooling/session-design.md#testable-contract-ids), [GUI-EVENT-005/007/014](../../architecture/tooling/canvas-events.md#contract-checks) |
| Revoke access during transfer, inspect as a second principal, provoke a decode error with a canary secret | Stale data appears in a view, cache, bounded logs or a support report. Compare ordinary CLI output and GUI projection at one watermark. | [SES-REDACT-022, SES-CONVERGE-012](../../architecture/tooling/session-design.md#testable-contract-ids), [SUPPORT-001/002](../../architecture/tooling/copy-diagnostics.md#acceptance) |

Keep the [scene-edit pilot](../../architecture/tooling/scene-edit-verification.md)
on the real CLI and service in development and [full CI](../../../tools/ci/README.md#when-checks-run). Use
[Blood properties and differential checks](../blood-verification.md)
for parser limits and equivalent encodings. Send the same cases over
the actual transport for fragmentation, restart and authorization checks.
Use engine evidence for replay. The proxy supplies no credit for these checks.

[Return to the decision](README.md)
