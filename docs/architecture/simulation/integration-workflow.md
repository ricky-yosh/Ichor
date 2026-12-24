# Cross-domain simulation integration workflow

**Proposed workflow.** These cases extend the
[historical baseline](../end-to-end-audit.md) by checking handoffs between
services. The [matrix](../../../PROGRESS/matrix.md) assigns simulation cases
to M5 and the GUI observer case to M6. See [implementation and gaps](../../../PROGRESS/implementation.md#cap-run-flow)
and [actual runs](../../../PROGRESS/work.md) for the current subset.

## What the existing checks do not prove

Individual service checks cover narrower boundaries. For example,
`PHYS-TRANSFORM-001` checks physics handoff metadata. To establish the
cross-service result, also check that animation, rendering, audio and
replication consume that same transform in the declared phase. Test
replay and presentation separately.

| Boundary | Existing owner checks to reuse | Additional integration check |
| --- | --- | --- |
| Input assignment through gameplay and simulation | Input contract, `SVC-INPUT-001`, `VER-REPLAY-*`, `EXE-TIME-*` | One frame-stamped action is assigned once, consumed by gameplay/physics, and appears with the same tick/phase provenance in observations, replication and presentation. Pause, focus loss, late input and explicit step must not create a second edge. |
| Physics/animation/render authority | `PHYS-TRANSFORM-001`, `SVC-ANIM-002`, render snapshot contracts | A kinematic animation-to-physics handoff and a simulated pose-to-render handoff have exactly one transform writer per phase; interpolation metadata, correction reset and root-motion events agree across all consumers. |
| Network correction and side effects | `SVC-NET-002`, `VER-REPLAY-*`, physics snapshot and audio offline checks | A duplicate/lost/reordered packet causes the declared correction/rewind, replays only rewindable systems, and does not duplicate committed external intents within the declared rollback boundary. Each replayable intent carries stable causal ID, owner, tick and phase; the owner must declare a commit/defer point, deduplication scope and retention or explicitly mark the effect outside supported rollback. Network transport retransmissions are not duplicate gameplay commands; physical/audio output cannot be undone. Test logical intent and receiver semantics rather than claiming exactly-once delivery to an external device. Local UI/presentation may regenerate; device output is observed through diagnostics, not asserted as exact-once. |
| Event-to-audio/UI boundary | `SVC-AUDIO-*`, `SVC-UI-001`, input and animation event contracts | A semantic gameplay/animation event is delivered once to audio and UI under focus/visibility changes; presentation-only replay can regenerate it while external effects retain an idempotency/provenance marker. |
| Composed music in play | [E2E-ASSET-003](../delivery/asset-workflow.md#editable-game-music), `SVC-AUDIO-002` | The gameplay event selects the exact revised piece heard in audition. |
| Content generation and live consumers | `CONTENT-009–018`, `ECS-ID-*`, render and animation asset checks | A generation adoption at a safe point is observed by newly acquired consumers; an in-flight consumer may retain an explicitly leased old immutable publication. No consumer may silently read an unleased or mixed generation. |
| Headless/tool parity | `VER-RUN-*`, `SES-*`, `AG-*`, `GUI-*` | The same scripted scenario through headless, CLI/RPC and GUI produces the same semantic state/events; GUI artifacts add observations but cannot mutate hidden state or alter tick assignment. |

## Canonical workflow

Every run uses one versioned manifest. It names the project/content
generations, world and session identities, target profile, service capability
set, fixed clock and tick phases, input assignment policy, network delivery
script, backend versions, seed, and expected event/error predicates. The
runner launches an isolated headless session and records a causal trace with
`(domain, target, revision, tick, phase, sequence)` on every cross-domain
observation. Each observation also carries `content_generation` and a
`generation_lease` (or `none`), plus an effect class: `simulation`,
`presentation`, `local_ui`, `external_intent`, or `device_output`. This makes
an intentionally retained old resource distinguishable from an accidental
mixed-generation read, and avoids claiming that device output has simulation
exact-once semantics.

1. Load and validate the manifest. Missing fixture, baseline or Blood
   evidence is [incomplete](../../../PROGRESS/evidence.md#what-a-status-means).
   For an unmet required capability, check the pre-tick rejection under
   [VER-RUN-003](../tooling/verification-design.md#testable-contract-ids).
   Correct rejection cannot qualify that capability.
2. Start the world with a known content generation and register only input, physics, animation, audio, network and UI adapters declared in the fixture profile; an unneeded service is explicitly disabled, not a missing required capability. Capture the initial
   semantic snapshot; no device or GUI is required for simulation-only lanes; device/capture/network lanes declare additional required capabilities.
3. Inject only timestamped/assigned input frames and the declared packet
   script at safe boundaries. Advance one fixed tick at a time. The runner
   records scheduler barriers, authority changes, semantic events, snapshots,
   side-effect intents and artifact provenance.
4. Trigger the scenario's correction, focus/device loss, content adoption or
   device reconnect. Assert the declared no-duplicate/no-stale/no-hidden-
   mutation predicates, then continue to a stable terminal tick. A correction
   may regenerate local UI/presentation state from the corrected trace; it
   must not be treated as an external effect replay.
5. Replay the recording on the authoritative backend via CLI. Compare
   canonical state and semantic events first. At M6 attach authorized GUI
   observers for `E2E-RUN-006`. They issue the same supported operations
   and never implement replay themselves. Compare offline audio, layouts
   and captures only for the declared profiles and tolerances.
6. Emit one bundle containing the manifest, capability profile, raw causal
   trace, first divergence, per-owner fixture results, and retrieved artifacts.
   A domain failure and a transport/presentation failure are linked to one
   observation, not counted as two independent passes.

## Missing end-to-end checks

These are the only new checks proposed by this page. They are integration
oracles, not replacements for the existing IDs; each must cite the owner
fixture IDs in its manifest.

| ID | Scenario and pass condition |
| --- | --- |
| `E2E-RUN-001` | **Input-to-simulation trace.** Test events just before and exactly at the [tick boundary](input.md#tick-assignment-and-replay), tied timestamps, focus loss, pause/step, time-scale changes and bounded catch-up. Compare assigned ticks and order to the policy, consume each frame once and compare gameplay, physics, observation and replay traces. Check [blocked movement](input.md#when-movement-is-blocked) in streaming profiles. Require no stuck action. Controlled late input must return the declared error without mutation. Test interactive late/drop policies and network input only in their declared lanes. Repeat the [failed tick](../runtime/step-recovery.md) with applicable profiles. Compare committed frames and effects, including after recovery. |
| `E2E-RUN-002` | **Animation/physics/presentation authority.** Run authored root motion into a kinematic body, hand off to simulated motion, then correct it. At M5 require one writer per phase, matching pose and event ticks, interpolation endpoints and a reset reason, with no duplicate root-motion event. Compare replicated poses only in the networked profile. At M6 check the renderer consumed that handoff under [RENDER-SNAP-002](../presentation/rendering-design.md#testable-contracts). |
| `E2E-RUN-003` | **Correction and external effects.** Deliver duplicate, lost and reordered packets around a rollback/correction. A profile that declares rollback support must converge under its declared replay subset and must not duplicate committed external intents within the declared rollback boundary. Each replayable intent carries stable causal ID, owner, tick and phase; the owner must declare a commit/defer point, deduplication scope and retention or explicitly mark the effect outside supported rollback. Network transport retransmissions are not duplicate gameplay commands; physical/audio output cannot be undone. Test logical intent and receiver semantics rather than claiming exactly-once delivery to an external device. Local UI/presentation may regenerate from the corrected trace. A profile without rollback is an explicit `unsupported` result (with the required diagnostic), never a passing conformance result. Audio device output is not an exact-once oracle; test idempotent audio intent/command identity and device-loss diagnostics, with exact sample comparison only in the pinned offline backend. |
| `E2E-RUN-004` | **Semantic event fan-out.** At M5 trigger one gameplay or animation event during a semantic player UI focus change. Require the same event ID once in offline audio intent and agent observations. Regenerating UI must never repeat the action. [Distinguish missing intent from missing output](audio.md#trace-a-missing-sound) in mixer profiles. In a separate device profile repeat during audio loss and reconnect under [SVC-AUDIO-001](../service-contracts.md). Report focus, reconnect and dropped or virtualized voices. Offline evidence cannot qualify device output. |
| `E2E-RUN-005` | **Generation adoption.** Publish a new content generation while the fixture’s declared active consumers are in flight (physics/animation/render/audio as applicable); register required/optional consumers and lease windows before execution. Use an explicit offline audio lane when audio intent is required without a device. New acquisitions use the new generation at the declared safe point; an in-flight consumer may continue using an explicitly leased old immutable publication until release. The trace must show lease identity and expiry, reject unleased access, and never silently combine fields from generations. A simultaneous switch across services is not required unless the profile explicitly declares that barrier. |
| `E2E-RUN-006` | **Client parity and recovery.** Observe one authoritative replay with the CLI and authorized GUI. Exercise typed controls, reconnect, resnapshot and revocation. Require convergence on permitted state, events and rejection codes. Layout and capture cannot affect simulation. In a separate development run check [live control permissions and clock parity](../tooling/agent-contract-map.md#control-fixtures-by-profile) under `SES-DEBUG-015` and `SES-CONVERGE-012`. For [matched preset trials](../../research/presets/replay.md) and [switches under load](../../research/presets/switches.md), check independent tick and event oracles even when both clients agree. Fail on changed outcomes or a [missing or leaked warning](../../research/presets/warnings.md). |
| `E2E-RUN-007` | **Music in play.** Accept the [trial ending](../tooling/song-and-level.md) and publish. Trigger level completion once either side of adoption. Keep the first voice on its lease. For the second require the revised theme. Compare the product revision, phrase timing and dry output with a fresh audition of that published product under a pinned offline profile (SVC-AUDIO-002). Require the unchanged opening and new ending. Reject the old ending for the second trigger. A null trace cannot qualify the signal or device. |

The checks remain unimplemented until the owner fixtures have manifests and a
runner. Do not infer pass from a successful single-domain check or from a
design review.

## Primary-source comparison and integration implications

| Area | Established precedent | Emerging/specialized precedent | Boundary implication |
| --- | --- | --- | --- |
| Input | [SDL 3.2 events header](../../research/architecture-evidence.md#cross-subsystem-evidence-retrieved-for-the-audit) records nanosecond timestamps and device removal; Godot's serializable `InputMap` is documented in [input research](../../research/subsystems/devices/input.md#reference-architectures-and-candidates). | Browser/device providers and platform remapping services | Keep provider events separate from Ichor action frames; test assignment and focus/disconnect semantics at the simulation boundary. Timestamps alone do not define tick assignment. |
| Networking | [Godot 4.3 high-level multiplayer](../../research/architecture-evidence.md#cross-subsystem-evidence-retrieved-for-the-audit) distinguishes high/low-level APIs and target-dependent transport. | Lightyear prediction/interpolation, GGRS rollback, WebTransport datagrams (evaluation leads in [networking research](../../research/subsystems/simulation/networking.md#reusable-prior-art)) | Authority, schema and delivery policy belong above transport; rollback remains opt-in and must account for non-rewindable side effects. |
| Physics | [Jolt 5.2 architecture](../../research/architecture-evidence.md#architecture-design-evidence-register) records body lifecycle and synchronization boundaries; comparative capability evidence for Rapier/Box2D is in [physics research](../../research/subsystems/simulation/physics.md#candidate-evidence). | NeDO/tinyNeDO neural/GPU deformables | Use engine identity, phase and snapshot contracts across unlike solvers; do not treat backend determinism as whole-game determinism. |
| Animation | [Godot 4.3 AnimationTree](../../research/architecture-evidence.md#cross-subsystem-evidence-retrieved-for-the-audit) supports reusable clips separated from playback graphs; [glTF 2.0 evidence](../../research/architecture-evidence.md#architecture-design-evidence-register) is interchange only. | Procedural, GPU and learned/custom nodes | Interchange is not playback semantics; publish scheduled pose/events and explicit physics/root-motion authority. |
| Audio | [SDL 3.2 audio header](../../research/architecture-evidence.md#cross-subsystem-evidence-retrieved-for-the-audit) shows device-driven mixing and device migration distinct from fixed simulation time; miniaudio/CPAL/Kira are evaluation leads in [audio research](../../research/subsystems/devices/audio.md#reference-architectures-and-reusable-implementations). | Kira automation and FMOD/Wwise authoring workflows | Keep real-time callback isolated; use null/offline audio for E2E causality and distinguish intent from device output. |
| UI | [Godot 4.3 UI navigation](../../research/architecture-evidence.md#cross-subsystem-evidence-retrieved-for-the-audit) records focus/neighbors/hidden-element behavior; Slate, ImGui, Taffy and AccessKit remain comparison leads in [UI research](../../research/subsystems/presentation/ui.md#prior-art-and-design-implications). | AccessKit accessibility bridge and hybrid authored/tool UI | UI is a client of authoritative state; semantic actions/focus must be testable without pixels and must obey input consumption. |

Additional retrieved excerpts for Lightyear, GGRS, ozz-animation and miniaudio are recorded with file blob identities in the [integration evidence register](../../research/architecture-evidence.md#end-to-end-integration-evidence). These sources establish useful patterns, not Ichor compatibility or Blood
support. Candidate library selection remains behind the adapter contracts.

## Blood experiments: now versus defer

Use the [Blood probes](../../research/blood-experiment-plan.md) for the
mechanisms required by each profile. Record results separately from
Ichor integration runs.

| Probe | Run now when a toolchain is available | Defer until target/profile evidence exists |
| --- | --- | --- |
| B-01, B-07 | Build and package a minimal project. Check headless commands, clocks and files. Exercise windows, audio devices and sockets separately where claimed. | Claims for web/mobile/console or a portable device matrix. |
| B-02, B-03 | Layout/ownership and one foreign callback/allocator teardown path; these gate adapter and asset lifetime experiments. | Backend choice, ABI stability and per-tick FFI calls. |
| B-04 | Thread/task affinity, cancellation, synchronization and visibility probes; exercise the audio callback boundary and scheduler handoff. | Parallel solver, audio-thread guarantees and lock-free performance claims. |
| B-05, B-06 | Stable schema descriptors/migration and module registration/unwind probes; use them to validate manifest/catalog assumptions. | Reflection/codegen promises, hot reload and third-party plugin ABI. |
| B-08 | Timer/numeric/reproducibility probe and a tiny fixed-tick replay trace; establish what “same build” means. | Cross-platform determinism, rollback guarantees and performance budgets. |

Start with [M5 serial headless replay](../../../PROGRESS/milestones.md#dependency-dag).
Qualify parallel execution, rendering, native audio and networking separately.
Keep [missing evidence and unsupported capabilities](../../../PROGRESS/evidence.md#optional-and-unsupported-capability)
distinct.

## Open decisions before implementation

- Which networking profile is the first required one: authoritative snapshot,
  peer-hosted, or rollback, and which side effects are rewindable?
- What exact transform/root-motion authority is required for animation,
  physics and rendering in each phase?
- Which audio events are committed external effects versus replayable intent?
- What content-generation adoption point is shared by world, render, animation
  and audio consumers?
- Which semantic UI actions consume input, and how are focus/device-loss
  transitions represented in the replay trace?
