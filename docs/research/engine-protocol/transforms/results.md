# Which layout helped?

[Decision](README.md) · [Workloads](method.md) · [Results CSV](proxy/results.csv) · [Frames](proxy/frames.csv) · [Paired comparisons](proxy/pairs.csv)

**Proxy only.** Across 30 randomized blocks, each format saw the same
630 sparse commands, 1,800 batches per burst type and 600 snapshots.
All four direct formats use the same columns. Mean bytes include all framed
traffic per update. Calls and kB are mean ordinary C++ allocations and
requested storage, rounded. Ready and pickup are pooled elapsed times
from scheduled release. Handoff is time spent taking views on nonempty
UI polls. The proxy excludes drawing.

| Entities × changed fields | Body | Bytes | Calls | kB | Ready p50/p95 ms | Pickup p95 ms | Handoff p95 µs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One edit | JSON | 1,141 | 945 | 48 | 0.49/3.50 | 16.62 | 2.47 |
| One edit | CBOR | 1,136 | 945 | 48 | 0.49/3.23 | 16.49 | 2.22 |
| One edit | Packed v1 | 1,153 | 945 | 48 | 0.49/3.07 | 17.03 | 2.14 |
| One edit | Typed CBOR | 1,154 | 945 | 48 | 0.52/3.04 | 16.51 | 2.07 |
| 4,096 × 1 | JSON | 77,341 | 316 | 462 | 1.28/2.15 | 17.05 | 2.23 |
| 4,096 × 1 | CBOR | 49,239 | 316 | 302 | 0.86/1.73 | 17.03 | 2.14 |
| 4,096 × 1 | Packed v1 | 74,107 | 316 | 311 | 0.61/1.29 | 16.50 | 2.16 |
| 4,096 × 1 | Typed CBOR | 74,116 | 316 | 311 | 0.61/1.24 | 16.50 | 2.17 |
| 16,384 × 7 | JSON | 1,941,280 | 316 | 7,560 | 12.81/20.31 | 30.95 | 1.47 |
| 16,384 × 7 | CBOR | 1,064,960 | 316 | 4,488 | 5.86/13.00 | 25.03 | 1.50 |
| 16,384 × 7 | Packed v1 | 1,081,726 | 316 | 4,341 | 2.16/4.69 | 18.19 | 1.54 |
| 16,384 × 7 | Typed CBOR | 1,081,741 | 316 | 4,341 | 2.17/4.75 | 18.70 | 1.48 |
| Full 8,192 | JSON | 734,082 | 930 | 4,614 | 7.54/16.16 | 27.11 | 2.31 |
| Full 8,192 | CBOR | 591,091 | 930 | 2,956 | 4.19/10.52 | 21.01 | 2.23 |
| Full 8,192 | Packed v1 | 738,408 | 930 | 2,996 | 1.93/8.13 | 19.26 | 2.12 |
| Full 8,192 | Typed CBOR | 738,419 | 930 | 2,996 | 1.90/6.62 | 19.25 | 2.15 |

## How did the earlier baseline fare?

Rerunning the [previous row shape](../method.md) in this harness held
the schedule, masks and field values constant. Moving to direct columns
also removed a general-purpose tree. The dense row readers accumulated
seconds of backlog during a one-second measured burst.

| Input | Named JSON mean bytes / ready p95 ms | Named CBOR mean bytes / ready p95 ms |
| --- | ---: | ---: |
| One edit | 1,167 / 2.86 | 1,158 / 3.20 |
| 4,096 × 1 | 208,534 / 13.84 | 154,895 / 14.37 |
| 16,384 × 7 | 2,892,582 / 3,644.43 | 1,742,246 / 3,314.39 |
| Full 8,192 | 1,408,934 / 86.88 | 991,657 / 82.77 |

## What changed the ranking?

- **Sparse.** Only the small display body varies. All commands, undo,
  redo and facts stay JSON. Every paired latency interval against JSON
  includes zero here.
- **One field.** Compact JSON already left 1,798/1,800 views ready
  within one 60 Hz interval. Ordinary CBOR used the fewest bytes.
- **Dense.** JSON missed that interval 185 times versus 11 with typed
  CBOR. The paired median p95 improvement was 77.6% (95% bootstrap
  interval 74.9–81.5%). Replacing typed CBOR with packed v1 gained
  1.3% (−12.0 to +5.4%). The custom format has no established edge.
- **Reconnect.** Ordinary CBOR sent the fewest bytes. Typed CBOR
  reduced pickup p95 by 7.85 ms versus JSON despite slightly larger
  messages. The snapshot includes many short zero and unit values.
  No recovery budget was approved.

## Could the UI still stall?

No measured nonempty handoff reached one frame. The longest took
1.14 ms. The census observed no ordinary C++ allocations during UI polls.
There were 188 deadline misses in 95,876 workload polls and 14 in 6,510
idle polls. Scheduling and the synthetic foreground work count too.
[42 boundary pickups](proxy/samples.md) fell outside their matching poll
windows but retain end-to-end timestamps. A separate injected 22 ms
delay registered as a 22.1 ms handoff.

The two byte-identical dense JSON runs had reply p95s of 0.80 and
12.31 ms. With only 120 replies per arm, the [5% control guard](../README.md#when-to-enable-a-binary-stream)
needs much stronger evidence. One frame is an illustrative reference
interval. Shipping budgets remain open.

[Next · Repeat on native targets](retest.md)
