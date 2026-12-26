# Keep editor workspaces personal and the project shared

**Accepted 26 December 2026 · D-EDITOR-WORKSPACES.** Source is the product
owner’s pre-implementation audit instruction, sections 2, 3, 5 and 6.
It resolves the workspace part of [P1.1](../architecture/decision-queue.md).
The [recovered ledger](../design/sea-glass-v3.md#approved-behavior) supplies
approved interactions. Check the [visual limits](../design/revisions.md#revision-rulings)
before using any comparison.

## Decision

- Project → workspaces → panes → tabs → editor. Support nested splits,
  pane-local tabs and independent views. Camera, selection, focus, zoom,
  scroll, navigation placement and arrangement are personal. Let people
  position workspace navigation. No cross-workspace pinning.
- Maximize (the existing Zoom Panel command) overlays one pane while its
  siblings and dividers remain still. Restore the same editors, tabs,
  drafts, focus and exact geometry under unchanged conditions. Keep Focus
  for reducing distractions and OS fullscreen independent of this operation.
- Detach into a native window and reclaim the vacated space. A detached
  editor survives workspace switches. Ordinary window Close returns that
  editor and its draft to its origin unless explicitly redirected. Recover
  safely when an origin, display or permission changes.
- One stationary bottom-centered contextual toolbar per workspace window
  follows the active pane. The floating inspector avoids a visible selection
  without moving the camera and stays still during edits. Support compact,
  docked, hidden and detached use. An inspector pin binds to object identity.
- Protect dirty input. Surface competing human or agent changes to the same
  field. Agent activity must not steal focus, move unrelated cameras or
  replace a selection. Preserve [human control of live edits](engine-control.md), the
  [shared UI foundation](native-storage-and-ui.md#editor) and the
  [five authoring workflows](asset-authoring.md), including unfinished work.

## Owner clarifications

**Accepted 26 December 2026** in the follow-up accompanying the
[original ledger](../design/sea-glass-v3.md). These choices supersede
the open options in the [panel research](../research/editor-panels.md).

- Start with **workspace tabs integrated in the header**. Keep placement
  configurable, including a separate strip, top, bottom and retractable
  sides. Keep top search available in normal mode. Pane tabs are distinct.
- Support personal [named layouts and explicit template sharing](../architecture/tooling/personal-layouts.md).
  Keep last-session restore, recalling a name, sharing and applying an
  import separate. Layouts never grant access or change game state.
- Provide [native, customizable shortcuts](../architecture/tooling/canvas-experience.md#native-shortcuts).
  Preserve visible, keyboard-accessible command discovery and review.
- **Agent Follow starts off.** Keep authorized edits and Activity current.
  Enabling Follow adds scoped feedback. A job result stays available for
  [non-disruptive review](../architecture/tooling/canvas-events.md#review-a-job-result).
  Completion, failure and agent requests cannot open a panel or redirect input.
- Provide [private recovery of unsaved drafts](../architecture/tooling/draft-recovery.md)
  after a crash. Recheck identity and access, then let the user decide
  what to resume. Never apply or resubmit automatically. Keep the project,
  private recovery and shared layout templates separate.

## Consequences

A preset rebuild or an extra toolbar in each pane would make it easier to
reuse the current shell but would disturb working context. Stable identities,
local transactions and native lifecycle recovery now precede visual parity.
Keep one Rune client over the same backend and permissions as the CLI.

Use the [layout contracts](../architecture/tooling/canvas-layout.md) and
[Zoom witness](../architecture/tooling/canvas-contract-map.md#zoom-round-trip).
Revisit host mechanics if accessibility, display recovery or draft safety
fails. [P1.1](../architecture/decision-queue.md) still gates host qualification.
The proposed bindings, breakpoints and storage mechanisms can change after
testing without reopening these behaviors. The decision grants
no approval to incidental graphs, gizmos or snapping controls.
