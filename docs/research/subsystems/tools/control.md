# Engine control, authoring, and agent access

**Recommendation for review.** Publish discoverable typed operations and define their effects on shared state. Test stale writes, retry after a lost response, reconnect, and development-only access.

**Scope.** Ichor is a general-purpose 2D/3D engine whose complete development workflow must be usable by a person or an agent. The GUI is one client of shared engine/project state; it is not the authority and is not required for agent work. This note extends the agreed direction in [engine control](../../../decisions-made/engine-control.md).

For local proxy measurements, see the [codec comparison](../../engine-protocol/README.md)
and [dense preview follow-up](../../engine-protocol/transforms/README.md).

## Capability map

| Capability | Architectural role | Dependency |
| --- | --- | --- |
| Typed operation catalog | One schema for discoverable operations, parameters, results, errors, permissions, and versioning | Runtime reflection/metadata and operation registry |
| JSON-RPC control service | Read and mutate project/session state, invoke tests, receive change notifications | Stable object identity, transactions/revisions, serialization |
| Normal CLI | Full headless workflow: create/build/run/test/inspect/edit/capture/replay/package | Control contract plus build, asset, test, and distribution services |
| Development debug CLI | Explicit pause/step/inspect/override/trace operations | Development capability gate, scheduler and diagnostics |
| GUI/editor | Visual authoring and observation through same operations and state stream | Control client, renderer, input/picking, UI, asset browser |
| Headless runner | Run projects without GUI; accept scripted input, deterministic clock, state queries, captures | Platform abstraction, controllable clock and inputs, optional capture adapters |
| Record/replay | Reproduce input, clock, random seed, external events, and approved edits; inspect divergence | Deterministic simulation, serialization/snapshots, stable IDs and versioned event schemas |

These are capability boundaries, not milestones. Profilers, frame captures, asset inspection, test discovery, crash reports, remote collaboration, and platform deployers should be discoverable operations over the same control model where practical. Per-frame physics, rendering, and audio mixing stay internal to the runtime; tools ask for meaningful changes or bounded diagnostics rather than issuing inner-loop commands.

## Architecture choices to preserve

1. **Authoritative state lives behind the engine service.** GUI and CLI use the same command/query layer. Mutations return the resulting revision and events; clients can reconnect and resnapshot. Edits that may conflict should carry an expected revision and return a structured conflict instead of silently overwriting newer state.
2. **Keep project and live-session state distinct.** The contract should name the target explicitly (project document, running world, build config, etc.) and define which operations persist, are transient, or can be promoted from play session to project. This is an open policy question, not a reason to split into unrelated APIs.
3. **Define operations once; generate outward surfaces.** Prefer typed operation definitions that generate runtime registration, JSON schemas/OpenRPC, CLI help/completions, docs, and client types. Generation reduces drift, while generated artifacts should be checked in or reproducibly produced. Runtime discovery may filter methods by build capability and permission.
4. **Make event recovery explicit.** A change stream needs monotonically ordered session revisions, subscription cursors, and a resnapshot path after cursor expiry. Mutating calls need [scoped idempotency keys](../../../architecture/tooling/client-authority.md#writers-and-retries) for safe retries after lost responses. JSON-RPC alone does not specify these semantics. [AWS on retries](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) explains why the caller's intent matters even when two payloads match.
5. **Make debug authority a build/runtime capability.** Shipping configurations exclude Debug handlers and reject direct requests before dispatch. The dev CLI requests named capabilities, records overrides in trace/replay, and cannot bypass object/type validity or memory safety.
6. **Use transports as adapters.** Start with a local process transport suitable for CLI/GUI; keep JSON-RPC transport-neutral, and add remote transports only with authentication, authorization, and explicit exposure policy. Browser/WebAssembly hosts may need a different transport/capability set.

## Prior art and alternatives

| Approach | Evidence / benefit | Cost or limit | Ichor implication |
| --- | --- | --- | --- |
| Bevy Remote Protocol (BRP) | JSON-RPC 2.0; built-in ECS query/get/insert/remove operations, type schemas and `rpc.discover`; custom methods; HTTP transport plugin is separate from the control plugin. This cleanly separates engine integration from transport. [BRP docs](https://docs.rs/bevy_remote/latest/bevy_remote/) · [HTTP transport](https://docs.rs/bevy/latest/bevy/remote/http/index.html) | BRP is centered on reflected ECS state. It does not itself define Ichor's project edits, GUI synchronization policy, CLI workflow, replay, authorization model, or Blood bindings. Exposing arbitrary component mutation can bypass domain invariants. | Reuse the pattern of registered typed operations + discoverability + optional transport. Add engine-level transactional operations and capability checks; do not equate raw ECS mutation with the entire product contract. |
| Origin Engine | Repository describes a single IDL generating TypeScript API, host traits, schemas, and wiki; reflection is shared by inspector/probe/scenes/docs. It also documents an `og` CLI, headless native host, command channel, probe, scripted input, captures, world dumps, and deterministic replay. [Origin Engine repository](https://github.com/originai-game/origin-engine) | Evidence is the repository's own design and implementation claims, not independent validation. Its product/runtime choices (Rust + wgpu + TypeScript, web-first host) are not presumed portable to Blood or suitable for Ichor. | Strong precedent for schema as a shared source and for headless/replay being engine features from the start. Evaluate its schemas, probe, CLI, and replay independently; no dependency is selected. |
| Static contract-first schema (OpenRPC/JSON Schema) | OpenRPC describes JSON-RPC methods and parameter/result schemas; `rpc.discover` is the standard discovery method. Can generate docs/clients and automation tests. [OpenRPC specification](https://spec.open-rpc.org/) | Requires maintaining or generating a contract; schemas alone cannot express all stateful semantics, authorization, revisions, or execution timing. | Use OpenRPC as a published interface format candidate, with richer operation metadata for permissions, target state, transactional behavior, and events. |
| Generated schema from runtime registrations | Avoids a parallel method list and can reflect available plugins/build capabilities. | Runtime metadata may be incomplete; dynamic schemas make compatibility reviews and offline tooling harder. | Likely combine authored typed definitions with runtime discovery/filtering; keep a versioned exported catalog for offline CLI/docs. Decide source of truth after Blood metadata/codegen evidence. |

### Headless, test, and replay as engine features

Headless means no GUI, not necessarily no renderer: a runner may support null rendering for simulation tests and offscreen rendering for visual regression. Its capabilities should be queried instead of guessed. A reproducible run records engine/build/schema versions, seed, fixed clock/tick sequence, input, external results, and tool edits. Replay reports the first divergent tick and useful world/state diff; it should not claim cross-platform bit determinism until measured. Audio can be tested through command/event capture and offline render where supported.

## Dependencies and decisions

**Can decide now:** shared authoritative state; GUI and full CLI as peers; agent workflow without GUI; typed discoverable operations; dev-only debug capabilities; headless simulation, scripted input, capture, and replay as first-class engine capabilities; keep timing-critical inner-loop work internal; versioned state/change and operation contracts.

**Wait for Blood evidence:** reflection/type metadata, macro/codegen/build integration, FFI and process/worker support, threading and atomics, memory ownership and serialization interop, targets where a local service can run, and what runtime/CLI can share across native and web deployments. These affect implementation mechanisms, not the engine's intended capabilities. Track against [Blood evidence](../../blood.md).

**Still open:**

- What are the canonical project/session state boundaries and promotion rules?
- Which local transport best fits GUI + CLI (stdio/subprocess, local socket, or embedded calls) across target platforms?
- What is the operation compatibility/versioning policy, and which schemas are stable for third-party tools?
- How are subscriptions resumed, revisions scoped, and non-idempotent retries deduplicated?
- Which debug capabilities exist in development builds and how are they audited in replay?
- How much replay determinism is guaranteed within one platform/build versus across platforms/builds?

## Concrete validation cases

1. CLI creates a 2D project, runs it headlessly, injects timestamped input, and returns structured build/test failures; no GUI is launched.
2. GUI and CLI inspect the same object; GUI edits it; a CLI edit based on an older revision gets a conflict, rereads, retries, and both clients converge on one value.
3. Disconnect a client during changes; reconnect with a cursor, receive incremental updates when retained, otherwise resnapshot without stale state.
4. Debug CLI pauses at tick N, applies a named override, captures state, and records enough trace for deterministic replay; production build rejects the same raw RPC method.
5. Replay a fixed test corpus in native headless and supported browser/offscreen runners; report deterministic guarantees and first divergence instead of masking platform-specific differences.
6. Generate/validate the operation catalog, CLI help, docs, and typed client bindings from one schema source; CI detects drift and checks compatibility changes.
