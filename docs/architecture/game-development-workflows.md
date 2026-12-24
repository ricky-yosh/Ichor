# Game development workflows

These workflows use the [two reference genres](../decisions-made/game-targets.md)
to review the proposed engine. Both use the same project model, engine
services, headless runner and export path. Start with the [regular CLI](tooling/agent-contract-map.md#first-headless-edit).
Repeat with the editor at M6 for profiles that include it.

The [end-to-end audit](end-to-end-audit.md) records the historical baseline.
Use the [generated matrix](../../PROGRESS/matrix.md) for current owners.
Qualify each workflow only against registered, passing fixtures for all
required checks in its profile.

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
   IDs rather than paths or process-local handles. [Point & Tell](tooling/point-and-tell.md)
   can identify the target. Review a read-only plan or [play a proposal](tooling/playable-previews.md)
   before committing. Authorized direct edits need no GUI review.
   Malformed, stale or unauthorized edits have no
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

## Authoring journeys

Run these variants on disposable copies of the [reference projects](#representative-profile-fixtures-proposed-registrations).
Start with [two writers and a restart](tooling/authoring/README.md#two-writers-and-a-restart).
Pin the original project, build, inputs, product hashes and gameplay
observations as controls. Preserve the original fixtures for comparison.

- **Room encounter.** Bind the [shore crab](tooling/authoring/sprite.md#sprite-shore-crab-v1)
  to two actors. Edit frame 3, close the project and recover the layered
  source. Publish the clip and atlas together. At tick 5 compare the old
  and adopted pixels while the second actor stays paused. Collect the key
  and exit the room. Require the same pickup, exit tick and progression
  as the control. Replay the original run with its original hashes.
- **Landing at dawn.** [Sculpt the landing](tooling/authoring/terrain.md#test-terrain-seam-v1)
  across four tiles. Give one boat a [unique rail](tooling/authoring/mesh.md#topology-and-paint-checks).
  At M6 leave an extrusion unfinished, return to Scene, then resume and
  commit it under [S05](tooling/authoring/mesh.md#scene-to-mesh-and-back).
  Pack the new UVs and [paint](tooling/authoring/texture.md#what-the-brush-touches)
  wall AB. Require white on AB, black on BC and no change to the other boat.
  Frame the rail in [shot B](tooling/authoring/cinematics.md#dawn-arrival).
  Walk the seam and trigger arrival once. Check support, the rail hit at
  local Y = 1.08 m, the selected camera at tick 240, the painted material,
  the Foley offset and return of control at 600. The terrain edit changes
  support. The later visual edits must preserve that traversal.

At M4 exercise each save through the regular CLI and typed RPC. Race a
published mesh change against a pending paint plan. Reject the stale
stroke, remap on a copy and review again. Fail a dependency cook and
refuse current export. After repair compare the clean and incremental
products. At M5 check the old world and explicit adoption separately.
Repeat in Rune at M6, comparing [running screenshots and actions](../../PROGRESS/evidence.md#ui-acceptance)
with the same observations. At M7 install the repaired package on a clean
target without the project or editor. Repeat the applicable game checks
and verify notices. Carry unsupported cases and missing evidence to M8.

## 2D room-based roguelike

### Authoring and runtime slice

Author a canonical room/biome document containing tile layers, collision and
navigation metadata, spawn tables, doors, pickups, traps, and a persistent room
seed. Import sprites, atlases, tiles, fonts, recordings and effects as
typed assets. [Compose the level theme](tooling/music-authoring.md)
and bind its chosen revision to level completion.
Keep gameplay data (enemy definitions, loot tables, upgrades,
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

## 3D third-person shooter

### Authoring and runtime slice

Author a world/scene with terrain or modular environments, collision meshes,
lights, cameras, navigation, skeletal characters, rigs, clips, blend/state
graphs, materials, shaders, VFX, dialogue/audio, and interaction volumes.
Import meshes, textures, animations, and audio through target-profile recipes;
retain source-to-product provenance and dependency closure. A character prefab
separates authored skeleton/clip identity from runtime pose and physics handles.

In the conventional fixture, input drives a camera-relative locomotion and
action state machine. Animation samples the authoritative state, physics
owns body simulation and
render extraction consumes poses/transforms at the declared handoff. Networking
(if enabled) replicates semantic state and correction events, never raw ECS
layout. The representative service checks include `SVC-NET-001–002` in addition
to animation/audio/input/UI/script. Rendering and resource lifetime use
`RENDER-SNAP-001–002`, `RENDER-GRAPH-001–002`, `RENDER-LIFETIME-001`,
`RENDER-SHADER-001–002`, `RENDER-COORD-001`, and `RENDER-AA-001–002`.

### Third-person validation loop

In the proposed arena, spawn a player and target, traverse a ramp and
turn around the [pillar](../open-questions/scope/first-game.md). At M5
fire once with the pillar in the way and once after clearing it. Pin
the two shot ticks, aim rays and collision filters. Expect a pillar hit,
then a target hit and exactly one damage event. Require the same events
at the same ticks on [same-build replay](tooling/verification-design.md#testable-contract-ids)
(`VER-REPLAY-001`). Reuse [filtered queries](simulation/physics.md#fixture-profile-contracts)
and [input and event timing](simulation/integration-workflow.md#missing-end-to-end-checks).
The game defines damage. Check pose ownership through the locomotion and
attack blend. At M6 trigger a material variant, exercise device loss
where supported and capture an offscreen sequence with
camera, history, color space, and shader/content generations in its manifest.
Replay and checkpoint at early/mid/late ticks; classify portable versus
pinned-runtime versus backend-native snapshots (`PHYS-SNAPSHOT-001`,
`VER-REPLAY-002`, `VER-VIS-001`). Compare simulation and visual evidence as
separate claims. Measure CPU/GPU, memory, streaming, and input-to-present lanes
under a declared quality tier (`PERF-01–06`); a missing lane is incomplete.

In the optional [Character Control comparison](simulation/physics.md#character-control),
keep the authored motion for learned balance corrections. Require fully
learned motion and recovery to work without runtime locomotion clips.
Test [per-character selection and fallback](../research/physics/locomotion/checks.md)
before qualifying either option.

## Shared GUI and agent collaboration

The runtime is authoritative. The CLI and later canvas GUI use the same
[JSON-RPC catalog](tooling/session-design.md#control-and-preview-data),
authorized projections and canonical edits. Start by inspecting a bounded
snapshot. Plan a symbolic batch, review the diff and diagnostics, then
commit at a safe point. Launch a test or capture job, inspect its artifact,
then explicitly adopt a new content generation via the named session or
world reload, reset or supported migration. GUI feedback reflects backend
revisions. Include [a corrected delegation](tooling/point-and-tell.md#floor-to-railing).
Use `AG-READ-001–004`, `AG-EDIT-001–006`,
`AG-JOB-001–002`, `AG-DEBUG-001`, `AG-DIAG-001–002`, and `SES-READ-003`,
`SES-EVENT-004`, `SES-CURSOR-021`, `SES-REDACT-022` for this loop.
[Inspect and reverse eligible work](tooling/session-design.md#reversing-an-agent-edit)
with `SES-UNDO-009` and `SES-REDO-010`.

For a [creator workflow](../../PROGRESS/creator-workflows.md), use the CLI
to pair a replay event with “use the shorter ending here.” Correct the
scope to this level's binding. Play the proposed switch between two
published versions of the theme. Discard it or accept just the binding.
Neither choice should add the trial's level completion to the player's
save. At M6 point at the same moment in the editor and repeat with
speech. Then [write a new ending](tooling/song-and-level.md). Track
the saved composition and event choice through a failed cook, explicit
publication and live adoption. Check composition under `GUI-UX-011`.

The GUI adds observable presentation checks while reusing those semantic
oracles: command-bar parity (`GUI-CMD-001–003`), first-launch/accessibility and
mode parity (`GUI-UX-001–008`), layout/window recovery and [zoom](tooling/canvas-contract-map.md#zoom-round-trip) (`GUI-LAYOUT-001–014`),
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
   Check [release closure](delivery/distribution.md#release-closure).
   Ship required license notices. Retain symbols, manifests, diagnostics and
   provenance separately from the distributable.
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
Use the [milestone graph](../../PROGRESS/milestones.md) and
[qualification ladder](delivery/qualification-design.md#qualification-ladder)
to identify required Blood probes for each claim. Register thresholds, inputs,
capabilities and artifact retention before execution. Apply the
[evidence rules](../../PROGRESS/evidence.md) to missing and unsupported cases.

## Representative profile fixtures (proposed registrations)

Draft the scenarios at M0. Before execution, register actual source/content
hashes, target mode, seed and clock policy, tolerances, capabilities, package,
profile and expected events. The fixture names add no contract IDs.

| Fixture ID | Required observable trace |
| --- | --- |
| game-2d-room-v1 | Empty project → valid and invalid build → import pinned atlas/tile/audio/UI assets → run seeded room generator twice on same pinned build and compare room topology/persistent progression keys → input movement, pickup, room exit and next-room generation, save checkpoint/progression → offscreen capture where required → package/install/load. The fixed fixture records the exact room seed, input frames, expected item/progression count, room identities and generation; unsupported required room streaming or generator behavior blocks that fixture rather than qualifying the full game. Reuse E2E-CODE/ASSET, E2E-RUN-001/004/005, VER-REPLAY, CONTENT and E2E-PROD-001. |
| game-3d-arena-v1 | Empty project → compile and import prefab, rig, clips, materials and collision assets → [ramp and two shots](#third-person-validation-loop) → verify transform owner, contacts, pose and event fan-out → camera sequence and visual comparison → package, install, load and update. Start offline. Test network correction separately under the selected E2E-RUN, PHYS, RENDER and VER profiles. |
| game-shared-authoring-v1 | Author a scene, reconcile source and [pair the build and content](delivery/release-trace.md#m4--build-together) through two authenticated clients. Race a reimport with activation and current preview/export. Check the active tuple and stale refusals headlessly, then add editor parity at M6. |

Navigation, inventory/combat rules and world generation are initially game code; reusable engine navigation, editor authoring and streaming features require explicit requirements and service-specific acceptance when selected. No fixture claims those capabilities by implication. A passing vertical slice demonstrates the declared workload, not a complete shipped game or all genre coverage.

## Product capabilities surfaced by the traces

The proposed migration check below covers progression across a supported
update. The compatibility window and backup policy still need a decision.
The [scope review](../../PROGRESS/scope-review.md) tracks broader gaps in
navigation and AI, procedural editing, localization and accessibility,
character control, hosting and release diagnostics. A game-owned first
implementation leaves those engine options open.

The [world streaming proposal](runtime/streaming/README.md) follows 2D
chunks and 3D cells through travel, eviction and return. Its
[three fixtures](../research/streaming/fixtures.md) keep gameplay
admission separate from the view's detail level.

**Save versus replay.** Keep the player's versioned game-owned data,
persistent IDs and declared content references distinct from exact replay
inputs and runtime checkpoints. For `D-SAVE-UPDATE` record each profile's
supported versions, mapping, backup and rollback rules, and any permitted
loss before qualification. An explicit exclusion cannot qualify an
update. Unsupported migration must preserve the original save and name
the next safe action.

| ID | New cross-release integration assertion |
| --- | --- |
| E2E-PROD-001 | Pin the supported A→B versions, progression values, persistent references and original save hash for each reference release profile. Update to B and check the migrated game values against the fixture. Separately interrupt the update and fail the migration. In each case recover the original save by hash and the last-good installation under the declared recovery policy. [Roll back and retry B](delivery/release-trace.md#m7-and-m8--update-without-losing-progress) without losing newer progress. A missing policy or untested migration cannot qualify compatibility. |

Keep the evidence separate. [CONTENT-011/015/021](delivery/content-design.md#agent-test-ids)
cover schema and product handling. [QUAL-09](delivery/qualification-design.md#future-contract-tests)
checks the installation lifecycle. [VER-REPLAY-002](tooling/verification-design.md#testable-contract-ids)
checks checkpoint compatibility. None establishes game progression after
migration. Compare persistent references without relying on live handles
or rewriting a pinned replay.

For commercial release review, separately define package licensing/notices, signing entitlements and update trust, user-data retention, localization/accessibility expectations, crash-report opt-in and diagnostic symbol retention. These are product requirements/qualification evidence, not a mandate for one storefront or online service.
