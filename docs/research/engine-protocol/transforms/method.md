# Measuring time to a usable view

[Results](results.md) · [Layout](layout.md) · [Reproduce](proxy/README.md)

**Linux proxy only.** This study used a [C++ proxy](proxy/README.md).
The [Blood retest](retest.md) would exercise the actual backend and editor.
The [first test](../method.md) used two threads,
prepared messages and a synchronous drain. This one forks a service and
an editor, uses a Unix stream socket and includes change extraction.
Do not subtract timings across the two studies.

## Fixed input for every comparison

| Fixture | Measured per process pair | What must survive |
| --- | --- | --- |
| Sparse | Seven apply → undo → redo triples at 10 commands/s. Change X on one of 4,096 entities and send one display delta per command. | JSON request, receipt and retained fact per edit. Check prior and resulting values, operation, transaction and revision. |
| Burst | 60 batches at 60 Hz. Update 4,096 entities per batch. Alternate X and Y. | Keep every observation and four interleaved marker edits. |
| Reconnect | 20 known-expired observation cursors at 8 requests/s. Replace the entire transform projection, all ten fields of 8,192 entities. | Include snapshot request, receipt with three watermarks, transfer and one newer retained edit. Publish after catch-up. |
| Dense burst | 60 batches at 60 Hz. All 16,384 entities change XYZ and four quaternion components. Scales stay fixed. | Same ordering and marker edits as the first burst. Stress case, no claim that an inspector typically requests this volume. |

Each fixture starts with independent scripted state. Both ends run the
same schedule across formats. No compression or skipped observations.
The previous JSON and CBOR row bodies go through the general-purpose
JSON tree from the [first study](../proxy/README.md). All four column
formats use direct writers and readers for the same typed arrays.
Moving from rows to columns changes both representation and reader.
Compare the direct readers to isolate encoding effects in this proxy.

The worker checks headers, sizes, masks, identity, revisions, audit entries,
cursor continuity and resulting poses before publication. An unexpected
trace aborts the run. This is an in-memory oracle, with no durable journal,
general parser, authorization service or racing writer.

## Which clock answers which question?

- **Ready** runs from scheduled release through any backlog, RPC where
  applicable, extraction, serialization, IPC, decode, validation, application
  and copy into an immutable view. A late producer cannot reset the clock.
- **Picked up** ends when the 60 Hz mock UI reads that view. It polls up to
  eight queued slots, checks metadata and a sentinel pose, releases them
  and burns 3 ms of thread CPU. A poll may consume several views. This
  measures availability to the UI. Drawing, input and GPU work remain open.
- **UI stall** checks the time spent taking views, total active time and
  whether wake-up delay plus work crosses the next frame boundary. A late
  update can leave a smooth UI showing old data. An empty poll never waits
  for the socket. A full ring backpressures the worker.
- **Bytes** count both directions, five framing bytes per message, JSON
  commands, replies, exact events and metadata plus the selected body.
  Both ends cross-check totals. Setup and post-run telemetry are excluded.

[Next · Recheck on Blood](retest.md)
