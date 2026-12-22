# Proxy results for one local session

[Recommendation](README.md) · [Trace and limits](method.md) · [All metrics](proxy/summary.csv) · [Paired runs](proxy/pairs.csv)

**Synthetic Linux IPC, no Ichor or Blood.** Bytes cover all application
frames in both directions per unit. ↑/↓ mean encode/decode median CPU
and allocation calls. “To view” ends at model reduction. The synchronous
mock frame adds 3 ms of foreground CPU. Idle frame p95 was 3.59 ms.
See the CSV for requested allocation bytes, reply latency and worst frames.

## Sparse edits

| Unit | Wire | Bytes | CPU µs ↑/↓ | Calls ↑/↓ | To view p50/p95 ms | Frame p95 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| apply | json | 1,041 | 4.2/13.1 | 21/160 | 0.20/0.43 | 3.67 |
| apply | cbor | 820 | 3.2/14.2 | 94/267 | 0.21/0.61 | 3.87 |
| apply | split | 1,041 | 4.2/13.1 | 21/160 | 0.20/0.88 | 4.88 |
| undo | json | 956 | 3.8/12.0 | 20/149 | 0.20/0.36 | 3.40 |
| undo | cbor | 754 | 2.9/12.8 | 88/245 | 0.20/0.52 | 3.86 |
| undo | split | 956 | 3.8/12.0 | 20/149 | 0.20/0.64 | 3.83 |
| redo | json | 957 | 3.8/12.0 | 20/149 | 0.20/0.44 | 3.49 |
| redo | cbor | 755 | 2.9/12.6 | 88/245 | 0.21/0.64 | 4.02 |
| redo | split | 957 | 3.8/12.0 | 20/149 | 0.20/0.58 | 3.70 |

CBOR saved 625 bytes over the three operations combined. JSON and split
sent identical messages. Even those two apply p95s differed by 0.45 ms
and their [paired interval](proxy/README.md#audit-the-recorded-run-offline)
excluded zero. Seven noisy blocks can give misleading precision.

## Busy inspector

| Unit | Wire | Bytes | CPU µs ↑/↓ | Calls ↑/↓ | To view p50/p95 ms | Frame p95 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| parts | json | 400,707 | 2308.3/5503.4 | 4,104/51,798 | 8.14/12.25 | 15.32 |
| parts | cbor | 321,031 | 1498.1/5449.5 | 31,280/95,388 | 7.74/10.42 | 13.54 |
| parts | split | 321,160 | 1499.7/5480.6 | 31,240/95,318 | 7.97/11.86 | 14.92 |
| batch | json | 72,963 | 399.2/1405.9 | 60/8,150 | 2.10/3.93 | 7.06 |
| batch | cbor | 59,503 | 286.3/1329.6 | 6,408/16,192 | 2.02/3.12 | 6.20 |
| batch | split | 59,632 | 294.4/1303.8 | 6,368/16,122 | 2.00/3.19 | 6.69 |
| delta | json | 27,736 | 117.2/410.1 | 52/3,542 | 0.78/1.23 | 4.34 |
| delta | cbor | 21,071 | 78.2/452.9 | 1,794/6,976 | 0.81/1.23 | 4.30 |
| delta | split | 21,200 | 79.7/464.5 | 1,754/6,906 | 0.83/1.52 | 4.77 |
| latest | json | 18,804 | 105.0/320.7 | 21/2,107 | 0.71/1.15 | 4.39 |
| latest | cbor | 15,316 | 90.2/332.5 | 1,642/4,175 | 0.68/1.07 | 4.50 |
| latest | split | 15,445 | 92.2/339.5 | 1,602/4,105 | 0.69/1.10 | 4.35 |
| folded | json | 9,131 | 38.8/144.0 | 20/1,083 | 0.39/0.74 | 4.25 |
| folded | cbor | 6,860 | 33.3/139.5 | 617/2,127 | 0.35/0.65 | 4.13 |
| folded | split | 6,989 | 34.3/134.1 | 577/2,057 | 0.35/0.64 | 3.81 |

Batching 128 rows per observation cut JSON bytes by 81.8%. Patching
one changed field per row saved another 62.0%. Both delivery changes
lowered p95 in 7/7 blocks. Switching just the patch stream to CBOR saved
23.6% but lowered p95 in 4/7 blocks. The paired interval for the change
ran from 21.5% faster to 53.0% slower. Encoding got cheaper, but decoding
took more CPU and nearly twice as many allocation calls. Before patching,
the split batch lowered p95 in 6/7 blocks.

For a viewer four samples behind, `latest` sends one full endpoint and
`folded` sends both accumulated changes. Folding cut JSON patch traffic
by 67.1% and improved p95 in 7/7 blocks. The split folded form beat JSON
folded p95 in 6/7. Both summaries [give up intermediate views](delivery.md),
preserving the exact edit in each burst. This measures queued drain work.
An [untimed check](method.md#what-stays-fixed) also preserved a second
edit in all 30 cases across five positions, two policies and three codecs.

## Reconnect

| Unit | Wire | Bytes | CPU µs ↑/↓ | Calls ↑/↓ | To view p50/p95 ms | Frame p95 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| resume | json | 1,748 | 6.7/20.7 | 27/250 | 0.18/0.39 | 3.59 |
| resume | cbor | 1,391 | 4.8/22.2 | 146/437 | 0.19/0.38 | 3.42 |
| resume | split | 1,748 | 6.7/20.8 | 27/250 | 0.19/0.47 | 3.85 |
| snapshot | json | 578,123 | 3071.6/11488.8 | 53/64,928 | 17.80/27.42 | 31.50 |
| snapshot | cbor | 464,018 | 2440.1/11990.7 | 49,384/132,839 | 17.81/27.36 | 31.85 |
| snapshot | split | 464,441 | 2416.0/11540.1 | 49,239/132,622 | 18.95/26.03 | 29.03 |

Resume needs an intact authorized base and retained history. With an
expired cursor, split saved 19.7% **versus the same JSON snapshot**.
Decode allocations rose from 4.86 to 9.73 MB requested, and split p95
improved in just 4/7 blocks. All 210 snapshot
frames per arm exceeded 16.67 ms. Stage recovery off the frame path and
measure peak live memory before paying for another encoding.

[Next · Repeat on the actual engine and editor](blood.md)
