# End-to-end architecture readiness audit

[Current alignment findings](../../PROGRESS/alignment.md) · [Current inventory](../../PROGRESS/coverage.md)

**Proposal / review report, not approval.** Baseline `1733597` contains 205 unique planned contracts: 144 engine and subsystem, 23 agent-interface, and 38 reactive-canvas. These are not implemented or measured. The approved [decisions](../decisions-made/README.md) and full 2D/3D general-purpose Blood engine vision remain unchanged.

## Review the integration, not another engine

The previous audits defined individual boundaries in depth. The new pass walks complete products from empty project through source and content development, simulation, testing, package and update. It evaluates missing *handoffs*, not another library selection exercise.

- [Representative game-development workflows](game-development-workflows.md)
- [Code-first development and build handoffs](runtime/code-workflow.md)
- [Asset generation and production handoffs](delivery/asset-workflow.md)
- [Runtime service integration](simulation/integration-workflow.md)
- [Thin frontend and native viewport](tooling/frontend-integration.md)
- [Blood evidence experiments and success criteria](../research/blood-experiment-plan.md)

## Audit of the 205 baseline contracts

Every baseline definition is preserved and its fixture ownership remains in the linked audits. The following counts are a verified inventory by family, not a tally of passing tests. All families are routed through the representative game workflows and/or an independently scoped fixture where the requirement is not needed by either sample game.

| Baseline family | Count | End-to-end audit disposition |
| --- | ---: | --- |
| ECS | 18 | Reuse lifetime, placement, type, barrier and query oracles; trace source/schema version through scene/load and game behavior. |
| EXE | 18 | Reuse scheduler, deterministic time, plugin/adapter lifecycle and quiescence; trace build/module activation and runtime service handoffs. |
| SES | 22 | Reuse target/observation revisions, durable transaction outcomes, undo and event projections; trace source/build/content and GUI attachment independently of edit authority. |
| CONTENT | 23 | Reuse immutable generations, source closure, import/migration and failed publication; trace generation, optimization and package/runtime loading. |
| RENDER | 12 | Reuse graph, shader/capture, history/fence and modes; trace backend-owned rendering into native GUI viewport or headless/offscreen outputs. |
| VER | 15 | Reuse deterministic inputs, snapshots, replay and artifact oracles; trace complete gameplay and source/content versions. |
| PHYS | 6 | Reuse adapter capability, query/event/handle/transform and restore tests; no premature solver choice. |
| SVC | 9 | Reuse input, network, audio, animation, UI and script contract tests; trace ownership and asynchronous presentation across services. |
| QUAL | 9 | Reuse device/toolchain/build/lifecycle and release profile ladder; no unsupported lane counts as qualification. |
| PERF | 6 | Reuse preregistered profile, fixture, thresholds and compatible baseline; whole-game sample paths add candidate workloads, not new performance semantics. |
| EXPORT | 6 | Reuse pinned input closure, atomic publication, reproducibility and stale/failed artefact tests; trace package installation/update across release profile. |
| AG | 23 | Reuse discovery, selected reads, batch, diagnostics, job and UX benchmark checks; validate full code + asset workflow, not an alternate API. |
| GUI | 38 | Reuse command bar, layout, projection, focus/authorization and motion budget checks; native viewport integration is an independent boundary, not GUI-owned engine rendering. |
| **Total** | **205** | See [engine inventory](contract-audit.md), [agent map](tooling/agent-contract-map.md), [canvas map](tooling/canvas-contract-map.md) for every ID, exact assertion and owner. |

Before adding any new test, compare its oracle to the existing owner. A combined workflow can cite multiple existing IDs without giving itself a duplicate ID. A new ID is justified only for a previously unspecified observable integration boundary. All added criteria are future acceptance tests requiring fixture manifests as in the [contract audit](contract-audit.md), not executable engine tests.

## Residual integration gaps and new contract routing

This review added 18 cross-layer assertions to 205 baseline IDs, bringing
the inventory at `1d82dd3` to 223. Existing exact-event and last-window GUI
checks kept their owners. See the [current matrix](../../PROGRESS/matrix.md)
for later additions. All of these checks still need executable fixtures.

| New IDs | Gap and scope | Owner and proof |
| --- | --- | --- |
| E2E-CODE-001–005 | Source adoption, candidate vs active catalog/build, restart vs optional hot reload, exact-build debugging, code/package closure | [Code workflow](runtime/code-workflow.md#residual-end-to-end-contracts); reuse SES/AG/EXE/EXPORT/QUAL. |
| E2E-ASSET-001–002 | Immutable generated/adopted source through optimized product and package, concurrent edit/import/export failure | [Asset workflow](delivery/asset-workflow.md#added-end-to-end-assertions); reuse CONTENT/EXPORT/AG-JOB. |
| E2E-RUN-001–006 | Assigned actions, transform ownership, rollback intent boundary, event fan-out, generation leases, client observation of authoritative replay | [Runtime integration](simulation/integration-workflow.md#missing-end-to-end-checks); reuse SVC/EXE/PHYS/VER/GUI. |
| E2E-UI-001–004 | Backend semantic presentation descriptor/native rendering handoff, optional authenticated remote control, frame/capture provenance, native multi-window surface lease/recovery | [Frontend integration](tooling/frontend-integration.md#contract-routing-and-end-to-end-ui-checks); reuse SES/RENDER/GUI/AG. |
| E2E-PROD-001 | Cross-release gameplay save/progression migration and failed-update recovery distinct from replay checkpoints | [Game workflow](game-development-workflows.md#product-capabilities-surfaced-by-the-traces); reuse CONTENT/QUAL/VER. |

The design still needs requirements review for navigation/AI, game-specific procedural world editing, streaming, localization/accessibility platform mappings, character movement and hosting, and release service policies. These are open product/engine responsibilities, not dropped scope or selected dependencies. [Reference fixtures](game-development-workflows.md#representative-profile-fixtures-proposed-registrations) make a passing vertical slice narrower than a full general-purpose claim.

## Independent review evidence

Five parallel Luna agents examined code, assets, services, frontend and game workflows against the audited architecture. Independent reviewers challenged concrete gaps: missing debugger/trust probes; release update commit semantics; candidate/active catalog and lost reload responses; controlled late-input policy; optional network/rollback mode and external-effect intent identity; generation leases; native OS window versus renderer ownership; backend semantic versus local host descriptors; nonportable source blob links; duplicate GUI checks; and fixture scope. The revised documents address those issues and keep unverified platform/language claims gated. Fresh follow-up reviewers checked revised boundaries and inventory, identifying remaining descriptor and remote transport probe coverage, native frame owner IDs, conditional network/audio lanes, stale counts and optional streaming. Those were resolved; none is execution evidence.

## Readiness gates

Use the [milestone graph](../../PROGRESS/milestones.md#dependency-dag)
for entry requirements. The following evidence supports each stage's exit.

| Stage | Reviewable now | Evidence for the declared scope |
| --- | --- | --- |
| Conceptual architecture | Identity/ownership, service boundaries, code/content version semantics, GUI as a projection, normal/debug authority, failure and freshness vocabulary | Ricky's decisions recorded independently; no implementation choices inferred |
| Language and platform mechanisms | Candidate target and proposed probe fixtures | B-01 for boot, then the applicable [mechanism probes](../research/blood-experiment-plan.md) on the selected target |
| Engine integration | Representative scenario and same-domain contracts | Headless CLI edits, [restart and load](runtime/code-workflow.md#development-reload-and-debugging), import/cook/load and fixed ticks. Qualify state-preserving reload separately. Add offscreen or native views for presentation profiles. Use [Q1–Q3](delivery/qualification-design.md#qualification-ladder) for target claims. |
| Product qualification | Release/update policy, budgets and fixture criteria | Reproducibility, save migration, install/update/uninstall, measured performance/device/driver, legal SDK/distribution/signing readiness, Q4 evidence |

**Readiness verdict:** sufficiently researched for staged conceptual design review, not for selecting dependencies, guaranteeing native graphics/OS features or starting implementation against an unverified language. No platform is currently qualified, and no contract has been executed. The [prioritized decision queue](decision-queue.md) is the next approval agenda.
