# Repeat on Ichor before selecting a stream

[Recommendation and switch criteria](README.md) · [Proxy controls](method.md) · [Evidence rules](../../../PROGRESS/evidence.md)

**Proposed, unregistered.** The [original proxy](method.md) ran outside
Blood and Ichor. The [local development probes](../../../PROGRESS/blood-runs.md)
do not qualify a codec. Follow the [probe plan](../blood-experiment-plan.md)
for B-01 build, B-02 ownership, B-04 scheduling, B-05 schemas, B-07 local
IPC and surfaces, B-08 profiling and numeric fidelity. Add B-03 for a
native adapter and B-06 for reloadable code. Verify the actual transport
and libraries on each target.

For the separate transform-body experiment, use the [matched process
fixtures and qualification steps](transforms/retest.md). Keep JSON-RPC
fixed there. The three arms below belong to the original codec study.
Binary command, sparse and reconnect arms are lab controls only. Qualify
only the dense live preview body against [tuned JSON](transforms/retest.md).

## Freeze one experiment per profile

Use the [performance rules](../../architecture/performance-design.md).
Pin build and library hashes, catalog, trace, projection permissions, seed
71173, content generation, device, target frame rate, memory limits and
a primary endpoint before testing. Start with a native 8 GB M1 Air and
a second supported desktop. Compare within devices. Use one local
transport, same queues, validation, ordering and delivery under all
[three arms](README.md). Include encoding-independent typed direct calls
as a separate cost floor where supported. No compression in the first run.

| Real fixture | Vary separately | Required evidence |
| --- | --- | --- |
| M3 [one-root edit](../../architecture/tooling/scene-edit-verification.md) and M6 open editor | 10 commands/s, then one cold CLI call. Apply, undo, redo. Interleave another writer, stale write, lost reply and retry. | Same typed reply/error, ordered transaction IDs, once-only effects and history. Distinguish launch, acknowledgement and first visible frame. |
| M5 recorded motion and M6 open inspector | 128 then 1,024 visible entities, ten fields, 60 observations/s for 60 s. Alternate X and Y as in the proxy. Repeat with dense motion. Deliver one edit each second and one terminal outcome every 12 s. Compare whole rows, batches, patches, full and folded summaries. Run normal 60 Hz and stalled 15 Hz consumers alongside a fast peer. | Keep all 60 exact edits and five terminal outcomes. Replay [GUI-EVENT-010](../../architecture/tooling/canvas-events.md#contract-checks) separately. Check final values, per-stream ranges, warning history, input latency and unaffected peer. |
| M3 reconnect and M6 live catch-up | Resume retained cursors, then expire one. Repeat 4,096 and 65,536 rows full and chunked. Deliver a new edit during transfer, expire retention again and interrupt a chunk. | Pin all three watermarks. Compare against a fresh authorized view. Time to first usable view and to caught-up separately. No partial publish, stale edit or duplicate. |

## Measure the user-visible cost

At M7 randomize codec order inside 30 paired fresh-process blocks. Separate
cold sessions and warm runs after a 5 s warm-up. Replay at fixed arrival
times even under load. Count late, dropped and queued work. Include
discovery, acknowledgements, all frame headers and retransmitted bytes
over the same interval. Record CPU by stage and thread, allocation calls,
allocated and peak live bytes, copies and queue high-water marks.

Trace source → encode → send → receive → decode → validate → reduce →
present using a calibrated monotonic clock. Report p50/p95 latency and
age, input delay, p95/p99 CPU and GPU frame times, worst hitch, missed
presents and peak memory versus matched idle and tuned JSON. Include
patch construction and catch-up. Retain private numeric samples. For the
timing gate, compute 100 × (1 − split p95 / tuned JSON p95) per block.
Resample whole paired blocks 20,000 times with seed 71173. Use the
2.5th and 97.5th percentiles of the median improvement. Run a duplicate
JSON control. If it also clears the gate, reject the measurement setup.

[Next · Reject incompatible or unsafe paths](conformance.md)
