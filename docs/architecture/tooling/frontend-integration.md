# Frontend integration boundary

**Status: proposed integration contract.** This document joins the existing
typed session, rendering, UI and event proposals to the [agreed personal
workspace model](../../decisions-made/editor-workspaces.md). The editor uses [Blood's native UI](../../decisions-made/native-storage-and-ui.md#editor).
Window, graphics and transport qualification remain separate.
For traceability, existing `SES-*`, `GUI-*`, `SVC-*`, `RENDER-*`, and
`VER-*` checks remain the owners of the individual invariants.

## Decision in one paragraph

The engine service owns project, session, world, job, content, capability, and
render-snapshot state. The frontend owns only a local projection of authorized
typed state, presentation policy, native window/layout state, and uncommitted
drafts. Both local and remote frontends use the same operation catalog,
snapshot/change-stream rules, revision and observation preconditions, and
idempotent mutation boundary. A viewport is a native presentation surface hosted by the frontend but rendered by the backend-owned render service from a pinned render snapshot; it is not a direct write path into the world. A
capture UI requests a typed capture job and displays its provenance/artifact;
it does not scrape the viewport or treat a screenshot as authoritative state.

## Boundary and ownership

```text
                 typed operations, snapshots, cursors, jobs
 local GUI  ───────────────────────────────────────────────┐
 remote GUI ───────────────────────────────────────────────┤
 CLI / debug CLI ──────────────────────────────────────────┤
                                                           ▼
                           engine service authority
                  project · session · world · content · jobs
                         revisions · observations · ACLs
                                                           │
                 authorized state/change projections       │
                                                           ▼
       frontend reducer → panel selectors → native surfaces
             │                    │                  │
       drafts/pending        layout/focus       viewport/capture
       intents (local)       (local profile)    (render snapshot)
```

| Concern | Authoritative owner | Frontend responsibility |
| --- | --- | --- |
| Project/session/world/content/job state | Engine service, scoped target and incarnation | Display an authorized projection and freshness marker. |
| Operation schemas, validation, permissions, retry semantics | Versioned typed catalog and backend | Discover and render forms; never infer missing operations or fields. |
| Transactions and observations | Independent backend streams and cursors | Reduce in order, recover by snapshot, and reconcile pending intents by transaction/idempotency binding. |
| Rendering state | Render service and immutable snapshot lease | Submit view/camera parameters through declared operations; consume frames and diagnostics. |
| Capture/export | Backend job and artifact service | Request, cancel, poll/subscribe, and show pinned provenance, stale status, and artifact retrieval. |
| Selection, camera, scroll, filter, focus, docking, windows | Local frontend view/profile reducer | Persist per principal/client profile; never advance an engine revision. |
| [Workspace graphics preset](../presentation/presets/inspection.md#workspace-selection) | Backend preference for this person and workspace | Show the same saved selection as the CLI, separately from the active view and any one-run request. |
| Draft edits and optimistic indicators | Local frontend projection | Keep visibly separate from committed values. Submit only through typed mutation. Recover [unsaved drafts privately](draft-recovery.md) after authorization and explicit user choice. |

Closing a native window is a local layout action, not `session.close` and not
evidence that a request committed. Explicit session close remains an
engine-authorized operation and reports pending edits/jobs first. A frontend
may be disconnected, stale, redacted, or unavailable without changing the
authority.

## Typed state and presentation descriptors

The backend publishes versioned typed state/operation and presentation descriptors. A local GUI host separately registers the supported widget/panel types and layout capabilities; backend descriptors reference those types and authorized projections but cannot create arbitrary widgets, force focus, or dictate personal geometry. One schema source may generate the common descriptors where Blood permits, with explicit manual descriptors as fallback:

1. **State/operation descriptors** describe stable type and field IDs,
   constraints, identity/reference rules, projections, operation parameters and
   results, target scope, capabilities, transaction effects, and retry/error
   policy. They power ECS inspection, JSON-RPC, CLI help, validation,
   serialization, and generated clients. Runtime reflection alone is not enough
   to describe mutation invariants or permissions.
2. **Presentation descriptors** describe a panel, viewport, capture form, or
   semantic UI surface: stable semantic kind/version, required projection/capability, input state shape, typed commands, semantic labels/roles, preferred render mode, and unavailable/redacted behavior. Client-local registered host descriptors decide toolkit widget mapping, supported docking/native hosts, duplication/persistence policy, minimum dimensions, keyboard/focus behavior and platform accessibility mapping. The backend semantic descriptor never dictates local geometry or executes client code. They are not engine state
   schemas and cannot grant a capability.

A presentation descriptor may reference state descriptors by stable ID and
request a bounded projection, but must not copy the authoritative object graph
into a second writable store. Unknown, omitted, inaccessible, invalidated, and
unchanged values remain distinct. A descriptor migration is versioned and
diagnosed; an unknown panel becomes a payload-preserving placeholder rather
than an empty/default panel.

The frontend reducer consumes `(authorized projection, typed event, local
view context)` and emits immutable panel state plus local pending intents. A
widget never receives a raw transport callback and never mutates backend state
as a side effect of repaint. This is the concrete integration point for
`ECS-COMP-*`, `SES-DISC-001`, `SES-OBS-017`, `GUI-EVENT-001–014`, and
`GUI-LAYOUT-009–012`.

## Editor UI foundation

The [native editor](../../decisions-made/native-storage-and-ui.md#editor)
will use semantic design tokens and customizable, reusable Rune primitives.
Keep their design, values, APIs and implementation for the separate UI run.
The editor owns them locally. A theme cannot change an authored color,
viewport picking, permissions or game output.

- `GUI-FOUND-001` — At M6 exercise the same primitives in two authoring
  workspaces. Customize them through tokens for color, typography, spacing,
  radii, motion and interaction states. Change theme and interface scale
  with a draft focused. Compare [running-app captures](../../../PROGRESS/evidence.md#ui-acceptance)
  and accessible names, roles, values and focus order in both views.
  Keep hover, focus, pressed, selected, disabled, pending and error states
  distinguishable without color alone. Repeat by keyboard, at high contrast,
  with enlarged text and with reduced motion. Require legible actions,
  preserved input and the same typed intents under GUI-UX-005/006.
  Switching appearance issues no project edits. Include the [window
  toolbar, field editing and compact overflow](workspace-witnesses.md#route-one-command).
  Check disabled and pending actions through keyboard and pointer, focus
  return, [measured contrast and hit areas](workspace-witnesses.md#measure-on-the-host)
  against the selected target and motion override.
  [Literal style uses](../../design/audit/foundation.md#style-and-reuse) remain to reconcile.

## Local and remote frontend transports

Transport is an adapter behind the same [JSON-RPC service](session-design.md#control-and-preview-data). The
first implementation may use an embedded call boundary, a local subprocess
stdio channel, or a local socket; selection is a Blood/platform question, not
a semantic fork. Remote access is optional, not a first-target requirement. It adds authenticated encrypted transport, authorization, explicit exposure policy, latency, reconnect, and artifact-transfer constraints, but must not
change transaction meaning or permit a weaker write path.

| Property | Local frontend | Remote frontend |
| --- | --- | --- |
| Authority | Same engine service; process locality does not make GUI authoritative | Same service, authenticated principal and explicit target/session selection |
| Discovery | Filtered catalog from connected build/capabilities | Same filtered catalog; unavailable reasons must not leak hidden methods |
| Reads | Snapshot plus independent transaction/observation/lifecycle cursors | Same, with bounded payloads and explicit retention/expiry handling |
| Writes | Expected revision/observation and idempotency key | Same; transport retries never become implicit command retries |
| Disconnect | Mark panels stale/disconnected, preserve drafts, resnapshot or resume | Same; additionally surface authentication/session expiry and network diagnostics |
| Native resources | May share process/renderer/device only under explicit ownership | Never assume remote GPU/window access; request remote offscreen artifacts or a local presentation target |
| Session lifetime | Window close does not close session; reconnect is explicit | Client disconnect does not roll back committed work; server/session ownership is explicit |

The service must return target identity, session/world incarnation, content
generation, revision, observation watermark, capability set, and catalog/schema
versions on open/snapshot. A client must reject a response or event for the
wrong target, generation, authorization epoch, or incarnation. A remote GUI
must not silently fall back to another local project or world.

## Native viewport rendering

The viewport is a frontend consumer of the rendering boundary:

```text
safe-point observation → immutable render snapshot + asset leases
                     → render graph / native or offscreen surface
                     → frame + diagnostics + capture provenance
```

The render snapshot records source target/revision, simulation tick,
interpolation endpoints/factor, content generations, camera/view settings,
viewport dimensions, color/depth conventions, and temporal-history policy.
Once extracted, later simulation or asset reload cannot mutate it. A frontend host owns window geometry, input routing and a scoped surface lease. The backend render service owns scene traversal, extraction, graph execution, GPU resource lifetime and frame submission; it can run normally in the same process or through a qualified surface-sharing boundary. No per-frame JSON-RPC draw calls and no frontend reimplementation of the world/renderer. Device/context handles are never serialized as general RPC values. Device loss, monitor loss, or surface recreation
invalidates the affected presentation history and requires a diagnostic and
fresh snapshot/lease, not a guessed frame.

Local viewport mode may use a native GPU surface when the connected service
declares that capability. Remote mode may show a streamed frame or a backend
offscreen capture artifact, but must label transport latency, source
provenance, stale status, and unsupported controls. A remote frontend cannot pretend that local pointer coordinates or frame timing are authoritative simulation input; input goes through the declared input/UI service and assigned-frame policy. Host-local editor camera navigation sends view parameters through a qualified presentation channel, not gameplay actions; an authored or in-game camera change is a normal typed engine mutation.

Use the declared [presentation mode](../presentation/rendering.md#presentation-modes).
Simulation-only evidence cannot qualify an offscreen capture. Existing
`RENDER-SNAP-*`, `RENDER-LIFETIME-001`, `RENDER-COORD-001`,
`RENDER-HEADLESS-001`, and `VER-VIS-*` are the owner contracts.

## Capture UI and artifact authority

Capture controls are a typed operation form, not a camera screenshot shortcut.
The UI displays the selected target, revision, content/asset generations,
camera and viewport, render mode, frame/tick sequence, and temporal-history
requirements before submit. `capture.start` (illustrative) returns a job ID and
pinned input manifest. Apply each job fact. [Combine only progress repaints](canvas-events.md#coalescing-concurrency-and-disconnect).
Preserve terminal success, failure, cancellation, artifact reference, hash,
media type and provenance.

The frontend must distinguish:

- a current capture, whose pinned inputs still match the requested current
  policy;
- a valid historical capture, explicitly labelled stale against newer state;
- a failed/cancelled/unavailable artifact; and
- an unknown result after a lost acknowledgement, which requires job query or
  cursor/snapshot reconciliation.

An artifact retrieval request is scoped and authorized. The UI never reads an
arbitrary server filesystem path and never substitutes current bytes for an
expired or unavailable reference. A screenshot cannot satisfy a structured
state assertion; capture and state assertions remain separate verification
oracles.

## Reactive panels and independent layouts

Each panel instance has its own projection identity/cursor, target/incarnation,
authorization epoch, selection, filters, camera/scroll, and pending intents.
Two view instances may observe the same world but are intentionally independent:
one may be a camera overview and another a detail camera, with different
subscriptions or bounded rates. Duplicating a view creates a new local ID; it
does not clone entities, jobs, subscriptions, or edit history.

Use the [local layout reducer](canvas-layout.md#tree-and-invariants).
Resolve input and surfaces by the current editor, native window and lease
generation. Quiesce old resources before reuse. Neither docking nor
migration changes project, session or world revisions. Keep [named layouts
private until explicit sharing](personal-layouts.md). Review the sanitized
template before import. Never confer rights or change the recipient’s layout
through publication.

Panels consume validated event projections, never raw transport. Transaction,
observation, and lifecycle streams retain independent cursor domains. A gap,
wrong generation, redaction, authorization change, or target mismatch enters a
snapshot barrier. Reconnect restores the local tree immediately but keeps
target-bound views stale until a fresh authorized snapshot matches identity,
incarnation, content generation, and projection. Follow/quiet/reduced-motion
preferences alter only local presentation; they do not drop authoritative
events or alter backend retention.

## Primary-source comparisons

These sources support narrow patterns, not dependency or toolkit selection:

| Primary source or explicitly unverified lead | Documented pattern / evaluation lead | Ichor boundary implication |
| --- | --- | --- |
| [Bevy 0.15.3 remote module](https://github.com/bevyengine/bevy/blob/v0.15.3/crates/bevy_remote/src/lib.rs#L1-L140) | JSON-RPC remote control and discoverable typed ECS operations are separated from an optional HTTP transport. | Keep service semantics transport-neutral; add Ichor transactions, permissions, revisions, and event recovery rather than exposing arbitrary component mutation. |
| Unverified lead: [Origin Engine repository](https://github.com/originai-game/origin-engine) | A shared IDL is described as generating a TypeScript API, host traits, schemas, CLI/probe, captures, and replay. | A shared schema source is a strong precedent for typed state and presentation clients; it is not evidence of Blood ABI, renderer, or web-host suitability. |
| Unverified lead: [Dear ImGui docking](https://github.com/ocornut/imgui/wiki/Docking) | Docking is optional and serialized as application-side layout state. | Personal layout belongs to the frontend profile, not the engine project/world authority. |
| Unverified lead: [Qt `QDockWidget`](https://doc.qt.io/qt-6/qdockwidget.html) | Docked/floating widgets and native-window constraints are explicit. | Native window recreation, monitor/DPI behavior, and surface ownership need platform qualification; they do not alter the layout tree contract. |
| Unverified lead: [VS Code custom layout](https://code.visualstudio.com/docs/editor/custom-layout) | Durable editor regions and activity/panel areas are distinct presentation concerns. | Reactive panels can be revealed by local policy without overwriting pinned geometry or authoritative state. |
| [Godot 4.3 command-line guide](https://github.com/godotengine/godot-docs/blob/4.3/tutorials/editor/command_line_tutorial.rst) | Headless display/dummy audio and movie capture are exposed as command-line capabilities. | Capture/headless modes must be discoverable capabilities; fixed presentation FPS is not a simulation determinism guarantee. |

Bevy and Godot excerpts were previously retrieved, as documented in the evidence register. Origin, Qt, VS Code and docking links are prior research leads, not freshly verified claims in this pass. The evidence register records reviewed versions and limitations in
[`architecture-evidence.md`](../../research/architecture-evidence.md). None of
these sources establishes Blood compatibility or a product-quality benchmark.

## Blood-dependent qualification

The design is implementable only after the relevant probes produce evidence;
the probes do not justify inventing language behavior:

| Probe | Frontend question | Minimum evidence |
| --- | --- | --- |
| B-01 Toolchain | Can GUI, service, headless runner, and packaging be built on each target? | Reproducible build/test/link/package result and target matrix. |
| B-02 Layout and ownership | Can typed projections, native handles, GPU resources, and artifact buffers have explicit lifetimes? | Alignment, move/borrow/copy, cleanup, and foreign-handle ownership traces. |
| B-03 FFI | Can the service call window/graphics/capture APIs safely? | Structs, errors, callbacks, allocator pairing, teardown, and ABI result. |
| B-04 Concurrency | Can event reducers, render submission, input, and capture jobs synchronize? | Tasks/threads, cancellation, affinity, visibility, and callback behavior. |
| B-05 Schema | Can stable state and presentation descriptors be registered/generated, serialized, and migrated? | Stable IDs, field constraints, descriptor export, round-trip, migration, and drift result. |
| B-07 Platform devices | Can native windows, graphics surfaces, input, files, sockets, and monitor/DPI events be reached? | Clock, window/surface lifecycle, device-loss/recreation, input, socket, and no-display observations. |
| B-08 Profiling/numeric | What timing and numeric behavior applies to reactive rendering and capture? | Timer overhead, numeric modes, reproducibility, and representative trace. |

B-06 module lifecycle also gates panel/plugin registration and unload, but it is
not a frontend-specific substitute for descriptor or session tests.

## Contract routing and end-to-end UI checks

Existing contracts already cover most pieces: `SES-DISC-001`, `SES-READ-003`,
`SES-EVENT-004`, `SES-RESUME-007`, `SES-OBS-017`, `SES-ATOMIC-019`,
`SES-CURSOR-021`, `SES-REDACT-022`, `GUI-CMD-*`, `GUI-UX-*`, `GUI-LAYOUT-*`,
`GUI-EVENT-*`, `RENDER-*` and `VER-VIS-*`. The four proposed
[M6 frontend checks](../../../PROGRESS/matrix.md) exercise their integration.
Use the editor's focus and session fixtures here. The
[inventory](../presentation/ui.md#evidence-by-profile) tests player controls.

For local open and create, repeat the [native editor](../../decisions-made/native-storage-and-ui.md#editor)
flow with the file or folder dialog unavailable. Type the path and review
the same identity and code trust before launch. Cancel a picker, then change
the folder. Neither action may launch the project or transfer trust to a new
path. Compare the actual CLI and editor session, including reads after
recovery. Check native windows, dialogs and clipboard on each claimed host.

| ID | Proposed cross-layer assertion | Reuses |
| --- | --- | --- |
| `E2E-UI-001` | Local frontend opens a named session, receives the typed session descriptor and discovers authorized operations, renders an authorized native viewport, and shows project/session identity. No hidden fallback target or second authority appears. Include the typed path and picker cases above. For source projects repeat the [M6 reopen and catalog checks](../runtime/code-workflow.md#residual-end-to-end-contracts) against the CLI. | `SES-DISC-001`, `SES-READ-003`, `RENDER-HEADLESS-001`, `RENDER-SNAP-001/002`, `RENDER-LIFETIME-001`, `GUI-UX-001` |
| `E2E-UI-002` | On an explicitly qualified remote profile, authenticate and negotiate scope, lose a reply during a typed edit, reconnect with old and new credentials/authorization epochs, and verify secure denial or exact outcome reconciliation without duplicated mutation or wrong local fallback. | `SES-CONFLICT-005`, `SES-RETRY-006`, `SES-REDACT-022`, `GUI-EVENT-014` |
| `E2E-UI-003` | A viewport frame and capture job retain pinned revision/content/camera/history provenance while another client edits; UI labels historical/stale output and never substitutes current bytes or state. Check [comparison frame compatibility](canvas-contract-map.md#character-comparison-fixture) on the same presentation path. | `RENDER-SNAP-002`, `RENDER-CAPTURE-001`, `SES-PREVIEW-020`, `VER-VIS-001` |
| `E2E-UI-004` | Two native surface leases for independent views of the same backend world; detach one to a second window, resize/recreate after monitor loss while a frame is in flight, quiesce old surface/resources and keep the other rendering. Check [native Close and origin recovery](workspace-witnesses.md#detach-and-recover), including the same dirty editor after switching workspace. No invalid resource use, hidden world change or lost identity. | `GUI-LAYOUT-002/003/008/013`, `RENDER-LIFETIME-001` |

Existing GUI-EVENT-001–014 and GUI-LAYOUT-013 already own event recovery and last-window/pending-intent behavior; execute them as prerequisites rather than introduce duplicate IDs. Each E2E fixture must register the required capabilities, exact target and
incarnation, schema/catalog/content/build versions, transport mode, native or
offscreen mode, accessibility settings, camera/viewport, clocks, expected
events/errors, no-change assertions and artifact references. Apply the
[evidence rules](../../../PROGRESS/evidence.md#optional-and-unsupported-capability).
Missing Blood or device evidence is incomplete. A simulation-only profile
cannot qualify either native or remote presentation.

## Open gates

Resolve after Blood and target qualification: the local transport choice, remote
authentication/session ownership, native window and renderer-surface API,
descriptor/code-generation mechanism, plugin unload semantics, accessibility
platform mapping, capture streaming policy, artifact retention, and whether a
remote viewport is streamed, periodically captured, or local-only. The
authority boundary, typed descriptors, independent cursors, native viewport
snapshot rule, and local layout ownership remain stable across those choices.
