# Why is this cell waiting?

[Target](README.md) · [Shared reads](../../tooling/agent-discovery.md) · [Session rules](../../tooling/session-design.md)

**Proposed read model.** Expose the same authorized world projection to
the editor, CLI and JSON-RPC through discoverable `state.inspect` fields.
These are candidate fields. No new command is assumed. Use one observation
watermark across pages. Attach source frame and generation to delayed GPU
facts. A read cannot load, retry or activate a cell.

| Inspect | Show |
| --- | --- |
| Region | Signed key, bounds, layer, origin revision, owner, neighbours, content and save revisions |
| Residency | Requested, queued, reading, decoded, staged, retiring or absent per product, bytes reserved and held, scratch, pins, last fence |
| Readiness | Drawable proxy, committed playable tick, full detail for the requested view and target, actual fallback, missing prerequisites |
| Request | Operation and intent sequence, epoch, destination, demand owners, priority, age, deadline, last progress, limiting stage, failure or superseding request |

## Example observation

Select east in the editor or filter by its travel operation in the
CLI. For the [256 MiB redirect](../../../research/streaming/teleport.md)
both should show the same progression at matching watermarks.

| Tick | East loaded | Playable | Why it is waiting |
| --- | --- | --- | --- |
| 12 | Proxy, collision and staged actors | No | Missing route link. North is superseded but still holds 64 MiB. |
| 14 | Proxy and all required gameplay data | Yes | Refinement cannot fit while the source and north retain leases. |
| 24 | Full target published | Yes | No blocker. Inspect the first coarse and full frames separately. |

Follow a blocker to its dependency, competing reservation or failed save.
Report never requested, unsupported, unknown and failed separately.
Filter by permission before returning keys, hidden actors or diagnostic
relationships. Resume observation from a fresh snapshot after a cursor
gap. A new edit uses the [revision and live observation preconditions](../../identity-and-ownership.md).
A tool's camera has no travel authority.

[Next · Compare the evidence](../../../research/streaming/README.md)
