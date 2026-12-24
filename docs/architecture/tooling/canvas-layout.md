# Reactive canvas layout and workspace topology

**Status: proposed design contract.** This page defines how the GUI arranges
reactive panels, windows, tabs, and transient surfaces. It does not make layout
the engine's authority and does not prescribe a Blood widget or window ABI.
The engine service remains authoritative for project/session/world state; the
GUI owns a versioned presentation layout for one user and one client profile.

## Decision in one paragraph

Represent a workspace as a typed layout tree whose leaves are panel instances
and whose containers are splits, tab groups, or window roots. A panel has a
stable **panel kind** and a client-local **view instance ID**; opening a second
view duplicates the view, not the underlying project/world object. Docking,
tabbing, floating, pinning, focus, and geometry changes are layout transactions
local to the profile unless explicitly shared as a named team preset. A panel
can subscribe to authoritative state through the existing session protocol,
but a layout update never changes that state. Transient overlays are scoped to
focus and invocation and are not persisted unless promoted to pinned. Restore
is best-effort and diagnosable: missing monitors, panels, permissions, or
capabilities produce repairs and warnings, never silent data edits.

## Vocabulary and ownership

| Term | Owner and meaning |
| --- | --- |
| **Panel kind** | Versioned registered type, e.g. `scene.viewport`, `inspector`, `log`; declares inputs, state projection, minimum size, and whether duplication is legal. |
| **View instance** | Client-local instance of a panel kind with its own selection, query, scroll, camera, filter, and subscription cursor. It may point at the same persistent object or world as another view. |
| **Layout tree** | Client-local tree of roots, splits, tabs, leaves, and placements. It contains geometry and presentation metadata, not authoritative scene or world data. |
| **Window root** | A top-level native window with a stable local root ID, monitor/work-area intent, bounds, scale, and presentation mode. |
| **Pinned** | A panel or tab present in the restored layout and available without an invocation. Pinning is presentation state, not backend authorization. |
| **Transient** | A temporary surface (popup, command palette, tooltip, peek, context menu, drag preview) owned by an invocation/focus chain. It closes on its declared dismissal conditions and is not a durable tab. |
| **Personal profile** | User/device-scoped layout plus view state. It is independent for each authenticated principal and client profile. |
| **Team preset** | An explicitly published, immutable/versioned layout template. It contains no private selection, credentials, or hidden state; applying it is a local import. |

Panel kind registration must declare a stable schema/version, supported hosts
(dock/tab/floating), duplicate policy, persistence class, minimum dimensions,
focus/navigation behavior, and required capability/read projection. A panel
must render an unavailable/permission-limited state instead of treating an
omitted field as a default.

## Tree and invariants

The canonical serialized form is illustrative:

```json
{
  "schema": "layout/1",
  "profile": "user:u7/client:desktop-a",
  "roots": [{"id":"root-main", "kind":"window", "children":["split-1"]}],
  "nodes": {
    "split-1": {"kind":"split", "axis":"horizontal", "ratio":0.72, "children":["tabs-1","view-inspector-1"]},
    "tabs-1": {"kind":"tabs", "active":"view-viewport-1", "children":["view-viewport-1","view-viewport-2"]},
    "view-viewport-1": {"kind":"view", "panel":"scene.viewport", "state_ref":"local:..."},
    "view-viewport-2": {"kind":"view", "panel":"scene.viewport", "state_ref":"local:..."},
    "view-inspector-1": {"kind":"view", "panel":"inspector", "state_ref":"local:..."}
  }
}
```

The profile's local layout reducer validates these invariants atomically:

- every node has one parent except a window root, IDs are unique, and there
  are no cycles or orphaned leaves;
- a split has at least two children and normalized ratios; a tab group has at
  least one child and exactly one active child;
- a view instance has exactly one placement, while its target object/asset,
  session, revision, and observation cursor are references/queries rather than
  copied authority;
- geometry is finite, clamped to a declared work area, and respects panel
  minimum sizes; invalid layouts fall back to a known-good root;
- one local layout reducer is the sole writer for a profile; it serializes
  commands and publishes one monotonically increasing local layout revision,
  but does not consume project/session/world revisions;
- local commands are synchronous against that reducer. They need no engine-like
  idempotency key; a crash/retry uses the persisted local command sequence and
  last-known-good snapshot to replay or classify the command, never guesses
  whether an engine transaction happened.

Dock/undock, tab reorder, split, close, pin/unpin, move-to-window, and
duplicate are one local command. A failed validation leaves the prior tree
unchanged. The GUI may optimistically draw a pending layout, but marks it
pending until its local reducer accepts it and records a recoverable error on
failure. Persist the command sequence and resulting snapshot atomically; on
restart replay only commands whose sequence/result is present, otherwise
restore last-known-good and report the interrupted command.

## Reactive panels and focus

Panels subscribe through the existing snapshot/change-cursor contract. Each
view stores target identity, authorized projection, last applied stream cursor,
and a stale/loading/error marker. On reconnect or `cursor.expired`, it takes a
new authorized snapshot before claiming convergence. A panel never replays a
selection or edit into a different world incarnation, content generation, or
target revision without an explicit user action.

Focus is a separate local state machine: one logical focus owner per window,
an ordered focus scope for each panel/container, and a remembered focus path
for each tab. Resolution has deterministic precedence: explicit semantic
activation, then pointer activation, then restored tab/window path, then the
nearest visible and enabled focusable sibling, then the window root. Keyboard
traversal and pointer activation update local focus;
semantic actions are sent to the input/UI service only when the focused panel
declares the action. Closing, hiding, permission loss, or monitor recovery
must choose a declared fallback (nearest surviving focusable sibling, then
window root) and emit a focus transition event. A visual highlight alone is
not proof that a semantic action was delivered.

Selection, camera, scroll, filter, and expanded-tree state are view-local by
default. A panel may offer an explicit shared selection or bookmark, but that
is a separate named service operation with normal revisions, permissions, and
collaboration semantics. Duplicating a view creates independent local state;
it does not clone assets, entities, jobs, subscriptions, or edit history.

## Docking, tabbing, floating, and pinning

[Pin Activity](canvas-experience.md#agent-activity) keeps one live filtered
panel. The optional [one-change inspection](canvas-events.md#explicit-inspection)
is transient. Neither operation invokes duplicate-view creation.

- **Docking:** a drag proposes a destination and preview; commit validates the
  destination, minimum sizes, host support, and focus transfer. The source
  remains intact if commit fails.
- **Tabbing:** tabs share a host and active focus scope. Inactive tabs may
  pause expensive rendering/subscriptions only under the panel's declared
  policy; pausing must not lose a cursor without resnapshot recovery.
- **Floating:** a view moves to a window root while retaining its view ID and
  local state. A native window close is a layout close, not a project/session
  close. Window-specific capabilities (clipboard, GPU surface, input device)
  are checked on creation and recovery.
- **Pinning:** pinning places a durable view in a designated dock/strip. It
  does not keep a world subscription alive if the panel is hidden unless its
  policy says so. Unpinning removes the durable placement but may leave an
  explicitly transient invocation visible until dismissal.
- **Duplication:** duplicate uses a new view ID and copies only a declared
  serializable view-state projection. Sensitive fields and ephemeral cursors
  are excluded; the new view obtains its own snapshot/cursor.

## Zoom Panel / Restore Layout

**Requested prototype, unverified.** Only a person can toggle this local
view through command search or a configurable shortcut. **Zoom Panel**
gives the selected panel the current window's work area. Keep search and
status reachable. Hide the other panels in place and preserve their drafts.
The view ID, camera, selection and other windows stay intact. Floating moves
a view to another window. OS full screen changes the window's display mode.

**Restore Layout** ends zoom and reveals the same tabs, active tabs, splits
and sizes. It does not load a preset. Neither toggle commits a layout
transaction, changes the autosaved or named layout, or calls the engine.
With the same host dimensions and tree, restoration is exact. If a display
disappears or access changes, apply [normal recovery](#multiple-windows-monitor-loss-and-recovery)
and [profile isolation](#personal-independence-and-collaboration-boundaries)
before showing surviving views. Never restore revoked content.

Agent activity cannot toggle zoom, retarget the view or displace it. Apply
the [existing edit rule](canvas-events.md#showing-an-accepted-edit) to the
currently visible area. Keep closed or hidden views hidden. See the
[precedents and unresolved choices](../../research/editor-panels.md).

## Transient versus pinned surfaces

Every transient has an invocation ID, owner window, anchor/focus path,
dismissal policy, z-order scope, and lifetime bound. Escape, focus leaving its
scope, target/window destruction, and session disconnect are independently
declared dismissal causes. A transient may be promoted to a pinned view only
through an explicit action that creates a new durable view instance. Tooltips
and drag previews must never issue mutations; command palettes and context
menus may issue only typed operations available to their focused target and
must report the normal pending/conflict/accepted outcome.

Transient bounds, z-order, anchor offsets, and drag previews are never written
to the durable layout. Promotion copies only the declared view-state
projection and derives initial pinned geometry from the destination dock or a
documented default; it does not save the transient's screen coordinates or
private invocation payload.

## Personal independence and collaboration boundaries

Layout profiles are keyed by authenticated principal, client profile, and
layout schema version. Principal activation is a hard isolation boundary: on
sign-in, sign-out, or account switch, stop drawing the old profile, tear down
its subscriptions and transient surfaces, then load the new profile and take
fresh authorized snapshots before rendering private projections. A GUI
reconnecting as another principal must not load the first user's private panel
state. Backend event streams may update every client's authorized projection,
but never overwrite another user's layout, selection, focus, camera, or
transient state.

[Saved graphics settings](../presentation/presets/inspection.md#workspace-selection)
belong to a separate backend preference shared with the user's CLI.
Layout recovery, team presets and Zoom never update that preference.

Sharing is opt-in and explicit: publish a sanitized team preset, import it as
a local transaction, or share a named view/bookmark through a typed operation.
Team presets carry author, schema, source project/content-generation scope,
capability requirements, and redaction metadata. A project or content
generation mismatch is reported before import; the user may cancel, or choose
an explicit partial import that drops target-bound view state and records every
repair. Applying a preset repairs unsupported leaves locally; it does not grant
capabilities or mutate project state. Personal changes are never broadcast as
collaboration edits. Project edits made from a panel still use target revision,
observation preconditions, idempotency, [undo authorization](session-design.md#reversing-an-agent-edit)
and redacted projection rules in the [session protocol](session-design.md).

## Multiple windows, monitor loss, and recovery

Persist each window's monitor identity (stable OS identifier when available),
work-area-relative bounds in logical units, scale factor, and last-known
global bounds. On startup or hot-plug, choose a destination deterministically:
stable monitor ID, then stable connector/role, then greatest work-area
intersection (ties by lexicographic monitor ID), then the primary monitor.
Do not use timing or enumeration order as a tie-break. Then:

1. reject stale coordinates and clamp to the selected usable work area;
2. collapse windows whose monitor is absent into the primary/nearest suitable
   work area, preserving root and view IDs and recording a repair reason;
3. recreate native surfaces only after panel capability and renderer/input
   requirements pass; otherwise keep a recoverable placeholder in the tree;
4. restore focus to the surviving window's remembered path, or the declared
   nearest focusable fallback, and emit `layout.repaired` with old/new bounds;
5. persist the repaired layout only after the user-visible restore completes,
   so a failed launch cannot destroy the last-known-good profile.

Scale changes reflow using logical units and minimum sizes, not raw pixels.
If no usable display exists, retain each window as a deferred window with its
logical geometry and do not create a native surface. Open a single safe-mode
root only for panels that can run without a display; when a display returns,
materialize deferred windows using the same tie-break. Never discard floating
windows or silently close views.

Closing a window is not a session close. Closing the last window leaves an
owned engine session alive while it has running work, pending project edits, or
other attached clients; the GUI shows a reopen/reconnect affordance and keeps
local layout recovery data. If the user explicitly requests session close,
the GUI first reports pending edits and jobs and obtains the normal session
ownership/close confirmation. A process shutdown must preserve pending local
layout commands and mark unresolved engine requests as requiring reconnect;
it must not claim that a project edit committed merely because its window was
closed.

After transport reconnect, restore the local layout immediately but mark each
target-bound view disconnected/stale. Rebind subscriptions using the session
protocol, take fresh authorized snapshots where a cursor is missing or
expired, and clear the marker only after target identity, world incarnation,
content generation, and projection authorization match. Transient surfaces are
closed on reconnect unless their panel explicitly declares safe restoration;
they are never replayed as mutations.

## Persistence, migration, and diagnostics

Persist layout/profile data separately from project files and engine session
checkpoints. Use atomic replace/checkpointing with a last-known-good copy;
include schema/build, panel registry versions, profile key, and a checksum.
Unknown panel kinds, and known panels whose projection is unauthorized, become
visibly distinct placeholders retaining serialized payload where policy allows.
Unknown or unauthorized data is never interpreted as an empty/default
projection. Migrations are pure, versioned layout transforms; a migration may
drop invalid geometry but must report each dropped/relocated node. Private view
state is redacted from team presets and diagnostics.

The GUI exposes a layout diagnostic snapshot containing layout revision,
profile/window IDs, tree validation result, repair actions, panel capability
status, focus path, subscription cursor health, and last error. It must not
include unredacted project content or credentials merely because a panel was
visible.

## Proposed contract checks

These editor checks reuse session, input and verification observations.
They do not test player-facing widgets.

| ID | Minimum assertion |
| --- | --- |
| `GUI-LAYOUT-001` | Validated layout trees have unique IDs, one parent per node, no cycles/orphans, valid active tabs, finite ratios/bounds, and panel minimum sizes; an invalid transaction has no partial effect. |
| `GUI-LAYOUT-002` | Dock, tab reorder, split, undock, pin/unpin, close, move-window, and duplicate each commit as one local reducer command with monotonic layout revision and crash recovery from command sequence/last-known-good state, without changing project/session/world revision. Include [Activity pin and optional pop-out cases](canvas-contract-map.md#character-comparison-fixture). |
| `GUI-LAYOUT-003` | Duplicating a view creates a distinct view ID and independent selection/camera/filter/focus/subscription cursor while preserving the referenced target identity; it never duplicates an entity, asset, job, or edit history. |
| `GUI-LAYOUT-004` | A view receiving a change event applies it once; an expired/lost cursor performs an authorized snapshot and cannot claim convergence from stale data or a different world incarnation. |
| `GUI-LAYOUT-005` | Focus traversal, tab activation, close/hide, permission loss, and recovery produce declared semantic focus transitions and a legal fallback; visual focus without semantic delivery fails. |
| `GUI-LAYOUT-006` | Transient surfaces carry invocation/owner/focus scope and dismiss on each declared condition; they cannot mutate through tooltip/drag-preview paths, and promotion creates an explicit pinned view. |
| `GUI-LAYOUT-007` | Two principals/client profiles can use the same backend session while personal layout, selection, focus, camera, transient state, and private view data remain independent; shared presets are explicit, sanitized, versioned imports. |
| `GUI-LAYOUT-008` | Monitor removal, DPI change, window recreation, and no-display safe mode preserve recoverable roots/views, clamp or rehome bounds, restore legal focus, and emit repair diagnostics without discarding layout. |
| `GUI-LAYOUT-009` | Layout persistence uses atomic last-known-good recovery and versioned pure migrations; unknown panels become payload-preserving placeholders and every repair/drop is reported. |
| `GUI-LAYOUT-010` | A panel lacking a capability or authorized field renders an explicit unavailable/redacted state; applying a preset never grants capability or writes project/session/world state. |
| `GUI-LAYOUT-011` | A captured layout diagnostic contains schema/build/profile/layout revision, repair/focus/cursor health and error references while excluding credentials and unauthorized content. |
| `GUI-LAYOUT-012` | Principal activation tears down old private subscriptions/transients before rendering the new profile; reconnect restores stale views only after an authorized snapshot matches identity, incarnation, content generation, and projection. |
| `GUI-LAYOUT-013` | Closing the last window preserves session ownership/pending-edit semantics and recoverable layout data; explicit session close reports pending work and does not infer commit from window closure. |
| `GUI-LAYOUT-014` | Run the [zoom round trip](canvas-contract-map.md#zoom-round-trip) by search and shortcut. Compare view IDs, tab order, active tabs, splits and sizes before and after. Require zero layout writes or engine mutations from the toggles. A fresh offscreen commit must leave zoom, focus, selection and camera unchanged. |

## Evidence and open gates

Primary references checked or proposed for recheck:

- [Dear ImGui docking wiki](https://github.com/ocornut/imgui/wiki/Docking) (reachable
  during drafting): docking is an optional branch and layouts are serialized
  as application-side state; this supports treating layout as client data, not
  engine authority.
- [Qt `QDockWidget` documentation](https://doc.qt.io/qt-6/qtdockwidget.html)
  (official reference link; network retrieval was unavailable during drafting):
  docked/floating widgets and native-window constraints are useful precedent,
  not Ichor contracts.
- [VS Code custom layout documentation](https://code.visualstudio.com/docs/editor/custom-layout)
  (official reference link; network retrieval was unavailable during drafting):
  activity/sidebar/panel/editor-area separation is precedent for durable versus
  transient regions, not a required UI hierarchy.

Open gates are the native window/event and DPI behavior on intended Blood
targets, renderer surface ownership, accessibility/focus APIs, persistence
atomicity, panel plugin unload semantics, and whether native windows can be
recreated without invalidating GPU/input resources. Measure these on each
claimed host using the [selected Rune toolkit](../../decisions-made/native-storage-and-ui.md#editor).
The [editor's memory tests](../../../editor/README.md#verification)
cover a narrower scope.
