# One view, four column encodings

[Decision](README.md) · [Industry examples](practice.md) · [Trace](method.md)

**Trial profile only.** The [control contract](../../../decisions-made/engine-control.md)
stays on typed JSON-RPC. Mutations, errors, receipts, exact transaction
events and [audit lookup](../../../architecture/tooling/agent-discovery.md#committed-edit-lookup)
are independent of the display format. One undo or redo is one more
commit. A view can never acknowledge, retry or manufacture an edit.

## Identical payload meaning

Each update carries the same JSON metadata and one transform body.
The projection binds a target and incarnation, permissions, revision,
safe point, stream generation, sequence and base. Four columns carry
increasing entity slots, matching generations, masks and absolute scalar
values. Read values in row order, low mask bit first. Bits 0–9 mean
`x y z qx qy qz qw sx sy sz`. Require one value per set bit. A missing
bit keeps the known base. Deletion, clearing and redaction need explicit
operations. A full replacement has all ten bits set for every row.

| Body | Exact representation used here |
| --- | --- |
| JSON | Four arrays of numbers. Short round-tripping decimals. |
| CBOR | Same arrays with shortest-width unsigned integers and float32 only on exact round-trip, otherwise float64. |
| Packed v1 | Bytes `49 54 01 00` in hex, row and scalar counts as little-endian u32, then u32 slots, u32 generations, u16 masks and binary64 values, all little-endian with no padding. |
| Typed CBOR | Four definite byte strings in one array. [RFC 8746](https://www.rfc-editor.org/rfc/rfc8746.html#section-2) [tags 70, 70, 69, 86](https://www.iana.org/assignments/cbor-tags/cbor-tags.xhtml) carry those same little-endian columns. |

Typed arrays require a **separately negotiated** profile specifying
the tags and byte order. The ordinary
[tag-free profile](../protocol.md#one-typed-meaning) stays unchanged.
Both sides copy columns into owned storage. Pin coordinate space, units,
handedness, quaternion convention and parent binding in the projection
schema before interop.

## Failure boundaries

Negotiate once per authorized subscription or transfer. Limit counts,
bytes and in-flight storage before allocation. Check widths, exact
lengths, finite values, IDs, masks and base before publishing. Unknown
versions, invalid spans and stale generations stop the projection.
Resume from a known cursor or [recover with a snapshot](../delivery.md).
Offer JSON at a clean boundary. An authorized inspector may request the
effective layout, lag, counts and one bounded decoded sample. Keep usual
CLI output readable and [raw payloads out of production logs](../protocol.md#inspect-without-recording-the-payload).

Only transient preview observations may use a declared [summary](../delivery.md).
Never coalesce edits, undo, redo, audit history, snapshot chunks or
catch-up facts. The timed comparison requests exact delivery everywhere.
