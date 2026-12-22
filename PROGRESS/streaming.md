# World streaming evidence sequence

[Shipping target](../docs/architecture/runtime/streaming/README.md) · [Comparisons](../docs/research/streaming/README.md) · [Scope review](scope-review.md) · [Matrix](matrix.md)

**Proposed and unverified.** Keep `GAP-STREAM` as the M8 lifecycle
question. The existing checks below establish parts of the boundary.
No service contract, profile, backend or runtime result has been added.

## Milestones

| Stage | First evidence to seek | Existing matrix connections |
| --- | --- | --- |
| M0–M2 | Freeze [oracle and routes](../docs/research/streaming/fixtures.md). After boot, exercise signed keys, ownership, late results and atomic barriers in a serial world. | `CAP-ECS-WORLD-001`, `CAP-ECS-ID-002`, `CAP-ECS-ID-003`, `CAP-EXE-BARRIER-001` |
| M3 | [Inspect](../docs/architecture/runtime/streaming/inspection.md) a stalled request through CLI/RPC. Check watermark, stale observation and retry. | `CAP-AG-READ-001`, `CAP-SES-READ-003`, `CAP-SES-OBS-017`, `CAP-SES-RETRY-006` |
| M4 | Cold-load paired chunks, shared borders and proxies. Fail a generation swap without losing the old product. | `CAP-CONTENT-007`, `CAP-CONTENT-009`, `CAP-CONTENT-012`, `CAP-CONTENT-018`, `GAP-ASSET-VARIANTS` |
| M5 | Run all three gameplay cases headlessly. Check admission, live handles, first-step contacts, save changes and replay. | `CAP-PHYS-HANDLE-001`, `CAP-PHYS-TRANSFORM-001`, `CAP-VER-REPLAY-001`, `CAP-E2E-RUN-005` |
| M6 | Add conventional [geometry](geometry.md), visual cuts, fences and editor parity. | `GAP-RENDER-LOD`, `GAP-RENDER-STREAM`, `CAP-RENDER-SNAP-002`, `CAP-RENDER-GRAPH-002`, `CAP-VER-VIS-002`, `CAP-E2E-RUN-006` |
| M7 | Run [native comparisons](../docs/research/streaming/costs.md) on the selected hardware. Apple Silicon is a proposed trial. | `GAP-PERF-WORKLOAD`, `GAP-PERF-BUDGET`, `CAP-PERF-03`, `CAP-PERF-04` |
| M8 | Repeat in packaged worlds through restart, migration and recovery. Qualify required navigation and generation separately. | `GAP-STREAM`, `GAP-NAV`, `GAP-WORLD`, `CAP-E2E-PROD-001` |

## Lifecycle checklist

- [ ] [A · Cross boundaries](../docs/research/streaming/crossing.md) in 2D and
  3D. Check precise edges, routes, movement and worst stalls.
- [ ] [B · Redirect travel](../docs/research/streaming/teleport.md) under
  pressure. Check the first playable tick and both visual endpoints.
- [ ] [C · Evict and restore](../docs/research/streaming/return.md) with
  pending edits, a failed save, unloaded references and no duplicate actors.
  Reuse `GAP-SAVE-SCHEMA` for compatibility policy.

Review sources and arithmetic now. [Blood probes](../docs/research/blood-experiment-plan.md)
must establish build and ownership (B-01/02), applicable adapter ABI
and scheduling (B-03/04), schemas and module lifetime (B-05/06),
platform I/O and capture support (B-07) and numeric and clock behavior
(B-08). Qualify actual save durability, drivers and device limits per
[profile](evidence.md).
