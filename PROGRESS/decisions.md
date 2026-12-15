# Decision and evidence status

**Tracking view, not a second decision record.** This page records the current
status of choices and evidence gates. The linked canonical documents remain the
source of truth; do not infer approval from a design proposal, contract ID, or
probe name. This is the initial review snapshot from 1d82dd3. Current approvals remain in the canonical index, not an independently maintained status list.

## Approved decisions

These are the project choices recorded in [`docs/decisions-made/README.md`](../docs/decisions-made/README.md):

| Decision | Canonical record | Scope of approval |
| --- | --- | --- |
| Blood is the intended implementation language | [Project direction](../README.md) · [decision index](../docs/decisions-made/README.md) | Project direction; no Blood compiler, ABI, target, or runtime behavior is thereby established. |
| General-purpose 2D and 3D engine with reference games | [`game-targets.md`](../docs/decisions-made/game-targets.md) | Product scope; does not select a platform, workload, or dependency. |
| One JSON-RPC interface for CLI, debug CLI, and GUI | [`engine-control.md`](../docs/decisions-made/engine-control.md) | Control boundary and framing; Ichor revisions, transactions, sessions, and capabilities remain defined by the linked contracts. |
| Game code targets Ichor’s physics API | [`physics-backends.md`](../docs/decisions-made/physics-backends.md) | Swappable physics boundary; concrete backend, conventions, tolerances, and required capability profile remain open. |

The [earlier audit](../docs/architecture/audit-verdict.md) reviewed these
directions. The separate [development and CI testing policy](../AGENTS.md)
routes the [M3 Tear pilot](../docs/architecture/tooling/tear-scene-edits.md)
without choosing an engine dependency.

## Pending decisions

The architecture queue is a review agenda, not approval: [`decision-queue.md`](../docs/architecture/decision-queue.md).

| Area | Status and next decision | Canonical scope/evidence |
| --- | --- | --- |
| Identity/ECS, execution, shared authoring | Pending review | [`decision-queue.md` P0.1–P0.3](../docs/architecture/decision-queue.md); identity, phase/barrier, and session choices require their cited contract traces and open-question resolutions. |
| Code/build lifecycle, content/publication | Pending review | [`decision-queue.md` P0.4–P0.5](../docs/architecture/decision-queue.md); implementation claims wait for the relevant Blood gates and pinned publication/content evidence. |
| Frontend/canvas, verification, rendering | Pending review | [`decision-queue.md` P1.1–P1.3](../docs/architecture/decision-queue.md); P1.2a headless replay evidence at M5; P1.2b visual capture at M6 for presentation profiles. Qualify native/remote profiles separately. |
| Targets/performance and runtime integration | Pending review | [`decision-queue.md` P1.4–P1.5](../docs/architecture/decision-queue.md); P1.4a approves target, workload and thresholds before M7; P1.4b reviews the resulting evidence before M8. Service capability profiles are not selected. |
| Local app recording and retention | Open for support profiles | [D-LOCAL-DIAGNOSTICS](../docs/architecture/tooling/copy-diagnostics.md#recording-policy) |
| Backend/library/dependency choices | Deferred | Compare candidates only after required capability coverage, fixtures, and Blood evidence are approved; see [`qualification-design.md`](../docs/architecture/delivery/qualification-design.md). |
| Asset/update/save policy and optional richer profiles | Design may proceed; implementation deferred | [`decision-queue.md` parallel decisions](../docs/architecture/decision-queue.md) and the linked delivery workflows. |
| Sound authoring and audition | Open for profiles that include it | [D-SOUND-DESIGN](sound-design.md#open-decisions) |

The review baseline is therefore “approved product direction and boundaries,
pending implementation architecture and platform qualification,” not an
implementation-ready dependency or target commitment. The audit's remaining
review questions and evidence gates are summarized in
[`audit-verdict.md`](../docs/architecture/audit-verdict.md).

## Blood qualification gates

No B-gate has a recorded compiler/runtime experiment in this repository. All
eight are **deferred / incomplete**, not pass or unsupported. The canonical
probe definitions and result schema are [`blood.md`](../docs/research/blood.md);
the detailed fixtures and fallbacks are [`blood-experiment-plan.md`](../docs/research/blood-experiment-plan.md).

| Gate | Qualification area | Current status | Unblocks |
| --- | --- | --- | --- |
| B-01 | Toolchain/project | Deferred/incomplete — toolchain unavailable | Target Q1 and build metadata |
| B-02 | Layout/ownership | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | ECS storage and resource ownership |
| B-03 | FFI/linking | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Native backend adapter evaluation |
| B-04 | Concurrency | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Scheduler and audio/device policies |
| B-05 | Schemas/persistence | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Asset/scene schema and typed discovery |
| B-06 | Module lifecycle | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Plugin model and reload strategy |
| B-07 | Platform/devices | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Platform Q2 and initial service adapters |
| B-08 | Profiling/numeric behavior | Deferred/incomplete — prepare now; real probe requires B-01/toolchain | Performance, determinism, and replay tiers |

### Evidence gate

A gate result can be published only with the available prerequisites and evidence. A missing toolchain or unrun probe is incomplete, not a fabricated run. For actual attempts, record a
pinned compiler/runtime version, target/device, flags, prerequisites, expected
and observed behavior, reproducible command, environment fingerprint, and
retained logs/artifacts. `unsupported` qualifies only an explicitly narrowed
profile with an approved fallback; `incomplete` never qualifies a dependent
claim. Until then, implementation and performance claims remain unqualified.

### Now vs deferred

**Now:** resolve conceptual choices through the queue, keep contract fixtures
and fallback policies explicit, and select the first Blood candidate/target so
B-01 can be run. **Deferred:** library/backend selection, hot reload or native
unload promises, numerical/performance budgets, and remote/device claims until
their prerequisites and evidence gates pass. See the platform qualification
ladder for dependency ordering: [`qualification-design.md`](../docs/architecture/delivery/qualification-design.md).
