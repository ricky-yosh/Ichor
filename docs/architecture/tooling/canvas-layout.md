# Reactive canvas layout and workspace topology

[Accepted workspace behavior](../../decisions-made/editor-workspaces.md) · [Current implementation](../../design/audit/workspace.md) · [Running checks](workspace-witnesses.md)

## Decision in one paragraph

The accepted model gives each project personal workspaces with **panes** in nested
splits. Each pane has its own **tabs**, each tab an **editor**. A native
window hosts a workspace or detached views. Independent editors can observe
the same authorized project through the [session](session-design.md).
Only presentation changes here. The reducer, recovery rules and checks below
are the proposed way to meet that decision. No new format or host ABI is
selected. [Schema 1](../../../editor/layout.blood) permits at most two
equal groups in a window. It cannot represent this model.

## Vocabulary and ownership

| Term | Owner and meaning |
| --- | --- |
| **Panel kind** | Versioned registered type, e.g. `scene.viewport`, `inspector`, `log`; declares inputs, state projection, minimum size, and whether duplication is legal. |
| **Workspace** | Stable personal ID in a project profile, navigation placement, roots, active pane and remembered focus. Switching suspends the previous context. Replacing a preset cannot do this. |
| **Window root** | Stable logical window ID, bounds, scale, display intent and presentation state. Bind to the live native handle and generation. A recreated OS handle cannot inherit callbacks. |
| **Split** | Stable node and separator identities, axis, ordered child panes or splits, proportions, constraints and resolved bounds. |
| **Pane** | Stable leaf ID, ordered tab IDs and exactly one active tab. Track active pane separately from control focus. |
| **Tab** | Stable placement ID for one editor. Moving it preserves the editor, draft and focus path. An index is never an identity. |
| **View instance** | Editor ID, panel kind, target identity, independent selection, scroll, filters, camera, zoom, focus path and observation cursor. A draft and pending receipt stay bound to their editor and target. |
| **Pinned** | A durable placement inside one workspace. Different from an [Inspector object pin](canvas-experience.md#inspect-edit-and-recover), Pin Activity or a scene startup preference. No cross-workspace pins. |
| **Transient** | Invocation-scoped menu, popup, tooltip, peek, palette or drag preview. An editor in a floating card can outlive a presentation change. |
| **Personal profile** | Local arrangement and eligible view state isolated by principal, device/client and project scope. |
| **Named layout** | Personal, explicitly saved workspace arrangement independent of session recovery. |
| **Shared template** | Reviewed, versioned structural copy. Only explicit import and Apply can use it locally. |

Panel kind registration must declare a stable schema/version, supported hosts
(dock/tab/floating), duplicate policy, persistence class, minimum dimensions,
focus/navigation behavior, and required capability/read projection. A panel
must render an unavailable/permission-limited state instead of treating an
omitted field as a default.

## Tree and invariants

Qualify arbitrary nesting on either axis. For example, put two tabs in
Scene on the left, with Model over another horizontal split on the right.
A resource limit must be explicit and reject safely. Do not bake this
fixture or the legacy group limit into the design.

- Validate one parent per non-root node, unique IDs, no cycles or orphans,
  one placement per editor, at least two children per split and a valid
  active tab per pane. No empty panes. Allow an empty root for
  a blank canvas. Collapse empty branches after a move or close. Keep
  target, revision and cursor as references, never copied authority.
- Resolve finite positive normalized proportions against usable logical bounds,
  divider thickness and recursive pane minima. Exclude reserved chrome.
  Clamp a divider to both sides' minima, round consistently at display scale
  and conserve the parent span without overlaps or gaps. Reject impossible
  drops. For external shrink, offer a reachable compact or recovery view
  without destroying the intended arrangement.
- One reducer per profile serializes local commands. Mark split, divider,
  move, detach or reorder previews pending. Validate the starting
  revision, identities, destination, permissions and host readiness before
  publishing. Commit the operation and focus handoff together at one new
  local revision. Escape, capture loss, invalid targets and failed creation
  leave the prior tree, focus and drafts intact. Reject stale callbacks.
  Report failed commits with a recovery action.
- Persist sequence and result atomically. Replay only complete entries.
  On interruption recover the last good snapshot and report the outcome.
  These synchronous commands require no engine idempotency key. They
  neither consume project/session/world revisions nor enter
  project Undo. A separate engine request still needs its own receipt.

## Reactive panels and focus

Panels subscribe through the existing snapshot/change-cursor contract. Each
view stores target identity, authorized projection, last applied stream cursor,
and a stale/loading/error marker. On reconnect or `cursor.expired`, it takes a
new authorized snapshot before claiming convergence. A panel never replays a
selection or edit into a different world incarnation, content generation, or
target revision without an explicit user action.

Route input by live window, workspace, pane, tab, editor and semantic
control. Order the focus scopes within each container and panel.
One logical focus per window. Only the active native window
receives keyboard input. Honor the current modal, capture and text
composition before routing a shortcut. Consume the action once. Never
also send it to a running game. Deliver only declared actions for the
focused surface to the input service. A shortcut in an inactive window or a
late event for a replaced control cannot retarget another view.

Resolve explicit semantic activation, then pointer activation, then the
remembered active tab path, then the nearest visible enabled sibling or
window root. On hide, close, access loss or recovery emit the semantic
transition and show visible focus. Respect OS activation policy. Toolbar
focus retains the [origin context](canvas-experience.md#workspace-controls).
Selection, scroll, expansion, camera and filters stay local. Sharing
a bookmark or editing an authored camera requires a separate authorized
operation. See [switch and resume](authoring/mesh.md#scene-to-mesh-and-back).

## Docking, tabbing, floating, and pinning

[Pin Activity](canvas-experience.md#agent-activity) keeps one live filtered
panel. The optional [one-change inspection](canvas-events.md#explicit-inspection)
is transient. Neither operation invokes duplicate-view creation.

- **Open** reuses a compatible editor in the intended workspace and
  target. A different pin or dirty target blocks retargeting. Only explicit
  duplication creates another independent view. Copy allowed initial
  presentation, obtain a new cursor and ID, exclude drafts, pending
  intents and private fields. Never clone the entity, job or history.
- **Tab or dock** by pointer or keyboard. Preview the drop, move the
  same tab and restore its path. Inactive tabs may suspend costly work
  under a declared policy with cursor recovery. Hiding cannot discard a
  draft. **Pin** retains a placement without forcing a subscription.
  Unpin removes retention. It cannot dismiss dirty work.
- **Detach** binds the same editor to an independent native OS window.
  Record origin workspace, window, branch path, proportions, pane,
  neighboring tabs, active tab and focus. Reclaim space in the source
  only after the new host and required surfaces are ready. Recheck
  clipboard, GPU and input capabilities on creation and recovery. A card drawn
  inside a window does not qualify. Keep the detached window open across
  workspace switches, scoped to its owner.
- **Ordinary native Close on a detached window** returns each editor
  once with its state. Honor an explicit new docking destination, otherwise
  restore the original slot and reopen any collapsed split when unchanged. Restore
  a background workspace without switching to it or stealing focus.
  On intervening moves use a surviving origin pane and nearby tab anchors,
  then a legal pane in that workspace. Never undo someone’s new arrangement
  to force an old fit. If none survives, retain a recoverable detached view
  and offer a destination. Report any repair. Keep the source until the
  whole return is safe. Without trustworthy origin metadata, ask for a
  destination and keep the editor available. This is distinct from
  closing a tab or exiting.
- **Switch** suspends affected editors together or stays put on error.
  Preserve independent inactive states. Restore after validation and
  resubscribe where needed. Keep detached editors live.
- **Move an editor** transfers one existing owner to the chosen workspace.
  Reclaim its space without switching to the destination until asked.
  **Move a workspace** hosts its whole root on the chosen display.
  Preserve all nested views and return anchors. Closing that host returns
  the workspace to its previous window as a workspace, preserving the
  active workspace there. If the previous window has gone, offer a
  reachable destination and keep the current window until return succeeds. Never flatten the tree into the first group.
  Neither operation pins across workspaces.

## Zoom Panel / Restore Layout

**Maximize** is this same user-controlled command, available by search
and configurable shortcut. Overlay the selected **pane** in the current window’s work
area, including its tabs. Keep search, status and the window toolbar
reachable. Sibling rectangles and dividers remain stationary underneath,
even during animation. Suppress obscured hits, key routes, accessibility
actions and new reveals. Keep drafts and event reconciliation alive.
Do not reparent, resize neighboring panes, activate a duplicate or
recreate editors. Other windows have their own presentation.

**Restore Layout** removes the overlay. With unchanged host geometry,
tree and access, restore exact divider bounds, sizes, tab order, active
IDs, remembered focus, camera, selection and drafts. Honor deliberate
intervening edits, never rewind project data. Neither toggle writes the
profile or a named layout, advances a layout revision or issues an engine
command. Observe normal frame delivery separately. Neither changes [Focus mode](canvas-experience.md#accessibility-and-reduced-distraction)
or OS fullscreen. A resize or fullscreen transition resolves the same
tree against new usable bounds. If a target disappears, end an invalid
overlay, [repair safely](#multiple-windows-monitor-loss-and-recovery)
and never redisplay revoked data. No preset reconstruction.

Agent activity cannot toggle, move or retarget this view. Use the
[edit rule](canvas-events.md#showing-an-accepted-edit) on the actual
visible area. See the [round trip](canvas-contract-map.md#zoom-round-trip)
and [current model limits](../../design/audit/workspace.md#what-zoom-proves).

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

Isolate each personal profile by authenticated principal, client and
project scope. Check the schema before restoring. Stop drawing, tear down
subscriptions, transient surfaces and private state on principal change.
On read loss purge protected projections, drafts, pins, pending payloads,
frames and accessibility data in **all** windows and suspended contexts.
A shell may keep only permitted recovery metadata. Never transfer private
state or automatically submit it on reauthorization. Require fresh
authorized snapshots. Write loss alone disables Apply and preserves
still-readable input. Collaboration updates cannot displace personal views.

[Saved graphics settings](../presentation/presets/inspection.md#workspace-selection)
belong to a separate backend preference shared with the user's CLI.
Layout recovery, named layouts, shared templates and Zoom never update it.

[Named layouts and sharing](personal-layouts.md) have separate local
and export controls. A bookmark containing project data still needs its
own typed authorization. Never broadcast local rearrangements.
Project edits made from a panel still use target revision,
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
ownership/close confirmation. [Resolve unknown submissions before ending
the session](draft-recovery.md#offer-recovery). Across ordinary exit preserve
pending local layout work separately. Reconcile service outcomes by their
original identities after reconnect. Closure itself confirms no edit.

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
Migrations are pure, versioned transforms. Report every invalid or relocated
node. Keep permitted opaque extension payloads in unavailable placeholders.
Distinguish an unknown kind from denied data. Never deserialize a grant,
invitation, command, cursor, surface, draft or Zoom overlay as layout state.

For [existing profiles](../../../editor/profile.blood), distinguish
`ichor.profile.v2` key derivation from layout schema 1. Validate scope,
checksum and revision including `.previous` recovery. Import only the saved
subset. Ignore legacy name-only files with ambiguous project identity.
Map roots and panel IDs to stable windows and editors. Map each
nonempty group to a pane, two groups to an equal horizontal split. Allocate
fresh structural IDs once. Keep order, active tabs, eligible focus, filters
and placements. Do not invent return anchors, missing unsaved tabs or an
old display position. Validate before replacing anything. Keep the original
recoverable. Reject foreign or newer unknown versions without overwrite.

On orderly exit review dirty work. Allow cancellation. Require explicit
resolution or confirmed [private custody](draft-recovery.md#offer-recovery).
Keep recovery of unsaved drafts outside layout files, templates and
diagnostics. A restored pane cannot silently restore or apply a draft.

The GUI exposes a layout diagnostic snapshot containing layout revision,
profile/window IDs, tree validation result, repair actions, panel capability
status, focus path, subscription cursor health, and last error. It must not
include unredacted project content or credentials merely because a panel was
visible.

## Proposed contract checks

Run the [workspace witnesses](workspace-witnesses.md) using the session,
input and verification observations. Player widgets have their own checks.

| ID | Minimum assertion |
| --- | --- |
| `GUI-LAYOUT-001` | [Nested splits](workspace-witnesses.md#split-move-and-switch) on both axes retain unique identities, one parent per non-root, no cycles or orphans, valid pane-local active tabs, finite ratios and bounds, exact separator accounting and panel minima. Invalid transactions have no partial effect. |
| `GUI-LAYOUT-002` | Dock, reorder, resize, split, pin/unpin, close, move an editor between workspaces, move a whole workspace between displays, duplicate and [native detach or return](workspace-witnesses.md#detach-and-recover) each commit once at a new recoverable local revision. Verify crash replay or last-good recovery. Cancel and invalid drop leave the tree intact. No change to project, session or world revision. Include [Activity pin and optional pop-out cases](canvas-contract-map.md#character-comparison-fixture). |
| `GUI-LAYOUT-003` | Reuse a compatible editor. Explicit duplication gives independent selection, camera, scroll, zoom, filters, focus and cursor with a new view ID over the same target. Switch workspaces and back without resetting editors or cloning an entity, asset, job or history. |
| `GUI-LAYOUT-004` | A view receiving a change event applies it once; an expired/lost cursor performs an authorized snapshot and cannot claim convergence from stale data or a different world incarnation. |
| `GUI-LAYOUT-005` | Require semantic delivery and visible focus through pane, tab and workspace changes, composition, close, hide, access loss and recovery. Verify [navigation and one stationary contextual toolbar per window](workspace-witnesses.md#route-one-command) including integrated default tabs, all four edges, remapped shortcuts, overflow and legal focus return. |
| `GUI-LAYOUT-006` | Check invocation, owner, focus and dismissal, explicit promotion and zero tooltip or drag-preview writes. Check [Inspector avoidance, compact fallback and stillness](workspace-witnesses.md#select-pin-and-resolve) with draft continuity. Require [manual placement and explicit recovery](inspector-continuity.md#hold-unfinished-input) after host shrink. |
| `GUI-LAYOUT-007` | Two principals/client profiles can use the same backend session while personal layout, selection, focus, camera, transient state, and private view data remain independent. Navigation placement and named layouts persist locally. No cross-workspace pinning. Check [explicit sanitized export and import](personal-layouts.md#compare-two-profiles) with no private state or implicit application. |
| `GUI-LAYOUT-008` | [Detach](workspace-witnesses.md#detach-and-recover) survives workspace switches. On monitor removal, DPI change, window recreation and no-display recovery preserve IDs, clamp or rehome, restore legal focus and report repairs. Reject late handle events. |
| `GUI-LAYOUT-009` | [Migrate schema 1](workspace-witnesses.md#restore-a-profile) with pure versioned transforms and atomic last-good recovery. Preserve permitted unknown payloads in placeholders. Report every repair and drop. Separate last-session restore from [explicit named save, update and recall](personal-layouts.md#compare-two-profiles) and [private draft recovery](draft-recovery.md#kill-and-reopen). |
| `GUI-LAYOUT-010` | A panel lacking a capability or authorized field renders an explicit unavailable/redacted state; applying a preset never grants capability or writes project/session/world state. Recheck the [imported template](personal-layouts.md#validate-before-applying) after an access or generation change. |
| `GUI-LAYOUT-011` | A captured layout diagnostic contains schema/build/profile/layout revision, repair/focus/cursor health and error references while excluding credentials, unauthorized content and [private recovery data](draft-recovery.md#kill-and-reopen). |
| `GUI-LAYOUT-012` | Principal activation tears down old private subscriptions/transients before rendering the new profile; reconnect restores stale views only after an authorized snapshot matches identity, incarnation, content generation, and projection. Revoke access before [recovery](draft-recovery.md#offer-recovery) and verify protected drafts are purged before display. |
| `GUI-LAYOUT-013` | Native Close returns the same detached editor and draft to origin or explicit destination. Check return of a whole workspace separately. Check [missing origin and last window](workspace-witnesses.md#detach-and-recover), session ownership, recoverable layout and pending work. Explicit session close reports it. Never infer commit from closure. [Kill and reopen](draft-recovery.md#kill-and-reopen) with an unsaved draft and an uncertain Apply. Require private explicit recovery, no automatic application and no loss of later input acknowledged as protected. |
| `GUI-LAYOUT-014` | Run the [zoom round trip](canvas-contract-map.md#zoom-round-trip) by search and shortcut. Maximize one pane over stationary siblings in nested splits. Restore exact bounds, dividers, tabs, active IDs, editors and drafts under unchanged conditions. Check independent windows, Focus and OS fullscreen. No layout writes or engine mutations from toggles. Offscreen work cannot displace zoom, focus, selection or camera. |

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
