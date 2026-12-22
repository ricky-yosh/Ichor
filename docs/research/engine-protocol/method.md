# How to repeat the proxy

[Results](results.md) · [C++ trace](proxy/replay.cpp) · [Driver](proxy/run.py) · [Blood comparison](blood.md)

**Synthetic local IPC.** One Linux process, two threads on distinct
virtual CPUs and one persistent Unix stream socket pair. A mock editor
drains a scripted exchange synchronously before 3 ms of foreground
thread CPU work. A no-traffic arm measures that floor. No engine, widget
tree, GUI renderer, disk, network service or Blood runtime is in this test.

## What stays fixed

Each trial starts from the same prepared tree. Use compact UTF-8 JSON,
CBOR with the same text keys, or a split that encodes only entire
observation and snapshot-data messages as CBOR. Control, receipts and
exact edits stay JSON in the split. No compression, field renumbering
or rounding. Count both directions, a lane byte and four length bytes
per message. One-time discovery and socket setup are outside the window.

- **Sparse.** At 10 commands/s edit a root angle, undo, redo. Per command
  count request, reply and exact event. Check 90°, 0°, 90° and revisions
  41–43. Each fresh triple starts at 40.
- **Burst.** One retained edit precedes four prequeued observations of
  128 entities, each with ten transform numbers. Compare 128 fragments
  per observation with one row array, then changed fields alone. Both
  cover all four observations. Compare full and folded endpoints for a
  subscriber already four samples behind. Check the edit, cursor 104 and
  every final field against the [source pose at sample four](delivery.md#a-lost-field-is-a-real-error).
  A separate untimed check folds the actual patches while the viewer is
  stalled. Place a second edit at each boundary from before the first
  patch to after the fourth. Check both edit positions, every applied
  pose and all revision advances with and without folding. As a negative
  control, removing the carry-forward of absent fields in `check_backlog`
  made the pose check fail when the newest patch omitted X.
- **Reconnect.** At revision 40 resume two retained edits, or process
  expiry, a snapshot request and receipt, a 4,096-entity body at 41
  and catch-up through 42. Require identical markers and poses.
  The retained path has the same poses cached. Cache and delivery differ
  between these paths. Compare encodings **within** each path. This scripts
  the handoff without racing live writers.

## Clocks and limits

Validate each decoded tree against its fixture before reduction. This
prices a positive-path equality check and small reducer. It omits real
authorization, journal commits, object extraction and delta construction.
Replies are scripted. The fixture uses illustrative IDs and envelopes,
omitting such fields as pinned content and world clock in a snapshot.
It exercises codec fidelity and ordering on this trace. It cannot prove
catalog compliance, general retry safety or malicious-input rejection.
Codec CPU covers serialization or parsing and destruction in separate
loops using the thread CPU clock. Count ordinary C++ `new` calls and
requested bytes in a separate pass. These exclude socket buffers, direct
C allocations, aligned allocations and resident memory.

Latency runs from dispatch or burst release to final reduction, including
blocking, framing, codec work and validation. Sparse acknowledgement
stops earlier at the checked reply. Active frame time adds foreground work,
excluding pacing sleep. Aim for one service slot every 16.67 ms outside
sparse edits. Overruns delay the next start. The slow-viewer case measures
drain cost, excluding time spent accumulating four samples. This closed
loop cannot predict arrival backlog, presentation time or real frame loss.

[Next · Build and rerun](proxy/README.md)
