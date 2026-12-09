# What Blood must prove before a backend can ship

**Recommendation.** Define operations in terms of physics worlds, bodies, queries, ticks, and result availability. A standalone benchmark can exercise these operations in a candidate's native language today. That measures backend feasibility. Blood integration needs a second measurement.

| Boundary | Evidence to collect with a Blood toolchain |
| --- | --- |
| Calls and data | Build and link one supported binding. Confirm numeric widths, alignment, calling convention, error handling, and who allocates and frees each buffer. Exercise world creation, a batch of commands, a query, and teardown. |
| Jobs and callbacks | Identify which thread owns a world, whether worker callbacks may enter Blood, and when queued mutations take effect. Compare an event buffer drained after a tick with a callback for each contact. |
| CPU and GPU memory | Measure host submission, copies, synchronization, and time until query results are readable. On Apple Silicon, shared memory still needs an agreed ownership and synchronization protocol. Record the actual backend and device. |
| Platform and distribution | Link, launch, and package the pinned build on each proposed target. Record CPU/GPU requirements, SIMD and precision settings, licenses for shipped binaries and weights, and availability of symbols and profiling. |
| Network and replay | Pin backend version, assets, settings, and any model weights. Restore a checkpoint, replay the same inputs, and locate the first divergent tick. Repeat on an explicitly named second target before promising cross-platform replay. |

**Agent acceptance scenario.** In a headless session, discover a world's capabilities, create a fixture, advance to a tick, and query a body using a stable tool handle. Return the actual tick, pose, contact partners, and solver diagnostics. The regular CLI and GUI read the same revision. In a development session the debug CLI can capture a failing checkpoint and request a single-step rerun. Verify that stale handles fail and that a release build rejects a raw request for a development-only override.

**Cost to attribute.** Compare native-only stepping, a batched Blood adapter, and a session with diagnostics enabled. Keep solver work, adapter overhead, capture, and JSON encoding as separate timings. This reveals whether gameplay, integration, or observation consumes the frame budget. [Benchmark protocol](benchmark.md) · [Shared engine control](../../../decisions-made/engine-control.md)
