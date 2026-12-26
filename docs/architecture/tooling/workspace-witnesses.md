# Workspace and Inspector witnesses

[Layout checks](canvas-layout.md#proposed-contract-checks) · [Editor checks](canvas-experience.md#measurement-plan-and-proposed-contract-checks) · [Zoom round trip](canvas-contract-map.md#zoom-round-trip) · [Current gaps](../../design/audit/workspace.md)

Proposed M6 fixtures. Collect [running-app evidence](../../../PROGRESS/evidence.md#ui-acceptance)
on each claimed host. Register exact dimensions and scale. Start at
1440 × 900 logical units, repeat at the supported compact limit and with
enlarged text. Use two displays at different scales for native recovery.
These sizes are test inputs. Test keyboard and pointer independently.

Use two personal workspaces, two independent views of the same scene,
a second principal and an authorized CLI writer. Capture before, in-flight,
after and recovered states. Record IDs, geometry, focus, accessibility tree,
draft and selection, view parameters, event and local revisions and
redacted service observations. Compare real project reads, history,
receipts, world and saved graphics preference before and after. **Zero**
game writes, gameplay input or Undo entries from local actions. Isolate
scripted edits and verify their exact effects separately.

## Split, move and switch

GUI-LAYOUT-001–005/007 · [Panes](../../design/catalog-panes.md) · [Workspaces](../../design/catalog-workspaces.md)

1. Split right then down, nest again and move a tab to a second group.
   Compare UX-038/084/086. Drag a divider to each limit. Check order,
   active IDs, constraints, split sums and unchanged unaffected rectangles.
   Cancel during preview by Escape and capture loss (UX-078). Invalidate
   the destination before drop. Inject a cycle, duplicate ID, orphan,
   nonfinite ratio and impossible minimum separately. No partial publish.
2. Reopen a compatible view, then explicitly duplicate. Change one camera,
   scroll, filter and selection (UX-069). Switch away and back by pointer
   and keyboard (UX-048/052), cancel a switch and fail suspension. Verify
   both independent contexts and the [unfinished Scene and Mesh case](authoring/mesh.md#scene-to-mesh-and-back).
   Check one CLI edit in both views, including a paused cursor after expiry.
   Each resumes on the correct snapshot, with no fork or duplicate effect.
   Repeat with [each approved authoring tool](authoring/README.md#keep-unfinished-work-in-rune).
3. Move just the Rowboat editor to Modeling (UX-050). Require one owner,
   reclaimed space and unchanged active workspace. Visit Modeling.
   Contrast with moving the whole workspace to display B (UX-053).
   Close its window and compare both trees. Repeat after removing the
   origin. Test both actions by keyboard, including cancel and a failed host.
4. Run both [Maximize cases](canvas-contract-map.md#zoom-round-trip).
   A local editor switch cannot load a template or reset a hidden pane.

## Route one command

GUI-CMD-001 · GUI-LAYOUT-005/006/007 · GUI-UX-005/006/008 · GUI-FOUND-001

- **Context.** Start fresh at [UI-101](../../../PROGRESS/matrix.md#design-ui-101).
  Compare [UI-102/103 and UX-045/063](../../design/catalog-panes.md).
  Activate Harbor, Model and Material. Check one toolbar, correct editor
  label and actions. At fixed size and placement its midpoint must equal
  the full client midpoint within half a device pixel for rounding. Require
  zero anchor drift on activation, even with a dock and unequal panes.
  Tab into overflow, return, then switch with a menu pending. Reject a late
  invocation. Focus alone submits nothing.
- **Navigation.** At both widths move between integrated and separate top,
  bottom, left and right placement. Exercise [UX-056–060 and UX-092–094](../../design/catalog-navigation.md),
  overlay and reserved width, edge reveal, enlarged text and two pinned
  Inspectors. Reserve bottom clearance. Reopen each preference. Verify
  compact and expanded bounds, no covered input or hit-through, keyboard
  access to hidden workspaces, overflow filtering and cancel. Preserve
  camera scale, composition and pane tabs. Compare UI-095 on hover and
  keyboard focus. UI-096 lacks a distinct persistent comparison.
- **Shortcuts.** In [native controls](canvas-experience.md#native-shortcuts)
  remap search and Maximize, cancel another change, restart, inspect menu
  labels, unbind and reset. Compare the same action through search, menu,
  pointer and shortcut. Try a collision, explicit reassignment, a reserved
  key, denied command, keyboard layout change and another user. Exercise
  key repeat, duplicate native delivery, an inactive window, IME preedit,
  text editing, a modal and Play. Require one intended action or a
  visible refusal, no stolen text or game input and one-scope Escape.
- **Access.** Verify visible focus, named targets, text equivalents for
  pending and pinned states, announcements, contrast and measured target
  sizes against the registered host criteria. Repeat with platform reader,
  enlarged text, high contrast and keyboard only. Verify top search in
  normal mode and test alternate controls for every drag.
- Cross Focus on/off (UX-068), Maximize, true OS fullscreen and reduced
  motion. Verify OS state, retained signals, no trapped focus, no motion
  when reduced and unchanged settings for each independent toggle.
  Compare the [same primitives](frontend-integration.md#editor-ui-foundation)
  in two workspaces. No restyling of authored content.

## Detach and recover

GUI-LAYOUT-002/008/012/013 · E2E-UI-004 · [UX-044](../../../PROGRESS/matrix.md#design-ux-044) · [UX-046](../../../PROGRESS/matrix.md#design-ux-046) · [UX-077](../../../PROGRESS/matrix.md#design-ux-077)

1. Fail creation before detach. Expect the source intact. Then detach
   a dirty Inspector and separately a viewport. Confirm distinct native
   handles and independent surfaces with OS observations, reclaimed source
   space, same editor ID, target, draft and focus path. Change workspace.
   The detached view remains open. Native Close returns it once at origin.
   Switch back and compare tab neighbors, bounds and text. Repeat after
   explicit redirection, with a collapsed origin branch, with several
   tabs and with removed destinations. Require [safe return](canvas-layout.md#docking-tabbing-floating-and-pinning).
   Restore a schema 1 secondary root with no origin. Start a new draft and
   press native Close. Offer a destination. Cancel and retain the same
   editor and draft. No guessed placement in the first group.
2. Disconnect display B during a frame. Change scale, recreate the window,
   deliver an old callback, then restart. No stale input, lease or frame.
   Verify the other view keeps rendering. Compare visible bounds, repairs
   and legal focus. With no display, defer presentation and recover on
   reconnect. Lose access before first draw. Inspect pixels and semantics
   for protected data, including previously hidden views.
3. Close the last window with a dirty field, a pending Apply, another
   client and a running job, separately and together. Cancel the exit.
   Verify the draft remains. Explicitly resolve dirty input, close and
   reopen. Verify a shared or busy session stays available, pending outcomes
   reconcile once and no draft was silently saved or lost. Exercise explicit session shutdown
   separately. Closing a window gives no extra rights.

## Restore a profile

GUI-LAYOUT-007–012 · [UI-090 and UX-054](../../design/catalog-workspaces.md)

Open clean, schema 1 empty, two-group and multi-root profiles. Check the
[migration](canvas-layout.md#persistence-migration-and-diagnostics) twice.
Include unknown kinds, denied payloads, an interrupted write, damaged
current and previous copies, a newer schema and another same-name project.
Reopen accepted placements, navigation, active tabs and windows without
restoring credentials, temporary overlays or private drafts. Verify safe
fallback, repair and sanitized diagnostics. Switch principal mid-recovery.
No inherited state. Compare **both** reopened working arrangements,
then run the [Debug save, recall and sharing case](personal-layouts.md#compare-two-profiles).
Inspect the files and the recipient’s view.

## Select, pin and resolve

GUI-EVENT-006/008/009/010 · GUI-LAYOUT-005/006 · GUI-UX-002/005

1. Use [R01–R03](../../design/README.md#selection-and-inspector) and
   [S01/S02](../../design/README.md#shared-interactions). Pick and clear
   in 2D and 3D. Compare keyboard and outline. Try overlap, occlusion,
   stale frame and empty space. Require the intended visible identity or
   explicit refusal. Move the selection near each edge before typing.
   Measure zero card overlap where a clear placement fits. Force compact
   mode, docking, hiding and return (UX-061/065/080). Verify unchanged
   camera, accessible details and focus. A cancel cannot commit.
2. [Pin Rowboat](../../design/catalog-inspection.md), select Pier and
   switch tools (UX-064/066). Keep the pinned identity, field text, caret
   and base while editing. Measure zero unsolicited movement during input.
   Unpin with a draft. Protect it before retargeting. Delete and recreate
   the same name (UX-090). Require a cleared selection, no rebound pin
   or late Apply. A background update cannot activate the editor.
3. On a supported numeric field use base 12 and draft 14. Compare a Pier
   update (UX-081), another field, then Sol saving 16 on the same field
   (UI-105, UX-073/091). Repeat with a human writer. Match the [conflict
   presentation](canvas-experience.md#inspect-edit-and-recover). The Mass
   label is illustrative. Take saved, cancel, or reread, plan and explicitly
   review 14 on separate copies. Require zero writes for the first two and
   one receipt for the last. Undo and Redo through authorized history.
4. Race the replan, drop the reply, disconnect and revoke write or read
   separately. Check [reconciliation](session-design.md#concurrent-edits-undo-and-redo)
   and [purge](canvas-layout.md#personal-independence-and-collaboration-boundaries)
   in every view. Run [visible and offscreen agent feedback](canvas-contract-map.md#character-comparison-fixture)
   while composing. No interruption, guessed merge or automatic retry.
