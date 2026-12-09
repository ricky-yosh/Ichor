# Capability and readiness matrix

**Generated baseline view from [capabilities.json](capabilities.json), not an editable status ledger.** All requirements below are planned; no qualified target profile or execution evidence exists. The primary milestone is the main integration/verification checkpoint, not a prerequisite for beginning work on the capability.

| Requirement | Capability | Contract owner / selector | Planned checks | Primary milestone | Status |
| --- | --- | --- | ---: | --- | --- |
| CAP-ECS | World/ECS, persistent and live identity | [Owner](../docs/architecture/runtime/ecs-design.md) · `ECS-*` | 18 | M2 | planned |
| CAP-EXEC | Scheduling, lifecycle, plugins and backend contracts | [Owner](../docs/architecture/runtime/execution-design.md) · `EXE-*` | 18 | M2 | planned |
| CAP-SESSION | Typed authority, transactions, permissions, undo and observation | [Owner](../docs/architecture/tooling/session-design.md) · `SES-*` | 22 | M3 | planned |
| CAP-CONTENT | Assets, generation, serialization, migration and reload | [Owner](../docs/architecture/delivery/content-design.md) · `CONTENT-*` | 23 | M4 | planned |
| CAP-RENDER | 2D/3D rendering, shader and temporal reconstruction | [Owner](../docs/architecture/presentation/rendering-design.md) · `RENDER-*` | 12 | M6 | planned |
| CAP-PHYS | Replaceable physics and query/event semantics | [Owner](../docs/architecture/simulation/physics.md) · `PHYS-*` | 6 | M5 | planned |
| CAP-INPUT | Input assignment and device/focus behavior | [Owner](../docs/architecture/service-contracts.md) · `SVC-INPUT-*` | 1 | M5 | planned |
| CAP-ANIM | Animation and transform authority | [Owner](../docs/architecture/service-contracts.md) · `SVC-ANIM-*` | 2 | M5 | planned |
| CAP-AUDIO | Audio/device and offline mixing | [Owner](../docs/architecture/service-contracts.md) · `SVC-AUDIO-*` | 2 | M5 | planned |
| CAP-NET | Networking/authority/correction | [Owner](../docs/architecture/service-contracts.md) · `SVC-NET-*` | 2 | M5 | planned |
| CAP-UI | Player-facing semantic UI/focus | [Owner](../docs/architecture/service-contracts.md) · `SVC-UI-*` | 1 | M5 | planned |
| CAP-SCRIPT | Game code and extension registration | [Owner](../docs/architecture/service-contracts.md) · `SVC-SCRIPT-*` | 1 | M5 | planned |
| CAP-VERIFY | Headless run, replay, snapshots and visual verification | [Owner](../docs/architecture/tooling/verification-design.md) · `VER-*` | 15 | M5 | planned |
| CAP-PERF | Performance measurement and regressions | [Owner](../docs/architecture/performance-design.md) · `PERF-*` | 6 | M7 | planned |
| CAP-QUAL | Target and device qualification | [Owner](../docs/architecture/delivery/qualification-design.md) · `QUAL-*` | 9 | M7 | planned |
| CAP-EXPORT | Package closure, publication and reproducibility | [Owner](../docs/architecture/delivery/distribution.md) · `EXPORT-*` | 6 | M7 | planned |
| CAP-AGENT-DISC | Agent command/schema discovery and selective reads | [Owner](../docs/architecture/tooling/agent-discovery.md) · `AG-*` | 8 | M3 | planned |
| CAP-AGENT-EDIT | Agent authoring and atomic batch workflow | [Owner](../docs/architecture/tooling/agent-authoring.md) · `AG-EDIT-*` | 5 | M3 | planned |
| CAP-DEBUG | Development debug CLI and diagnostics | [Owner](../docs/architecture/tooling/agent-debug.md) · `AG-*` | 3 | M3 | planned |
| CAP-JOBS | Job lifecycle and artifact retrieval | [Owner](../docs/architecture/tooling/agent-interface.md) · `AG-JOB-*` | 2 | M3 | planned |
| CAP-AGENT-UX | Agent token and task efficiency | [Owner](../docs/architecture/tooling/agent-ux.md) · `AG-UX-*` | 5 | M7 | planned |
| CAP-GUI-CMD | GUI command bar and action routing | [Owner](../docs/architecture/tooling/reactive-canvas.md) · `GUI-CMD-*` | 3 | M6 | planned |
| CAP-GUI-UX | Reactive canvas onboarding and accessibility | [Owner](../docs/architecture/tooling/canvas-experience.md) · `GUI-UX-*` | 8 | M6 | planned |
| CAP-GUI-LAYOUT | Independent layout and windows | [Owner](../docs/architecture/tooling/canvas-layout.md) · `GUI-LAYOUT-*` | 13 | M6 | planned |
| CAP-GUI-EVENT | Typed event projection, recovery and motion budgets | [Owner](../docs/architecture/tooling/canvas-events.md) · `GUI-EVENT-*` | 14 | M6 | planned |
| CAP-CODE-FLOW | Code-first project/build/reload/debug lifecycle | [Owner](../docs/architecture/runtime/code-workflow.md) · `E2E-CODE-*` | 5 | M4 | planned |
| CAP-ASSET-FLOW | Generation, optimized asset adoption and export pipeline | [Owner](../docs/architecture/delivery/asset-workflow.md) · `E2E-ASSET-*` | 2 | M4 | planned |
| CAP-RUN-FLOW | Cross-service runtime integration | [Owner](../docs/architecture/simulation/integration-workflow.md) · `E2E-RUN-*` | 6 | M5 | planned |
| CAP-FRONTEND | Thin frontend native viewport and optional remote control | [Owner](../docs/architecture/tooling/frontend-integration.md) · `E2E-UI-*` | 4 | M6 | planned |
| CAP-PRODUCT | Release update and gameplay save migration | [Owner](../docs/architecture/game-development-workflows.md) · `E2E-PROD-*` | 1 | M8 | planned |
| **Total** | **30 requirements** | Canonical owner definitions | **223** | — | **0 verified** |

Per-profile readiness will be derived from [evidence](evidence.md). Unmapped product scope remains explicitly open in the [workflow gaps](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces).
