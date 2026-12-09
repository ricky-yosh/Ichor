# Networking

**Recommendation for review.** Choose an authority model before choosing a transport. Compare snapshots, input replication, and rollback under scripted packet loss and latency.

## Engine capability

Networking is a first-class, optional engine service for 2D and 3D games. Keep its layers composable: session/lobby lifecycle, peer authentication, transport, channels, game commands, replication, authority, prediction/interpolation, visibility and diagnostics. Support client/server and peer-hosted models through the same game-facing concepts; a game may also supply custom policy or transport adapters. Offline games should not pay for or depend on networking.

Keep game meaning above transport. A game declares which entities/components are replicated, who owns or authorizes changes, and how incoming intent is validated. Version schemas and content together. Use reliable ordered delivery for control/lifecycle data where required, and replaceable unreliable snapshots/deltas for rapidly changing state. RPC is suited to discrete requests, not high-rate state streams. Never assume the client is trusted.

## Architectures and tradeoffs

| Model | Strengths | Costs and suitable use |
| --- | --- | --- |
| Server authoritative with snapshots, client prediction and reconciliation | Clear trust boundary; late join and correction can use snapshots; predictable server ownership | Requires server runtime/hosting; prediction needs replayable local systems; snapshots need bandwidth and interest filtering. Broadly useful default capability, not a forced game architecture. |
| Peer-hosted or relayed | Low infrastructure burden and useful for small co-op; GGRS demonstrates input-based rollback over peer transports | Host trust/availability and NAT/platform constraints; peer rollback requires saved state and replay; relay alone does not validate gameplay. |
| Deterministic lockstep | Small input bandwidth; can suit RTS/simulation workloads | Every participant must reproduce the same simulation; latency can gate progress; strict determinism across Blood/compiler/CPU targets is a release gate, not an assumption. |
| State synchronization / snapshots | Tolerates non-deterministic simulation and supports large dynamic worlds; can adapt update rate and precision | More bandwidth; interpolation and reconciliation artifacts; requires per-game prioritization, quantization and interest policy. |

These are complementary strategies. Expose a core protocol seam that allows different replicated entity groups or games to choose snapshot, prediction, rollback, or lockstep behavior without making one technique the engine-wide guarantee. Gaffer’s networking articles explain practical client/server, state synchronization and interpolation tradeoffs; Nakama documents authoritative and relayed service models. [Client/server connection](https://gafferongames.com/post/client_server_connection/) · [State synchronization](https://gafferongames.com/post/state_synchronization/) · [Nakama multiplayer](https://heroiclabs.com/docs/nakama/concepts/multiplayer/)

## Reusable prior art

- **Lightyear** (Rust, Bevy-oriented) implements replication, prediction, interpolation, rollback and correction policies. Useful for studying end-to-end interactions and edge cases; its Bevy coupling means it is not a drop-in Ichor decision. [Book](https://cbournhonesque.github.io/lightyear/book/) · [prediction docs](https://docs.rs/lightyear/latest/lightyear/prediction/)
- **bevy_replicon** demonstrates explicit component replication and visibility scopes, including owner-specific filters. This is useful evidence that replication and per-client interest should be policy/schema-driven. [Replication docs](https://docs.rs/bevy_replicon/latest/bevy_replicon/)
- **GGRS** reimagines GGPO as a Rust rollback session library. It asks the game to save/load state and advance frames in a defined order; Matchbox supplies a WebRTC socket path for browser play. This makes rollback an opt-in simulation contract, not an automatic ECS feature. [GGRS](https://github.com/gschup/ggrs) · [GGRS requests/state](https://docs.rs/crate/ggrs/latest/source/docs/requests-and-events.md) · [Matchbox](https://github.com/johanhelsing/matchbox)
- **ENet** is a reliable UDP transport library, not a complete replication/security/session solution. **WebTransport** offers browser streams and unreliable datagrams over a web transport session, but browser/platform support and server deployment still need verification against Ichor targets. [ENet](https://github.com/lsalzman/enet) · [W3C WebTransport](https://www.w3.org/TR/webtransport/)
- **Nakama** is a reusable backend/service example for authoritative matches, relayed matches and matchmaking; it is an optional integration boundary rather than an engine runtime dependency. [Authoritative matches](https://heroiclabs.com/docs/nakama/concepts/multiplayer/authoritative/) · [Relayed matches](https://heroiclabs.com/docs/nakama/concepts/multiplayer/relayed/) · [Matchmaker](https://heroiclabs.com/docs/nakama/concepts/multiplayer/matchmaker/)

## Simulation, identity and tooling dependencies

Requires stable entity identity/generation and cross-session identity mapping; fixed simulation ticks; explicit system ordering and rollback eligibility; input command frames; transform and physics ownership; deterministic/versioned serialization; component change tracking; content/build hashes; and a headless runtime that can run as a server. Interest management depends on game-defined visibility predicates/spatial indexes, and should filter both entities and sensitive components. Transport callbacks feed bounded queues; game state changes only at documented simulation boundaries.

Keep packet encoding, replication scheduling, prediction history and backend I/O inside runtime systems. Do not route per-frame packets or component changes through JSON-RPC. The agent-facing typed API and development CLI should instead create test sessions, inject frame-stamped inputs, inspect authority/replication state, set controlled latency/loss, capture packet and tick traces, and compare deterministic replay hashes. Shared engine state remains authoritative while tools observe and issue bounded commands.

## Portability and performance

Transport is a platform adapter: native UDP/QUIC, browser WebRTC/WebTransport, and console/mobile platform services have different socket, encryption, threading and certification constraints. Preserve a common channel/session abstraction, but permit capability discovery and target-specific implementations. Avoid assuming raw UDP or general-purpose sockets are available on every target. Reuse pooled packet buffers, batch entity changes, quantize schema-defined fields, prioritize by relevance and budget bandwidth; track packet size, loss, RTT, jitter, queue depth, tick drift, rollback depth and correction magnitude.

## Blood gates

Before selecting transport crates or promising deterministic rollback/lockstep, establish Blood's socket and TLS/crypto APIs, async and thread model, binary serialization/FFI/ABI support, fixed-width numeric behavior, compiler target matrix (web/mobile/console/server), and native library packaging. These uncertainties do not block defining versioned replication contracts, fixed-tick input frames, authority boundaries, a headless server mode, or test/diagnostic surfaces.

## Decisions still open

- Is server-authoritative snapshot replication the recommended default profile while keeping peer-hosted and rollback profiles available?
- What is engine-owned versus adapter territory for discovery, identity/authentication, matchmaking, relay and dedicated-server hosting?
- What minimum built-in transport capabilities must every target provide, and which targets can use alternate transports?
- What state must a rollback-capable system snapshot, and how will non-rewindable side effects (audio, network sends, asset loads) be deferred or replay-safe?
- How are replication schemas negotiated and migrated across game/content versions?
- What is Ichor's declared nondeterminism boundary, especially across physics, scripting and multiple platforms?
