# Agent interface precedents

This note records primary-source evidence for an agent-facing surface. It is a
research input, not a dependency recommendation or implementation plan. Retrieved excerpts are linked to commit refs where verified; moving-branch links include the retrieved file blob SHA (not a commit ref).

## JSON-RPC 2.0

The [official specification](https://www.jsonrpc.org/specification) defines the [agreed JSON-RPC messages](../decisions-made/engine-control.md). Transport framing stays open. Direct HTTP retrieval was not verified in this pass. BRP source and OpenRPC below corroborate the request/result/error shape, but neither changes the specification. JSON-RPC request IDs correlate requests, not transactions; a transport batch is not an atomic mutation or guaranteed execution order. Ichor-specific revisions, idempotency, job and observation cursors are separate.

## Bevy Remote Protocol (BRP)

* [Bevy remote module, `lib.rs`](https://github.com/bevyengine/bevy/blob/bcf5c14b68f7268ff6edba1c3b5cf2e1819712bd/crates/bevy_remote/src/lib.rs)
  (`a7f0d3f6068fe524539e7756c8220cb25c038aa4`) explicitly describes a
  JSON-RPC 2.0 protocol, with required `method`/optional `params`, echoed
  arbitrary JSON `id`, and `result`/`error` responses.
* The same source documents domain operations rather than generic RPC only:
  query/get/insert/remove/mutate ECS components, entity spawn/despawn and
  reparenting, resource operations, event triggering, registry schema,
  diagnostics, and `+watch` methods. This is a useful precedent for a
  world-oriented surface: discovery and mutation can share one envelope, while
  watches provide incremental change delivery.
* It defines JSON-RPC and domain error codes (for example invalid params,
  method-not-found, entity-not-found, component-not-present), and a responder
  that can stream watch results and close when the client stops reading. This
  gives clients machine-checkable failure classes and a backpressure boundary.

Tradeoff: BRP is a concrete, reflection-heavy ECS API, not an agent protocol.
Its fully qualified Rust type names and Bevy entity IDs are engine-specific;
the broad query surface can also expose more mutable state than a least-
privilege agent should receive. Its watch behavior is frame/tick-oriented and
would need explicit lifetime, authorization, and snapshot semantics outside a
Bevy process.

## OpenRPC

* [OpenRPC 1.3 specification](https://github.com/open-rpc/spec/blob/876aa30e341f7669f5ba261e89520a5fc3057038/spec/1.3/spec.md)
  (commit `876aa30e341f7669f5ba261e89520a5fc3057038`) specifies a
  language-agnostic description of JSON-RPC 2.0 APIs. A method has a unique
  name, ordered content-descriptor parameters, an optional result descriptor,
  examples, and `paramStructure` (`by-name`, `by-position`, or `either`).
* [OpenRPC repository README](https://github.com/open-rpc/spec/blob/master/README.md)
  (retrieved blob `4b6bed07513405bf9711f2a0d1a3149c73073cad`) confirms the repository is the
  specification/tooling source and that versions are published as schemas.

Tradeoff: a machine-readable contract supports generated clients, validation,
documentation, and compatibility review without inventing a transport. It
describes request/response methods well, but is not itself discovery,
authorization, subscriptions, cancellation, or human-approval policy. A
surface with stateful observations or long-running work needs extensions and
must avoid treating the schema as a security boundary.

## Model Context Protocol (MCP)

* [MCP tools specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/8ac6f19d8ba53dde4860021ab9e7f3e1187f120f/docs/specification/2025-06-18/server/tools.mdx)
  (commit `8ac6f19d8ba53dde4860021ab9e7f3e1187f120f`, file SHA
  `7ecf3c74b0724c4940465bfd00a83af276831d17`) defines model-controlled
  `tools/list` discovery and `tools/call` invocation over JSON-RPC, paginated
  listings, `tools/list_changed`, JSON-Schema input/output, structured and
  multimodal results, resource links/embedded resources, and separate protocol
  errors versus tool execution errors.
* The source explicitly calls tool annotations untrusted, requires input
  validation/access control/rate limiting/output sanitization, and recommends
  confirmation for sensitive operations plus timeouts and audit logging.

Tradeoff: MCP has the clearest agent UX contract and safety vocabulary, and its
tool/resource split maps naturally to commands versus inspectable artifacts.
However, the protocol leaves transport and the user interaction model to
implementations; an engine still needs to define stable domain IDs, mutation
atomicity, leases/cancellation, and consistency of resource reads. Tool
descriptions and annotations are data, not authority.

## Sculta (agent-native product precedent)

* [Sculta README](https://github.com/wrong-nebula/sculta/blob/main/README.md)
  (retrieved blob `5f02f72ccb0407d20ade1bc140165fb61304cd7a`) presents a compact declarative
  CLI/WASM engine with an MCP server, transactional evaluation, inspect/export
  tools, and an agent setup guide/`AGENTS.md`/`SKILL.md`/`llms.txt` package.
  It also describes a fused `eval(out=[])`, delta-first `observe()`, and
  staleness synchronization to reduce turns and response tokens.

This is useful product evidence for minimizing tool count and making outputs
explicit, but its README's benchmark numbers and compatibility claims are
self-reported; they are not an independent protocol standard. The repository
is also much more specialized (CAD/mesh modeling) than a general engine, so
its declarative language, transaction model, and token figures should not be
generalized without reproducing the workload.

## Synthesis (constraints to carry forward)

Across the precedents, the durable pieces are: JSON-RPC-shaped correlation and
typed errors; a versioned, machine-readable schema; explicit discovery with
pagination/change notification; structured outputs plus artifact/resource
handles; bounded mutation and cancellation/timeout semantics; and a visible
approval/audit boundary for side effects. The main limitations are equally
consistent: protocol schemas do not confer authorization, generic RPC does not
define world consistency, and engine-specific IDs/reflection must be hidden
behind stable contracts if agents are expected to survive implementation
changes.
