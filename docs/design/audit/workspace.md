# Workspaces and native windows at the design audit

[Source audit](README.md) · [Layout owner](../../architecture/tooling/canvas-layout.md) · [Panes](../catalog-panes.md) · [Workspaces](../catalog-workspaces.md) · [Navigation](../catalog-navigation.md)

**Historical schema 1 observations.** The dev implementation now uses
[schema 2 and return anchors](../../../editor/README.md#workspace-layouts).
Follow the [current witnesses](../../architecture/tooling/workspace-witnesses.md)
and [run ledger](../../../PROGRESS/work.md#linux-dev-continuation) for
evidence. Preserve these earlier limits for migration and regression tests.

## Existing reducer and its ceiling

- [`Layout.commit`](../../../editor/layout.blood) clones, builds, validates,
  then publishes one changed local revision. Keep atomic rejection, stable
  `Panel.id` and `Root.id` allocation, bounds and exhaustion checks. A
  `Location` is three indices. `Root.groups` is a list of at most two equal-width `Tabs`
  groups. Tabs track an active panel. Saved roots and pinned panels retain
  IDs. There is no separate workspace, pane, tab or divider ID, split axis,
  ratio, pane minimum-size negotiation or return destination.
  `Layout.valid` also caps roots at 12, tabs per group at 32 and scale at
  integer 1–8. These limits describe schema 1 only.
- [`draw`](../../../editor/canvas.blood) lays visible groups side by side.
  [`group`](../../../editor/panels.blood) displays the active body, a scrollable
  tab list and management buttons. Reorder swaps with the next tab. Split
  requires multiple tabs in a single group. Dock targets the first group of
  root 1. No drag targets or user-sized separators implement UX-038–042/078/084.
  `group-$index` is also part of [focus lookup](../../../editor/navigation.blood).
  Replacing only the drawing code would strand input and restore paths.
- Open reuses `Layout.canonical(kind)`, the lowest matching ID **across all
  windows**. Duplicate is limited to Scene and Inspector. Keep explicit
  duplication, independent Scene pan and generation-checked selections.
  Scope future reuse to a compatible editor, workspace and target. Never
  route a dirty Inspector by kind alone.
- [`Editor.change`](../../../editor/editor.blood) rejects changing presets
  with an Inspector or music draft, open take or review. `Change.Preset`
  replaces roots and panel IDs. Selection, history UI, replay, recipients,
  forms, bindings and results reset. Canonical panel changes can also
  reset the graphics camera, Music, Assets or Play. These presets cannot
  implement workspace switching, [S05](assets.md#five-approved-workflows-still-need-editable-sources)
  or the detached editor in UX-046. No integrated workspace switcher,
  named save/update or [template export and import](../../architecture/tooling/personal-layouts.md)
  is established by the built-in presets.

## Detach and return

[`shell`](../../../editor/canvas.blood) declares a standard native window per
root, initial size, 960 × 560 minimum and `.Ask` close. Detach moves the
same panel into a new root. `Root.take` selects a surviving tab and removes
empty groups. [`update`](../../../editor/actions.blood) maps Close on a
secondary window to `CloseWindow` unless launch is busy. It appends **all**
tabs to root 1 group 0, losing origin and activating the last one. Close on
root 1 enters [exit review](../../../editor/exit.blood) even with other roots.
This differs from returning a detached editor to its pane.

The window event clamps size, truncates scale, tracks focus and cancels
a grab or speech on focus loss. It supplies no persisted monitor or work-area
position. [`deliver_focus`](../../../editor/navigation.blood) waits for an
open window and sends `AfterDraw`. Retain the prompt to switch windows
without assuming OS activation. Exercise Close during a pending launch,
multi-tab return, last-window exit and surface loss on device.

## What Zoom proves

[`Editor.zoom_panel` and `Editor.visible`](../../../editor/editor.blood) key an
ephemeral map by root and focused panel. Search exposes Zoom Panel and
Restore Layout. Command-Shift-Option-Z sends `.Zoom`. A focus, tab or root
change can clear the entry. Hidden groups are excluded from layout and
[image synchronization](../../../editor/main.blood). There is no stationary
sibling overlay. Quiet mode suppresses Follow cues and forces instant motion.
The shell exposes no separate fullscreen command. `Quiet` is the closest
existing distraction control. Its coupling to motion and Follow needs
testing against the independent Focus behavior.

[`ZoomModel` and `ZoomFixture`](../../../editor/zoom_tests.blood) compare
two IDs in the map, in-memory layout equality and a pending-request flag.
Four model states, sixteen edges, depth two and the planted revision leak
cover that observation. No focus, saved bytes, draft, composed text, pixels,
divider sizes, OS windows or service traffic are measured. Preserve the
model and add the [rendered witness](../../architecture/tooling/canvas-contract-map.md#zoom-round-trip).

## Persistence and test assumptions

[`profile_key`](../../../editor/profile.blood) hashes the writer, device and
opaque workspace scope with `ichor.profile.v2`. [`Editor.saves`](../../../editor/editor.blood)
uses a separate layout schema **1**. `Layout.saved` drops unpinned panels
unless they carry payload. CRC32, revision checks and `.previous` recovery
are useful. Two text writes do not prove crash atomicity. Reload clears
selection, history UI, replay, recipients and Zoom. It supplies no draft
recovery or transformation into a split tree.

Keep the [profile and rejection cases](../../../editor/layout_tests.blood).
They assume groups 0/1, deterministic numeric allocations, rehoming to group 0,
minimum width rejection and pinned-only restore in a memory filesystem.
Preserve them as legacy inputs alongside the [navigation](../../../editor/navigation_tests.blood)
and [exit](../../../editor/exit_tests.blood) regressions. Extend coverage
to recursive trees, identity-preserving return, native events and damaged
profiles. Keep scene reopen pins, Activity retention, Inspector identity
and [graphics preferences](../../architecture/presentation/presets/inspection.md#workspace-selection)
distinct.

## What survives a process exit

[`Draft`](../../../editor/rpc.blood) holds target, generation, axis, base,
text and trial fields. It has no caret or selection range. [`Session`](../../../editor/client.blood) holds
drafts by panel and the unresolved review in memory. [`Session.install`](../../../editor/recovery.blood)
can clear drafts on project, scene, cursor generation or content change.
`Session.revoke` clears private state. A new session ID during discovery
also triggers teardown and confirmation. [`Editor.exit_prompt`](../../../editor/exit.blood)
warns about discarding edits and losing local recovery details. It reports
an explicitly saved music draft separately.

[`Session.recover` and `Session.accepted`](../../../editor/client.blood)
look up a project edit by its original key and guard cleanup against
further typing. [`read_request`](../../../engine/scene/read.blood) checks
authority, writer, scene and delegated binding where applicable. The
receipt reports the outcome. It cannot reconstruct lost form input.
[`ipc test_lost_reply_crash_and_writer_resume`](../../../integration/ipc_tests.blood)
covers a service crash. It supplies no editor draft checkpoint.

[GUI-LAYOUT-013](../../../PROGRESS/matrix.md#gui-layout-013) needs a
[real process kill](../../architecture/tooling/draft-recovery.md#kill-and-reopen)
with independent checks for missing text, duplicated Apply and disclosure.
Neither UX-054 nor the current exit prompt demonstrates this.
