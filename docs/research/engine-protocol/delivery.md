# What a slow viewer may skip

[Recommendation](README.md) · [Event envelope](../../architecture/tooling/canvas-events.md#event-envelope-and-domains) · [Recovery](../../architecture/tooling/canvas-events.md#reactive-projection-pipeline)

**Proposed delivery choices.** Make the work smaller before changing the
encoding. Request just the visible projection at a bounded rate. Stage,
validate and reduce away from widgets. Reserve capacity for control and
retained facts. Bound queue bytes and age per viewer. Test head-of-line
delay even when two logical lanes share one socket.

| Work | Safe reduction | Boundary to preserve |
| --- | --- | --- |
| Edit, undo and redo | Combine writes to the socket or repaint once after applying all events | Keep each accepted transaction, revision, inverse and history entry. Check retries and conflicts individually. |
| Inspect moving entities | Share one envelope for rows at the same safe point. Send absolute changed fields against a confirmed base | Same incarnation, field versions and projection. Preserve clears. A missing base needs exact catch-up or a fresh view. |
| Slow visual subscriber | Producer combines only superseded transient preview samples using a declared reducer | No merging across retained facts, errors, redactions, authorization changes, resets or terminal outcomes. |
| Reconnect | Resume above each retained cursor first. Transfer a snapshot only when needed | Never bridge a real gap with a fabricated visual summary. |

## A lost field is a real error

Start at observation 100. X changes at 101 and 103, Y at 102 and 104.
Sending only patch 104 loses X. If the producer authorized `latest` for
this projection, send one endpoint relative to **100**, with X from 103
and Y from 104, or send a full replacement. Carry the reducer, scoped
key, inclusive range 101–104, count 4, sequence 104 and final safe point.
This preserves the final view. A trace needing every sample must use
exact delivery. The transaction cursor advances only on its own facts.

Apply only when the covered range starts at the next expected sequence
and has one domain, stream generation, target, projection, authorization
epoch and key. Check the target revision dependency. Reject a malformed
range, overlapping replay or mismatched duplicate without advancing.
An identical duplicate is a no-op. Backpressure or explicit expiry and
recovery handle a full retained queue. Keep a blocked viewer from
stalling other clients or the simulation.

## Reconnect without losing a concurrent edit

Use the [snapshot barrier](../../architecture/tooling/canvas-events.md#reactive-projection-pipeline).
Stage one authorized view with transaction, observation and lifecycle
watermarks plus a resume token or retained window. Validate and swap
atomically. Ignore already-covered events per stream and catch up above
each mark, including arrivals during transfer. Stay stale until caught up.
Restart on expiry during handoff. Recheck permissions before display.

[Next · Measure the alternatives](method.md)
