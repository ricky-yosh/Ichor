# UI

**Recommendation for review.** Compare retained game UI and immediate-mode tool panels using keyboard navigation, accessibility semantics, and a headless interaction test.

## Two UI products, one engine state

Ichor needs both player-facing in-game UI and developer-facing editor/debug UI. They share text, image, layout, accessibility, and rendering foundations where useful, but they have different lifecycle and input requirements. In-game UI must ship with the game and support localization, focus/navigation, scaling, accessibility and touch/gamepad/keyboard. Tool UI needs docking/panels, inspectors, asset browsers, timelines, logs, and safe control of a running session.

The GUI must not be required to operate the engine. The backend owns authoritative session/world state; the GUI subscribes to and edits that same state through the [shared JSON-RPC interface](../../../decisions-made/engine-control.md). Agents and scripts use typed JSON-RPC/CLI operations for inspect, mutate, test and debug. GUI interactions emit equivalent operations, and external changes are reflected in the open GUI.

## UI implementation choices

| Style | Strengths | Costs / fit |
| --- | --- | --- |
| Retained-mode tree | Natural for authored layouts, persistent hierarchy, accessibility and visual editing | Requires reconciliation, ownership and serialization rules; dynamic game UI can be cumbersome if every change is object mutation |
| Immediate-mode UI | Directly expresses dynamic tools and debug panels; Dear ImGui is a common C++ tool library with minimal dependencies ([official repository](https://github.com/ocornut/imgui)) | Better suited to developer tooling than polished, localized, accessible player UI; state and layout need deliberate treatment |
| Hybrid | Retained/authored screen and widget data for games; immediate or declarative panels for tooling; both backed by shared layout/render/input primitives | More architecture than choosing one model; avoid duplicate font, input and accessibility stacks |

## Prior art and design implications

- [Unreal Slate](https://dev.epicgames.com/documentation/en-us/unreal-engine/slate-overview-for-unreal-engine) is a cross-platform declarative framework used for both editor tools and in-game UI; [Slate Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/slate-insights-in-unreal-engine) shows the value of tracking invalidation, update, and paint cost. This supports shared primitives plus explicit profiling rather than assuming one UI mode is sufficient.
- [Taffy](https://taffylayout.com/docs) is a portable, embeddable Rust layout engine implementing Flexbox and Grid without owning a DOM or renderer. It is prior art for reusing algorithms behind an Ichor-owned widget/state model; native integration and its license/build requirements remain unverified for Blood.
- [AccessKit](https://accesskit.dev/) provides a cross-platform abstraction between UI toolkits and platform accessibility APIs. It is a candidate adapter, not a substitute for Ichor exposing semantic roles, labels, focus order, and actions from its own widget model.
- Dear ImGui's [immediate-mode design](https://github.com/ocornut/imgui) is well suited to frequently changing developer panels, but the project should not equate immediate mode with statelessness or assume it satisfies shipped-game accessibility/localization needs.

Layout performance should come from dirty/subtree invalidation, cached text shaping and geometry, clipping, and virtualization for long lists. Avoid forcing every frame through a full tree layout or paint. Keep the UI model, layout engine, renderer backend, and platform accessibility adapter separable; direct drawing APIs can remain available for specialized game UI. Portability requires testing text shaping/fallback, IME composition, DPI scaling, touch and controller focus, and accessibility bridges on each supported platform.

Treat this as a product boundary, not a forced library choice. Validate actual library ABI, license, platform, input-method editor, accessibility and Blood integration before adoption.

## Proposed boundaries

- UI model/state is serializable and inspectable. Layout/render caches are derived data.
- Route input through a focus/navigation layer that works with keyboard, mouse, controller and touch. Accessibility semantics and localization are first-class data.
- In-game UI can bind to gameplay state through explicit data bindings/actions; avoid hidden direct mutation from layout code.
- Engine tools call the same engine service operations exposed to agents. Selection, inspector edits, scene changes, pause/step and debug commands have typed identities and observable results.
- UI rendering is a renderer client and declares its composition layer. UI can render in screen space or world space where appropriate.
- Make UI changes evented/versioned so concurrent GUI and agent edits can detect conflicts and reconcile state.
- Give every control a stable identity and typed schema for properties, semantic role, bindings, and actions. Agent operations should support tree discovery, property inspection/editing, focus/input simulation, screenshots or semantic snapshots, and deterministic interaction tests. A user must be able to build and operate the complete game UI from Blood code and the CLI/RPC surface, with visual editors as optional clients.
- Separate game UI and editor UI capability profiles: game UI is shippable and must honor localization, accessibility, focus, and device scaling; editor UI can add docking, diagnostics, and high-density controls. Both can reuse renderer/text/layout services.

## Dependencies

Renderer text/vector/image support; input routing and focus; localization/font assets; serialization and schema migration; world object/property reflection; shared JSON-RPC session, change notifications and permissions; platform DPI/window services; accessibility APIs; asset browser/search and hot reload.

## Open questions

- What is the minimum accessibility contract for shipped games and the editor?
- How does Blood represent declarative layouts, typed bindings, and user-defined widgets?
- Which features need visual authoring versus source-first composition?
- How do simultaneous GUI and agent changes resolve conflicts and undo/redo?
- Should tool UI run in-process with the runtime or as an external client? Consider crash isolation, platform deployment, and shared-session latency.
- Which text shaping, font fallback, localization and IME library stack is portable to target devices?
- Which layout semantics are part of the stable authoring contract (Flexbox/Grid/CSS-like styling, anchors/constraints, or a deliberate combination), and what does the headless layout snapshot expose?
- How are semantic UI actions represented so automated agents can test a flow without relying on pixel coordinates, while still allowing pixel-level visual regression checks?

## Blood gates

Blood's UI library choice depends on its host/runtime model, native binding support, reflection/metadata facilities, async/event model, and target APIs for accessibility and text input. Decide now that agents can fully operate engine sessions without GUI use, and that GUI edits are just another client of shared authoritative state. Defer concrete widget library and binding syntax until Blood's release evidence exists. A reusable native layout/accessibility library must be validated for ABI, allocation ownership, supported targets, and licensing before selection.
