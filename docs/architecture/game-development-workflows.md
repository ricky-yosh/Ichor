# Game development workflows

This is a complete reference workflow for building two representative games with
Ichor: a 2D room-based roguelike and a 3D third-person action game. It is a
workflow description, not an implementation plan or a claim that the contracts
already run. Both games use the same engine services, project/session model,
headless runner, GUI, and export path; they differ in content, camera,
presentation, and fixture scale.

The incoming audited contract inventory plans **205 baseline checks**: 144 audited engine
checks, 23 agent-interface checks (167 before GUI), and 38 GUI checks.
The final integration pass adds 18 narrowly scoped cross-owner checks for 223 planned checks in total; see the [end-to-end audit](end-to-end-audit.md). The families and ranges named below are references to the canonical source tables,
not a reduced acceptance list. A workflow is qualified only when every
applicable required check in those tables has a registered fixture and result;
the examples here are representative validation slices, not a scope cutoff.
All checks are currently specified/unimplemented unless their source says
otherwise; design review is not execution evidence.

## Shared lifecycle: empty project to playable prototype

1. **Create and choose a profile.** Create a project, select a 2D or 3D target
   profile, set the fixed-step/presentation policy, and record project,
   engine, toolchain, and target identities. The GUI, CLI, and agent use the
   same discovered operations and session. Validate identity and ownership
   with `ECS-ID-001–004`, `SES-DISC-001`, `SES-CATALOG-013`, and
   `AG-DISC-001–004`; expose missing capabilities before tick 0 with
   `EXE-BACKEND-001–004` and `QUAL-01`.
2. **Establish the first authored slice.** Add a scene, persistent object IDs,
   component schemas, an input action, and one game system. Use stable asset
   IDs rather than paths or process-local handles. An optional read-only plan can be reviewed before committing a validated batch; no GUI review gate is imposed on authorized agent transactions; malformed, stale, or unauthorized edits have no
   partial effect (`AG-EDIT-001–005`, `SES-ATOMIC-019`, `ECS-COMP-001–002`).
3. **Import and inspect content.** Import source files into a dependency graph,
   inspect typed records and diagnostics, and publish an immutable
   `ContentGeneration`. Keep source scenes reviewable and derived/cooked
   products reproducible. The minimum content slice is `CONTENT-001–008`,
   `CONTENT-012–014`, and `CONTENT-019–023`.
4. **Run a vertical slice.** Start an isolated session pinned to that
   generation, inject an action frame, advance a fixed tick, query state/events,
   and capture a frame or summary. Pause/step, barriers, access declarations,
   and lifecycle cleanup are checked by the `EXE-TIME-001–002`,
   `EXE-SCHED-001–004`, `EXE-BARRIER-001`, and `EXE-PLUGIN-001–004` families.
5. **Iterate safely.** Edit through the GUI or agent, observe revisions, resolve
   conflicts explicitly, and hot-reload only after a validated product is
   published at a safe point. Existing handles remain pinned; failed imports
   retain last-good content (`CONTENT-009–011`, `CONTENT-015–018`,
   `SES-CONFLICT-005`, `SES-OBS-017`, `SES-RETRY-006`).

## 2D room-based roguelike

### Authoring and runtime slice

Author a canonical room/biome document containing tile layers, collision and
navigation metadata, spawn tables, doors, pickups, traps, and a persistent room
seed. Import sprites, atlases, tiles, fonts, music, and effects as separate
typed assets. Keep gameplay data (enemy definitions, loot tables, upgrades,
encounter rules) in versioned semantic documents so agents can edit numbers and
references without rewriting binary art. A room generator is a game system,
not an importer: it consumes a declared RNG stream and emits runtime placements at a safe point; only save-relevant objects receive explicit durable gameplay identities and persistent references, not arbitrary live handles or authored IDs.

At runtime, input maps to actions (move, aim, attack, dash, interact), the
fixed-step scheduler advances movement/physics/combat, and events drive
animation, particles, audio, UI, and telemetry. The renderer extracts a 2D
camera view and interpolated transforms; the same world can run with presentation mode none for simulation-only tests (null for graph validation). Physics queries/events use `PHYS-CAP-001`,
`PHYS-OBS-001`, `PHYS-HANDLE-001`, `PHYS-EVENT-001`, and `PHYS-TRANSFORM-001`.
Input, animation, audio, UI, and script boundaries use the corresponding
`SVC-INPUT-001`, `SVC-ANIM-001–002`, `SVC-AUDIO-001–002`, `SVC-UI-001`, and
`SVC-SCRIPT-001` checks.

### Roguelike validation loop

Start with deterministic room seeds and a small fixture: enter room, collect a
known item, take damage, open a door, die, and restart. Record action frames,
RNG stream state, content generation, semantic events, and checkpoints. Replay
the same-build run and compare state/event oracles before comparing pixels
(`VER-RUN-001–003`, `VER-REPLAY-001–005`, `VER-OBS-001–002`). Add a visual
capture for camera framing, tile seams, UI, and animation sequence
(`RENDER-CAPTURE-001`, `RENDER-HEADLESS-001`, `VER-VIS-001–003`). Stress
procedural generation, burst spawns, streaming room transitions, and save/load;
report performance with the preregistered 2D/load lanes (`PERF-01–06`), not an
unqualified frame-rate claim.

## 3D third-person action game

### Authoring and runtime slice

Author a world/scene with terrain or modular environments, collision meshes,
lights, cameras, navigation, skeletal characters, rigs, clips, blend/state
graphs, materials, shaders, VFX, dialogue/audio, and interaction volumes.
Import meshes, textures, animations, and audio through target-profile recipes;
retain source-to-product provenance and dependency closure. A character prefab
separates authored skeleton/clip identity from runtime pose and physics handles.

At runtime, input drives a camera-relative locomotion and action state machine;
animation samples the authoritative state, physics owns body simulation, and
render extraction consumes poses/transforms at the declared handoff. Networking
(if enabled) replicates semantic state and correction events, never raw ECS
layout. The representative service checks include `SVC-NET-001–002` in addition
to animation/audio/input/UI/script. Rendering and resource lifetime use
`RENDER-SNAP-001–002`, `RENDER-GRAPH-001–002`, `RENDER-LIFETIME-001`,
`RENDER-SHADER-001–002`, `RENDER-COORD-001`, and `RENDER-AA-001–002`.

### Third-person validation loop

Use a pinned test arena: spawn player and target, traverse a ramp, rotate the
camera, blend locomotion/attack clips, collide, trigger a material/shader
variant, and exercise device-loss recovery where supported. Assert transform
ownership and contact/event phase, then capture an offscreen sequence with
camera, history, color space, and shader/content generations in its manifest.
Replay and checkpoint at early/mid/late ticks; classify portable versus
pinned-runtime versus backend-native snapshots (`PHYS-SNAPSHOT-001`,
`VER-REPLAY-002`, `VER-VIS-001`). Compare simulation and visual evidence as
separate claims. Measure CPU/GPU, memory, streaming, and input-to-present lanes
under a declared quality tier (`PERF-01–06`); a missing lane is incomplete.

## Shared GUI and agent collaboration

The runtime is authoritative. The agent JSON interface, CLI, and reactive
canvas GUI discover the same typed catalog, inspect authorized projections, and
submit the same canonical edits. A useful daily loop is: inspect a bounded
snapshot; plan a symbolic batch; review the diff/diagnostics; commit at a safe
point; launch a test/capture job; inspect its artifact; then explicitly adopt a new content generation via the named session/world reload/reset or supported migration operation. GUI feedback is a projection of backend revisions, not
a second source of truth. Use `AG-READ-001–004`, `AG-EDIT-001–005`,
`AG-JOB-001–002`, `AG-DEBUG-001`, `AG-DIAG-001–002`, and `SES-READ-003`,
`SES-EVENT-004`, `SES-CURSOR-021`, `SES-REDACT-022` for this loop.

The GUI adds observable presentation checks while reusing those semantic
oracles: command-bar parity (`GUI-CMD-001–003`), first-launch/accessibility and
mode parity (`GUI-UX-001–008`), layout/window recovery (`GUI-LAYOUT-001–013`),
and event projection/reconnect/history (`GUI-EVENT-001–014`). Human and agent
clients must converge after stale edits, reconnect, cursor expiry, or permission
changes; neither client may silently retry or reveal unauthorized state.

## Release, updates, and live maintenance

1. Freeze a project snapshot and content generation; validate all source hashes,
   recipes, dependencies, engine revision, target profile, build configuration,
   toolchain, and importer/codec digests. Export from that immutable tuple
   (`EXPORT-001`, `EXPORT-005`).
2. Build in a fresh staging tree, validate manifest closure and hashes, sign or
   package as the target requires, and atomically publish. A precommit failed/cancelled build leaves the previous artifact intact; loss after publication reconciles the committed identity (`EXPORT-002`, `EXPORT-006`).
3. Build twice and compare normalized package entries, then run target
   qualification: capability negotiation, headless launch, device/lifecycle
   recovery, install/update/rollback/uninstall (`EXPORT-003–004`, `QUAL-01–09`).
   Retain symbols, manifests, diagnostics, licenses, and provenance separately
   from the distributable.
4. Ship platform-specific profiles (desktop, web, mobile, server, or console
   as actually qualified). State the exact OS/device/driver, adapter, build,
   and fixture scope; do not infer portability from one adapter or an absent
   comparison.
5. For a patch or content update, create a new immutable generation/package,
   preserve the prior valid artifact for rollback, and verify install/update
   behavior and user-data policy. Exact replays pin their original generation; gameplay saves declare content references and migration compatibility, and fail closed when required products or supported migrations are unavailable. Remote
   content, signing, delta patching, telemetry, and compatibility windows are
   product choices still requiring approval.

## Gaps and approval gates

The workflows expose, but do not resolve, the open choices: first target/device
and budgets; Blood ABI/compiler and build backend; identity and collaboration
policy; scheduler phase topology and native trust/unload; physics units and
adapter tolerances; renderer/shader/backend selection; save/replay/content
compatibility windows; signing, remote-content trust, patching, and retention.
Run the Blood probes `B-01–08` before treating any implementation or target
claim as supported. Register fixture manifests, thresholds, capabilities,
inputs, and artifact-retention rules before execution. A required missing
capability, baseline, threshold, or input is `incomplete` (or the declared
negative-test rejection), never an implicit pass. See the [audit verdict](audit-verdict.md),
[contract inventory](contract-audit.md), [agent contract map](tooling/agent-contract-map.md),
and [canvas contract map](tooling/canvas-contract-map.md) for the complete
205-ID trace and canonical ownership.

## Representative profile fixtures (proposed registrations)

These are fixture specifications to preregister after engine contracts and Blood evidence exist, not additional IDs or an approved feature cut. Each fixture must freeze actual source/content hashes, target mode, deterministic seed/clock, tolerances, capability list, package/profile and expected events before execution.

| Fixture ID | Required observable trace |
| --- | --- |
| game-2d-room-v1 | Empty project → valid and invalid build → import pinned atlas/tile/audio/UI assets → run seeded room generator twice on same pinned build and compare room topology/persistent progression keys → input movement, pickup, room exit and next-room generation, save checkpoint/progression → offscreen capture where required → package/install/load. The fixed fixture records the exact room seed, input frames, expected item/progression count, room identities and generation; unsupported required room streaming or generator behavior blocks that fixture rather than qualifying the full game. Reuse E2E-CODE/ASSET, E2E-RUN-001/004/005, VER-REPLAY, CONTENT and E2E-PROD-001. |
| game-3d-arena-v1 | Empty project → compile and import prefab/rig/clip/material/collision asset variants → fixed action trace moving through a ramp and triggering a specified animation scene interaction → verify transform owner, contacts, pose and recorded event fan-out → camera sequence and visual comparison → package/install/load and update. Use non-networked base and separately declared networked correction lane; compare the relevant E2E-RUN/PHYS/RENDER/VER oracles, not identical device pixels across profiles. |
| game-shared-authoring-v1 | One project and two authenticated clients; author a scene, reconcile a source edit, compile candidate, explicit activation, concurrent asset reimport and stale preview/export. Reuse AG/SES/GUI checks and E2E-CODE/ASSET/UI to validate backend-owned state and rendering without GUI gate. |

Navigation, inventory/combat rules and world generation are initially game code; reusable engine navigation, editor authoring and streaming features require explicit requirements and service-specific acceptance when selected. No fixture claims those capabilities by implication. A passing vertical slice demonstrates the declared workload, not a complete shipped game or all genre coverage.

## Product capabilities surfaced by the traces

The examples intentionally exercise more than a renderer and ECS. Some game-facing capabilities still lack a dedicated contract definition: gameplay save/progression and release migration policy; navigation/pathfinding and AI behavior authoring; procedural world and tile/terrain editing; text/localization/accessibility across player-facing platforms; character controllers, streaming and lifecycle; game-specific networking/session hosting; and game release/update diagnostics. Treat these as requirement questions under the existing engine boundary and reference genres. They are not assumptions that one engine library supplies them. A minimal vertical slice can use game-authored systems and explicit simpler adapters; the long-term feature scope is not narrowed by that sequencing.

**Save versus replay.** A player's save is a versioned semantic game-owned document with persistent IDs and declared content references; it is not necessarily a pinned full-runtime checkpoint or a replay log. A release may declare that a save from an earlier supported version is migrated to a new compatible generation, with an explicit migration and backup policy. Exact replay still pins the original build, content and dependencies. Unsupported or missing migration must report an actionable error without destroying the original save.

| ID | New cross-release integration assertion |
| --- | --- |
| E2E-PROD-001 | In each declared reference release profile, create a save in version A, preserve it through install/update to B, load via the declared supported migration and compare expected progression/persistent references; inject a failed migration/interrupted update and verify original save and last-good installation remain recoverable. Missing profile or declared support is incomplete, or explicitly unsupported without claiming compatibility. Reuse CONTENT-011/015/021, QUAL-09 and VER-REPLAY-002 for their distinct semantic oracles; do not compare live handles or silently rewrite exact replay. |

For commercial release review, separately define package licensing/notices, signing entitlements and update trust, user-data retention, localization/accessibility expectations, crash-report opt-in and diagnostic symbol retention. These are product requirements/qualification evidence, not a mandate for one storefront or online service.
