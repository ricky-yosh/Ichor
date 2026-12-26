# Subsystem dependency map

This is the proposed module list for the [full engine](../decisions-made/game-targets.md).
Read across for each selected capability. These are interfaces, not a
startup order or a list of required packages. Scope the device paths using the
[presentation modes](presentation/rendering.md#presentation-modes),
[audio service checks](service-contracts.md) and
[player UI checks](presentation/ui.md#evidence-by-profile).

| Subsystem | Depends on | Provides |
| --- | --- | --- |
| World / ECS | Scoped identity, component type descriptions | Entity lifetime, component queries, validated mutations |
| Scheduling | World access declarations, clocks, job execution | Ordered phases, ticks, safe points for edits |
| Extensibility | Module lifecycle and dependency declarations | Registration of types, systems, importers, and tool operations |
| Serialization | Type schemas, persistent IDs, migrations | Scene and save data, reference remapping |
| Project and build | Blood source snapshot, toolchain, target and module declarations | Candidate build, typed catalog, diagnostics and activation record |
| Platforms | Host capabilities and target SDKs | Files, windows, timers, devices, jobs, sockets |
| Assets | Platform I/O, format handlers, asset identity | Loaded handles, dependency graph, cooked content |
| World streaming | Persistent edits, cell generations, gameplay dependencies and residency limits | Playable 2D chunks and 3D cells, distinct proxy and detail readiness |
| Input | Platform events or test input, clocks | Actions and timestamped input for UI and simulation |
| Character Control | Intent, published body state, rig and controller capabilities | Motor or joint targets, inspectable per-character state |
| Physics | World transforms, drives, fixed-step schedule, collision assets | Backend-resolved contacts, constraints, queries and body poses |
| Gameplay environment | Authored rules, fixed ticks, world state | Water boundaries, observer permissions and required cue events |
| Animation | Clips, rigs, clocks, world properties | Sampled poses, root motion, events |
| Preview settings | Workspace or one-run request, shipping recipe, capabilities and gameplay constraints | Inspectable typed settings for each view |
| Rendering | Mode, view settings, assets, extracted scene and poses, qualified adapter for capture | Replaceable passes, 2D/3D frames, captures and diagnostics where supported |
| Audio | World events, decoded or streamed assets and sample timing for mixing, device clock for live output | Command diagnostics, offline mix or device output |
| Player UI | Input and logical controls, layout, fonts, images and rendering for visual output | Interaction, focus and accessibility semantics, draw data for visual profiles |
| Networking | Transport, tick policy, identity mapping, serialization | Replication and reconciliation |
| Scripting | Type and operation contracts, module lifecycle, schedule | Game-defined behavior and extension hooks |
| Shared backend | Discoverable schemas, permissions, revisions, scheduler | Typed JSON-RPC operations, jobs, ordered edits, history and authorized views |
| Regular CLI | Backend catalog and session | Headless authoring, inspection, undo and redo, tests and support reports |
| Point & Tell | Authorized scene identities, replay observations and creator instruction | Inspectable, correctable target and edit scope across authorized clients |
| Playable previews | Validated proposal, pinned products and isolated simulation | Private play, explicit discard or acceptance through the shared backend |
| Music authoring | Editable source, asset custody, authoring tools and audio service | Revisable composition, audition and versioned source choice for a game event |
| Editable sources | Typed shared backend, project storage, asset identity, dependency graph and rights | Scoped plans, reversible source revisions, recovery and explicit publication |
| Terrain sculpting | Editable sources, world streaming, collision requirements and rendering | Shared height boundaries, compatible ground and visual products |
| Interactive mesh editing | Editable sources, source topology and placement bindings. Rune requires the S05 scene–mesh round trip | Validated geometry, UV and normal data, explicit shared or forked use |
| Sprite editing | Editable sources, pixel and palette data, animation sampling | Layered frames, exchange images and paired atlas and clip products |
| Texture painting | Editable sources, pinned mesh surfaces, UVs, material channels and visible hits | Revisable strokes, masks and channel-correct material products |
| Cinematic sequencing | Editable sources, scene bindings, fixed clock, camera, animation and audio services | Timed cuts, sampled poses and synchronized cue intents for a view |
| Debug CLI | Development build, backend capabilities and scoped targets | Named setup, faults and live controls excluded from release |
| Editor | Same backend, authorized live changes, Rune host, personal layout and view identities | Synchronized inspectors, Activity, independent editors and native windows |
| Verification | Versioned fixtures, inputs, profiles and runtime observations | Headless replay, separate visual checks and retained evidence |
| Distribution | Compiler and target SDK, assets, plugin manifest, build settings | Validated target packages and build reports |

## Follow the boundaries

- [Blood builds](runtime/code-workflow.md) supply code and descriptors.
  Check [activation with compatible products](delivery/release-trace.md#m4--build-together)
  before a game uses the result.
- [Shared controls](tooling/README.md) precede the [editor](tooling/reactive-canvas.md).
  Keep [Debug](tooling/agent-debug.md) out of [release packages](delivery/distribution.md#release-closure).
  The unqualified [typed CBOR trial](tooling/session-design.md#control-and-preview-data)
  applies only to dense transient transform previews.
- [Point & Tell](tooling/point-and-tell.md) identifies the intended edit.
  [Playable previews](tooling/playable-previews.md) exercise proposals.
  [Music authoring](tooling/music-authoring.md) supplies game content.
  These responsibilities can share modules.
- Establish [workspace identity, recovery and constraints](tooling/canvas-layout.md#tree-and-invariants)
  before interactions depend on pane placement. Check real input and
  [surface lifetimes](tooling/workspace-witnesses.md#detach-and-recover)
  before crediting window behavior. The [two-group shell](../design/audit/workspace.md)
  cannot qualify nested workflows.
- [Source editing](tooling/authoring/README.md) starts headlessly. Rune
  consumes the [UI foundation](tooling/frontend-integration.md#editor-ui-foundation).
  [S05](tooling/authoring/mesh.md#scene-to-mesh-and-back) gates interactive
  mesh editing. Painting can use an imported mesh with valid UVs.
  Sequencing can use published clips without graph or rig editors.
- [Character Control](simulation/physics.md#character-control) has two optional
  learned candidates for [per-character qualification](../research/physics/locomotion/checks.md).
  Maintain one [transform owner](service-contracts.md)
  per phase, including animation and ragdoll handoffs.
- [Streaming](runtime/streaming/README.md) gates play. [Simulation](simulation/README.md)
  owns interactions. [Presentation](presentation/README.md) consumes
  published data under the [preview policy](presentation/presets/README.md).

Register the minimal extension interface before discovering plugin commands
to avoid a startup cycle. See [execution](runtime/execution-design.md).

[Cross-subsystem boundary contracts](service-contracts.md) · [Subsystem architecture](README.md) · [Decision order](design-sequence.md)
