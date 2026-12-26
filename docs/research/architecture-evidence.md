# Architecture design evidence register

This supplements [prior subsystem research](subsystems/README.md), not replaces it. During the design pass, direct HTTP retrieval was restricted; the following primary-source excerpts were subsequently retrieved through the GitHub connector. Tags identify historical examples, not recommended versions; for moving branches, the retrieved blob SHA identifies the exact file content. The evidence supports design patterns, not dependency readiness, Blood interop, empirical performance or comparative quality.

| Area | Retrieved primary source | What it actually supports; limitation |
| --- | --- | --- |
| ECS | [Bevy 0.15.3 storage module](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_ecs/src/storage/mod.rs#L1-L20) | Distinct columnar tables, sparse sets and singleton resource storage; optimized for different access patterns. Not proof that hybrid storage is best for Blood. |
| Scheduling | [Bevy 0.15.3 schedule module](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_ecs/src/schedule/mod.rs#L1-L110) | Named system sets, exclusive system tests and parallel execution test illustrate execution and testing separation. Does not establish Ichor scheduling or determinism. |
| Plugins | [Bevy 0.15.3 plugin lifecycle](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_app/src/plugin.rs#L7-L75) | Build/ready/finish/cleanup phases and unique plugin identity; asynchronous readiness motivates explicit registration/activation. Cleanup here precedes schedule execution, not proof of runtime unload. |
| Physics adapter | [Jolt 5.2.0 architecture](https://github.com/jrouwe/JoltPhysics/blob/v5.2.0/Docs/Architecture.md#creating-bodies) | Body creation/add/remove/destroy lifecycle, staged batch insertion and locking/non-locking interfaces illustrate why an adapter must own synchronization and public handles. Not a solver selection or guaranteed replay. |
| Rendering | [Bevy 0.15.3 graph](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_render/src/render_graph/graph.rs#L20-L42) | Retained graph with nodes, edges, resource slots and subgraphs, immutable while executing. Does not imply automatic aliasing or cross-API barriers. |
| Shader portability | [Slang README](https://github.com/shader-slang/slang/blob/master/README.md) (blob `2581735c67d1bdf231cfaea3b8b63f1ad655ccaf`) | Project describes multi-target output, capability checking and modular compilation. Target parity, performance and Blood FFI remain unevaluated. |
| Temporal reconstruction | [FSR 2.2.1 integration guide](https://github.com/GPUOpen-Effects/FidelityFX-FSR2/blob/v2.2.1/README.md) | Documents input resources, motion vectors, reactive masks, temporal AA, camera jitter and cuts; supports evaluating history contracts. Vendor quality claims not independently tested. |
| Neural reconstruction | [Intel XeSS SDK README](https://github.com/intel/xess/blob/main/README.md) (blob `223b9668d9d80204bfe9dbc617f639973d4f1be3`); [NVIDIA DLSS SDK README](https://github.com/NVIDIA/DLSS/blob/main/README.md) (blob `53eabf65f9013d58bd280b7ffba9a41b37522905`) | Intel distinguishes super resolution, frame generation and latency technology and lists separate integration guides; NVIDIA provides an SDK repository and separate spatial scaling SDK. These are vendor documentation, not inspected models or independent device/quality comparisons. |
| Typed remote control | [Bevy 0.15.3 remote module](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_remote/src/lib.rs#L1-L140) | Explicit transport plugin separate from service, JSON-RPC request/reply/error examples and component queries. Does not specify collaborative transactions/undo. |
| Discoverability | [OpenRPC repository README](https://github.com/open-rpc/spec/blob/master/README.md) (blob `4b6bed07513405bf9711f2a0d1a3149c73073cad`) | Versioned spec and historical schema distribution are documented. Review the chosen actual specification before adopting any method catalog or compatibility rule. |
| Headless / CLI | [Godot 4.3 command-line guide](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/editor/command_line_tutorial.rst) (blob `f240b54bfaf28f4bd618a1dc4c7c19d8a2f6b2d7`) | Documents headless display/dummy audio, movie capture, fixed FPS and build-type-specific command availability. Fixed presentation FPS is not fixed simulation or replay determinism. |
| Content | [Bevy 0.15.3 asset module](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_asset/src/lib.rs#L1-L140); [glTF 2.0 specification index](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/README.md) (blob `97ff9c7b0616ddc13281cbc268fc04c710bffc12`) | Bevy describes async loading, typed reference-counted handles, dependency readiness and file-watcher reload. glTF index distinguishes core specification, generated schema and extensions. Does not establish Ichor persistence, safe reload or a chosen source format. |
| Platforms | [SDL 3.2.0 platform list](https://github.com/libsdl-org/SDL/blob/release-3.2.0/docs/README-platforms.md) | Enumerates supported and unsupported targets; listing is not device/SDK qualification. |
| Performance | [Google Benchmark 1.9.1 user guide](https://github.com/google/benchmark/blob/v1.9.1/docs/user_guide.md), [variance guide](https://github.com/google/benchmark/blob/v1.9.1/docs/reducing_variance.md) | Structured report formats and discussion of repetitions, frequency, scheduling and cache noise motivate recorded environments and distributions. Microbenchmarks don't predict whole-engine performance. |

Other links in the deep dives are inherited research or unverified evaluation leads; confirm exact version, license, target support and relevant details before using them to approve a dependency. Nothing in the register constitutes a Blood probe or an executable contract test.

## Verification tools

The [current comparison](blood-verification.md) connects the released
Blood APIs to the [test strategy](../architecture/tooling/verification-design.md#choosing-a-test)
and [Ichor runs](../../PROGRESS/work.md#blood-0023-migration).
The [original comparison](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-verification.md)
separates earlier Blood experiments from source review of Tear 0.4.0.
See the [two-client pilot](../../PROGRESS/work.md#scene-edit-pilot)
and [CI replay](../../PROGRESS/work.md#continuous-builds) for prior evidence.

## Agent-oriented transaction precedent: Sculta

Retrieved the maintainers' [README](https://github.com/wrong-nebula/sculta/blob/main/README.md) (blob `5f02f72ccb0407d20ade1bc140165fb61304cd7a`), [API reference](https://github.com/wrong-nebula/sculta/blob/main/docs/reference/apis.md) (blob `f14a117dda84918896e6cc0f92f7f20987be973b`), and [agent integration guide](https://github.com/wrong-nebula/sculta/blob/main/AGENTS.md) (blob `0e3a06fae7a9a2e45ed81b8afe3f09cc98030ccb`) during the adversarial audit. The API reference identifies version 0.4.6.

- The documented strict evaluation rolls back a failed geometric operation or invariant check, including persistent scalar state. This motivates validating Ichor authoring transactions before publication, not copying the geometry model or claiming rollback of arbitrary effects.
- The agent guide documents revision-linked render/export staleness (`sync:`) and compact delta-first observations. Useful inspiration for explicitly labelled last-good or stale previews and artifact manifests; a game engine also needs simulation tick, content generation, target/configuration and presentation history.
- Grouped evaluation, validation and optional outputs reduce tool round trips, but a successful edit and a failed asynchronous export have different outcomes. Ichor should return separate status and provenance rather than imply an irreversible effect was rolled back.
- A small modeling engine is not a precedent for renderer, ECS, scheduling or Blood selection. Its benchmark claims and implementation guarantees were not reproduced; neither its DSL, Rust implementation, MCP, nor its tool count are Ichor requirements.

## Cross-subsystem evidence retrieved for the audit

| Retrieved source | Narrow supported inference |
| --- | --- |
| [SDL 3.2.0 events header](https://github.com/libsdl-org/SDL/blob/release-3.2.0/include/SDL3/SDL_events.h#L250-L370) | Event timestamps are nanoseconds from SDL's clock; device identity and removal are explicit. Timestamps alone do not define simulation tick assignment. |
| [SDL 3.2.0 audio header](https://github.com/libsdl-org/SDL/blob/release-3.2.0/include/SDL3/SDL_audio.h#L20-L80) | Audio streams, device-driven mixing, optional callbacks and default-device migration illustrate a different lifetime and clock from fixed simulation. |
| [Godot 4.3 AnimationTree](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/animation/animation_tree.rst) (blob `bd9fb8d00e7d471b205174610fa5303462fa02da`) | Reusable clips separate from playback graph; blending and state machines are useful precedents, not a transform-authority contract. |
| [Godot 4.3 UI navigation](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/ui/gui_navigation.rst) (blob `dbac7f48675b219b7fea6cd0e70a4e9593d42278`) | Focus changes, explicit neighbors, keyboard/controller support and hidden-element focus loss motivate semantic UI tests; this does not prove accessibility compliance. |
| [Godot 4.3 high-level multiplayer](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/networking/high_level_multiplayer.rst) (blob `00dcd395c9a3a8410f9f3a724f3000ffd6c70ccf`) | Distinguishes high/low-level API and target-dependent transport availability; no proof of Ichor replication or rollback. |

## End-to-end integration evidence

Retrieved during the final integration pass through the repository connector. Moving-branch references below identify the retrieved file by blob SHA, not a commit ref; project claims are not independently reproduced.

| Primary source | Observed pattern and limitation |
| --- | --- |
| [Cargo package layout](https://github.com/rust-lang/cargo/blob/d73d2caf9e41a39daf2a8d6ce60ec80bf354d2a7/src/doc/src/guide/project-layout.md) (blob `c4360af019ce4dcaaa94df058956510f0738d0b3`); [Godot 4.3 debugger panel](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/scripting/debug/debugger_panel.rst) (blob `2e387ce3f981202d1c5b0ab9ba50ba96a9402dea`) | Conventional project layout and debugger stack/breakpoint/step concepts motivate explicit source/build identity and debug provenance. Neither specifies Blood file syntax or debugger ABI. |
| [Khronos KTX Software README](https://github.com/KhronosGroup/KTX-Software/blob/main/README.md) (blob `de858fc0f98a0723f5b000fd55e9db39d211bd87`) | Texture container, mipmaps, block-compressed/uncompressed formats and Basis transcode paths illustrate target-dependent derived representations; not a quality/budget benchmark or approved codec. |
| [ozz-animation README](https://github.com/guillaumeblanc/ozz-animation/blob/master/README.md) (blob `15311e86545d46cc57171d68da5a00999a0ed115`) | Runtime sampling/blending separated from offline conversion to optimized structures, renderer/engine-agnostic design claimed. Does not establish animation/physics ownership or Blood linkage. |
| [miniaudio README](https://github.com/mackron/miniaudio/blob/master/README.md) (blob `7d885375388c6d27507962d828f6dacd727dab70`) | Low-level raw audio access, high-level mixing/effects/spatialization and node graph/resource management motivate distinct device/mix/content boundaries. No real-time or deterministic device-output guarantee for Ichor. |
| [Lightyear README](https://github.com/cBournhonesque/lightyear/blob/main/README.md) (blob `e0974441e3a353edc4edd809bf86a6287f8115b8`) | Describes server-authoritative multiplayer, distinct IO/connection/input/replication/prediction/interpolation layers and a WASM/WebTransport path. Candidate-specific claims, not a transport or engine dependency decision. |
| [GGRS README](https://github.com/johanhelsing/ggrs/blob/main/README.md) (blob `6bd661f7ea8aca08806b0e553b4e4347b43c9dcd`) | P2P rollback design returns requests for a game to fulfill rather than owning the game simulation. Supports explicit rollback boundary and capability profiles; project reports early development status, not a universal determinism or network side-effect guarantee. |
