# Reactive canvas and adaptive interface research

**Early canvas research.** These alternatives predate the [native editor
decision](../decisions-made/native-storage-and-ui.md#editor). The [Rune
editor](../../editor/README.md) is a client of the project service.
The service owns authorized edits. Selection, camera, focus, drafts
and layout stay local. See [design references](../design/README.md)
for current interaction examples.

## Evidence from primary sources

GitHub excerpts were retrieved again through the connector and file blob hashes matched. Moving branch links are not pinned commit refs; blob hashes identify the retrieved file. Qt, Web Animations and reduced-motion specification links are official evaluation leads, not freshly verified excerpts.

### Reactive state and a canvas model

* [tldraw `@tldraw/state` README](https://github.com/tldraw/tldraw/blob/main/packages/state/README.md) (retrieved file blob e074b06d2757fdfc10ac646da2cb2bfff839a24b)
  describes atoms, computed values, and reactions with dependency tracking,
  lazy/incremental updates, and transactions with rollback support. This is
  evidence for fine-grained reactive invalidation, not evidence that the model
  is suitable for Ichor or that its performance claims transfer.
* [tldraw `@tldraw/store` README](https://github.com/tldraw/tldraw/blob/main/packages/store/README.md) (retrieved file blob eae9f61285134ce29a79eb852197b1a22e146d6f)
  describes typed records keyed by stable IDs and explicit `put`, `update`,
  and `remove` operations. It is a useful precedent for separating durable
  canvas records from derived render/layout caches.
* [Dear ImGui README](https://github.com/ocornut/imgui/blob/master/docs/README.md) (retrieved file blob 4ec93677d7b61ee47bfc769a0729a566886f9417)
  explicitly targets programmer-facing tools, outputs
  renderable vertex buffers, and emphasizes minimizing UI state
  synchronization. The same source explicitly says full internationalization
  and accessibility are not supported. It is therefore evidence for a fast
  tool-panel model, and evidence against treating an immediate-mode toolkit as
  the shipped accessibility layer.

### Spatial, docking, and multiple windows

* The [W3C Window Management repository](https://github.com/w3c/window-management/blob/main/README.md) (retrieved file blob 19c8129c73e41c7e0910a8a7d29e2fb9501b9387)
  says its Working Draft lets a web application query screens and place
  content on specific screens, subject to a permission/security model. This
  is a multi-screen placement capability, not a portable abstraction for
  native editor docking or arbitrary window creation.
* [Qt `QDockWidget`](https://doc.qt.io/qt-6/qdockwidget.html) documents a
  dockable widget that can be moved between dock areas or floated as an
  independent window. Its documented behavior is a concrete desktop precedent,
  but Qt's object/event lifetime and platform behavior are implementation
  details Ichor cannot assume.
* [CSS View Transitions Level 1](https://github.com/w3c/csswg-drafts/blob/main/css-view-transitions-1/Overview.bs) (retrieved file blob 509a3a95d203810c7059d908231eabb3e6584393)
  defines a View Transition API and pseudo-elements for animated visual
  transitions representing document state changes. This applies to document
  rendering; a retained engine canvas still needs its own scene transition and
  resource-lifetime rules.

### Animation and accessibility

* [Web Animations](https://www.w3.org/TR/web-animations-1/) defines animation
  effects, timelines, play/pause/reverse/finish/cancel operations, and a model
  separate from any particular renderer. This supports treating animation as a
  clocked, cancellable presentation process rather than as ad-hoc widget code.
* [WAI-ARIA Authoring Practices Guide](https://github.com/w3c/aria-practices/blob/main/README.md) (retrieved file blob 242de757bc8110854b3de2a66e38a786ac9ecb7c)
  is maintained by the ARIA Authoring Practices Task Force and publishes
  keyboard interaction and semantic widget patterns. APG is guidance, not a
  platform accessibility bridge or proof that a custom canvas is accessible.
  A canvas must expose an alternate semantic tree, focus order, labels, roles,
  state changes, and keyboard/controller actions if it is to be operable without
  pixel targeting.
* [`prefers-reduced-motion`](https://www.w3.org/TR/mediaqueries-5/#prefers-reduced-motion)
  is a user preference media feature. It is evidence for a user-selectable
  motion policy, not a reason to remove state-change feedback altogether:
  transitions should be shortened, simplified, or replaced by non-motion cues.

### Collaboration and event flow

* [Yjs README](https://github.com/yjs/yjs/blob/main/README.md) (retrieved file blob 8b10046f96034392ff5d316f0378c8e11d77c5f9)
  describes a network-agnostic CRDT with shared types, offline editing,
  snapshots, undo/redo, and shared cursors. These are useful collaboration
  primitives, but the README is project documentation rather than an
  independent guarantee of merge semantics, authorization, or scale.
* The existing [shared-session design](../architecture/tooling/session-design.md)
  defines Ichor's stronger authority requirements: atomic transactions,
  monotonically increasing target revisions, ordered event cursors, stale-write
  conflicts, snapshots, and capability checks. A canvas collaboration layer
  must consume that contract; a CRDT must not silently become a second source
  of authoritative project/session state.

## Proposed Ichor shape

These are proposals derived from the evidence and existing architecture, not
claims about any cited project.

1. **One model, several projections.** Keep stable canvas records (object ID,
   type, authored properties, relationships, semantic metadata) in the
   authoritative session/project target. Derive spatial index, selection
   highlights, layout geometry, hit-test acceleration, animation interpolation,
   and GPU buffers. Dirty-subtree or signal-based invalidation may make these
   projections efficient, but every projection must be disposable and
   rebuildable from a snapshot.
2. **World-space and tool-space are different coordinate contracts.** Define
   camera transforms, logical units, DPI/scale, viewport bounds, and a stable
   screen-space overlay layer. Docking, tabs, floating windows, and multi-monitor
   placement should be host/window capabilities; they must not change canvas
   object coordinates or authored state.
3. **Treat docking as a serializable layout document.** Persist panel identity,
   split/tab relationships, visibility, and last known bounds with schema
   versioning. Reconcile missing panels or unavailable monitors by deterministic
   fallback. Window geometry is user preference, not project content, unless an
   explicit project layout is requested.
4. **Semantic interaction is a peer of rendering.** Give each selectable canvas
   entity and tool control a stable semantic ID, role, label/description,
   state, action list, and focus relation. Support keyboard/controller
   navigation and headless semantic actions; pointer hit-testing and screenshots
   remain useful secondary paths. The editor semantic tree describes a client-local accessible view and can be inspected locally for GUI testing. Engine-authored semantic state comes from the same session projections used by CLI; personal selection/focus is not an engine observation or shared project mutation.
5. **Use a single event boundary.** GUI gestures, agent operations, scripts, and
   collaboration adapters produce typed commands. The service validates and
   commits them at one target barrier, then emits one ordered event with the
   new revision. Local optimistic rendering may predict a result, but it must
   reconcile against the committed event and visibly mark conflicts or stale
   previews.
6. **Separate animation clocks and motion policy.** Animation state should name
   its clock/domain, progress, cancellation policy, and semantic completion
   event. A reduced-motion policy can suppress camera/panel travel and replace
   it with instant state changes or opacity/outline cues. Do not let render-frame
   interpolation mutate authoritative authored values.
7. **Make collaboration pluggable and bounded.** Start with revision-checked
   target/field edits and explicit conflict UI. Evaluate CRDTs only for a
   declared replicated document domain (for example annotations or cursors),
   with schema/version, authorization, undo ownership, tombstone retention,
   offline replay, and event-to-session mapping specified first. Do not claim
   convergence merely because a data structure merges.

## Tradeoffs to test

| Choice | Benefit | Cost/risk | Required fixture |
| --- | --- | --- | --- |
| Retained semantic tree + canvas renderer | Accessibility, serialization, headless inspection | Reconciliation and cache invalidation complexity | Same edit via GUI, semantic action, and RPC produces one event |
| Immediate-mode tool panels | Fast dynamic diagnostics and low setup | State persistence, localization, and accessibility gaps | Keyboard/controller navigation and semantic snapshot of every shipped panel |
| In-process docking/windows | Low latency and shared GPU/session access | Crash coupling and platform-specific window APIs | Detach/reattach, monitor loss, DPI change, and restart layout recovery |
| External tool client | Crash isolation and independent UI stack | Transport latency, lifecycle, and consistency | Disconnect/resume cursor, stale preview, and atomic edit recovery |
| Revision/operation conflicts | Simple authority and auditability | More user-visible conflicts | Two clients editing same object/field with deterministic resolution UI |
| CRDT for a bounded domain | Offline work and automatic structural merge | Schema, permissions, undo, and memory/tombstone burden | Offline edits, reconnect, unauthorized field, delete/recreate identity |

## Open questions and gates

* Which targets may be edited concurrently (project, session, world, or only
  annotations), and which fields can be merged independently?
* How should the editor recover local docking and window state when a
  monitor disappears or a session reconnects?
* What semantic tree is required for a game-facing canvas versus a developer
  scene editor, and which platform bridges are in the supported target matrix?
* Which independent presentation clock and transition durations should be used for panel motion, camera motion and replay feedback? Simulation time remains separate.
* Check reduced motion, high contrast, keyboard/controller-only use,
  DPI/monitor changes, event-cursor recovery and visually identical edits
  from multiple clients. See the [canvas checks](../architecture/tooling/canvas-contract-map.md).
