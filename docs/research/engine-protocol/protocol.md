# Preserve one session across encodings

[Recommendation](README.md) · [Session rules](../../architecture/tooling/session-design.md) · [Proof required](blood.md)

**Experimental profiles.** The original tag-free comparison and snapshot
arms below are controls. Only the [separately negotiated typed-array profile](transforms/layout.md#identical-payload-meaning)
for dense live previews is a current candidate. Keep control, errors, capability
discovery and retained facts on JSON-RPC. Request IDs, target revisions,
stream cursors and observation epochs have different jobs. A binary
delivery never acknowledges a write.

## Select and bound the stream

1. In authenticated [session open](../../architecture/tooling/session-design.md#session-lifecycle-and-state-reads)
   advertise optional codecs per projection, protocol major/minor, schema
   and catalog revisions, limits and summaries supported. The service
   selects a common tuple and reports the effective choice. No offer means
   JSON. Bind each stream or transfer to the connection, target and
   incarnations, principal, projection, authorization epoch and generation.
2. Keep the existing byte transport fixed for a comparison. One candidate
   frame has a lane byte and a big-endian 32-bit body length. The lane
   inherits its negotiated codec. Bound bytes, nesting, items, decoded
   storage and in-flight transfers before use. Reject truncation, excess,
   trailing data and invalid types before publication. Never guess the
   codec from the bytes. A large snapshot may need bounded chunks with
   transfer ID, order, total and integrity checks before an atomic swap.
3. A minor version can add explicitly ignorable fields only. Unknown
   required fields, incompatible majors and unknown state-changing kinds
   stop the affected projection with a structured reason. Negotiate JSON
   explicitly if permitted, else refuse. On a change of codec drain at
   a known cursor or reopen from a barrier. No blind write retries.

## One typed meaning

Generate readers and inspection from the [shared catalog](../../architecture/tooling/session-design.md#typed-discoverable-contract).
The original CBOR control uses text keys, definite containers, strict UTF-8, unique
keys checked before map construction and no tags. Follow [I-JSON, section 2](https://www.rfc-editor.org/rfc/rfc7493.html#section-2)
for the common subset. Keep wider exact integers and opaque IDs as
schema-defined strings on both paths. Require finite, range-checked
numbers, identical precision and an explicit signed-zero rule per field.
Keep absent, null, inaccessible and default distinct. No lossy narrowing.

Compute retry and duplicate digests from one validated canonical typed
value under the same schema, including presence and [original key
bindings](../../architecture/tooling/session-design.md#mutations-and-retries).
Exclude the RPC correlation ID. Authorized events include their
identity, watermark and any summary range. Raw wire bytes vary with
encoding and map order. [Deterministic CBOR](https://www.rfc-editor.org/rfc/rfc8949.html#section-4.2)
alone does not define cross-codec equality. Replay keeps ordered accepted
commands, inverse data, versions and outcomes independent of viewer rate.

## Inspect without recording the payload

Preserve human output and [CLI JSON](../../architecture/tooling/agent-interface.md#contract-conventions).
Keep machine stdout to the requested document or stream. Route progress
separately. Never write binary frames to an ordinary terminal.
An explicit authorized inspect can show requested/effective format, schema,
queue age, bytes, drops by reason, ranges and lag, then decode a selected
sample as bounded typed JSON. Recheck permission at read time. Revoke
queued and cached views on epoch change. Keep this out of [local reports](../../architecture/tooling/copy-diagnostics.md#what-survives-restart).
Use only their fixed fields and stable error categories before buffering.
No raw frames, arguments, values, paths, tokens, client IDs or CLI output.

[Next · Keep the right events](delivery.md)
