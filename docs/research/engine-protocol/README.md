# Does Ichor need binary streams?

**Research, no Ichor timings.** The [control boundary](../../architecture/tooling/session-design.md#control-and-preview-data)
keeps typed JSON-RPC for commands. Start with JSON for all deliveries.
Only **dense live transform previews** warrant a typed CBOR trial.
The earlier broad inspector and snapshot hypotheses remain comparison
cases, outside the adoption shortlist.

The [transform follow-up](transforms/README.md) compares matched JSON,
CBOR, typed arrays and a versioned packed layout across two processes.
It keeps commands and retained events on the original control path.

| Local option | What changes | Verdict |
| --- | --- | --- |
| JSON-RPC 2.0 and JSON events | One readable path for discovery, edits, errors, retries and subscriptions | Default. Batch rows, patch known bases and [resume retained cursors](delivery.md) first. |
| CBOR everywhere | Re-encode identical keys and values, including commands. Requires a private RPC mapping and new decoders for every client | Defer. Small savings per command, no dependable latency win and poorer tool interoperability. |
| Split | Keep JSON control and recovery. Negotiate RFC 8746 typed arrays only for dense transient transform samples. | Unqualified. Test negotiation, compatibility and typed inspection before any choice. |

This covers local engine ↔ editor/CLI traffic. Leave engine hot loops,
multiplayer and stored assets outside the protocol.

## When to enable a binary stream

Proposed decision rule for a future [Blood trial](blood.md). Before testing,
pin a device, eligible preview stream, delivery policy and budgets. Consider adoption only if
**all** of these hold.

1. Tuned JSON repeatedly misses a specific budget. Tracing implicates
   wire volume or serialization after batching, change filtering,
   permitted summaries and off-thread recovery.
2. The split meets that budget. Require ≥20% fewer complete bytes for
   a byte bottleneck or ≥15% lower p95 source-to-usable latency for a
   latency bottleneck. For timing, require the lower bound of the paired
   95% interval on median improvement to clear 15%.
3. Keep control and frame p95 within 5% of tuned JSON and inside their
   budgets. Meet memory, queue, hitch and freshness limits. Pass all
   [correctness and compatibility cases](conformance.md) and keep a
   [readable fallback](protocol.md). Decide per negotiated profile,
   never by guessing from the next packet.

These thresholds were proposed after the proxy. No stream is qualified
here. Batching and patches were the more consistent wins in that trace.

[Original proxy results](results.md) · [Published evidence](evidence.md) ·
[Method and limits](method.md) · [Rerun the proxy](proxy/README.md)
