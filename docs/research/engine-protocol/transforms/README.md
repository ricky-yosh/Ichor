# Transform traffic between processes

**Only dense live previews warrant a binary prototype.** Try
[RFC 8746 typed CBOR](layout.md) first. For 16,384 moving entities,
[ready p95](results.md) fell from 20.31 ms with compact JSON to 4.75 ms.
These are Linux proxy measurements. No Ichor stream has passed the
[production switch criteria](../README.md#when-to-enable-a-binary-stream).

Keep the [shared JSON-RPC interface](../../../decisions-made/engine-control.md).
The [session boundary](../../../architecture/tooling/session-design.md#control-and-preview-data) limits negotiation to the dense preview body.

| Traffic | Starting choice | When to reconsider |
| --- | --- | --- |
| Edit, undo, redo and history | Retained JSON-RPC facts. Keep the associated small view readable. | Never switch authoritative traffic or use a preview as a receipt. |
| A few changed fields on many entities | Batched JSON columns, one field mask per entity. | Narrow the fields or reduce preview rate first. Keep sparse updates readable. |
| Sustained dense motion | First candidate for a binary trial. Compare standard CBOR typed arrays with ordinary CBOR. | Require a real viewer to need this many exact values and a repeatable benefit after reducing scope and rate. |
| Reconnect | Resume retained history first. Stage any full replacement off the UI thread. | Use bounded JSON staging. Binary snapshots are comparison controls only. |

**Keep the custom layout experimental.** Typed CBOR and the private v1
layout carry the same four fixed-width columns. The custom header saves
1–15 bytes here. A separate wire format needs a repeatable advantage
over the best supported standard option.

[Results and limits](results.md) · [Production precedents](practice.md) ·
[Wire layouts and reliability](layout.md) · [Measurements](method.md) ·
[Reproduce](proxy/README.md) · [Blood retest](retest.md)

[Back to the control protocol comparison](../README.md)
