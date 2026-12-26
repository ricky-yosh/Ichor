# Keep the same Inspector through change

[Approved behavior](../../design/sea-glass-v3.md#approved-behavior) · [Edit contract](canvas-experience.md#inspect-edit-and-recover) · [Tests](workspace-witnesses.md#select-pin-and-resolve)

These are reversible rules for comparing implementations. The protected
target, uninterrupted input and explicit conflict resolution are fixed.

## Place the card

- Use the host pane’s visible client area. Exclude the projected selection,
  other panes, docks, cards, navigation including reveal zones, toolbar,
  status and active controls. Test the entire hit rectangle plus clearance.
  Keep camera transform and zoom unchanged.
- For a clean card, prefer a still-safe manual anchor in this editor.
  Otherwise use the closest clear rectangle to the selection, retaining
  the previous side on ties, then logical end, start, below, above.
  After a manual move keep its anchor for later use. Never reuse an unsafe
  position on a new selection.
- Try full controls, then compact. Measure the minimum in the active
  locale, font and scale from the target label, field and caret, pending
  state, keyboard focus, named controls and a reachable **More** route to
  details and conflict actions. No clipped controls or fixed study width.
  If neither fits, offer Dock, Hide or native Detach through window commands.
- Preview a move by keyboard or pointer. Show an invalid drop over an
  exclusion and the nearest legal alternative. Require explicit placement.
  Escape, capture loss or an invalid drop restores the exact prior bounds.
  Keep the same editor on [dock, float and return](canvas-layout.md#docking-tabbing-floating-and-pinning).

## Hold unfinished input

Keep the field, caret, selection range and scroll stable. Reserve inline
feedback space so validation, pins and incoming edits cannot displace the
field. Never reflow, snap away or chase a moving target mid-edit. If the
selection moves underneath, flag the overlap and offer an explicit move.
If resize or display loss strands the card, keep the draft and expose
**Bring back** and docking from reachable search and keyboard routes.
Preview the repaired position before confirming. Recover the native host
into view independently. Resume clean placement only after resolution.

A clean unpinned Inspector follows the active selection. Editing binds it
to project, scene, identity, generation, property and base, even unpinned.
Changing active pane or unpinning cannot release that binding. Switching,
blur, hide, dock and native Close never submit. Return to the same field on
reactivation. Complete or cancel composition by the input method’s rules
before a transfer that cannot carry it. Block the transfer if text would be lost.

## Resolve the exact change

Compare authorized field paths and values at the observed revisions.
Announce the target and both values in place without taking focus. If
the comparison is incomplete, invalidate the plan and request a fresh
authorized projection. An unrelated revision still invalidates a plan.

- **Use saved** releases just this draft after checking the displayed
  version is current. **Apply mine** requires a fresh plan against that
  version, explicit review and guarded commit. A newer observed save before
  either choice invalidates it. Preserve input and show the new comparison.
  A stale submission cannot write. A lost reply needs [reconciliation](session-design.md#concurrent-edits-undo-and-redo).
- Before a local delete or replacement, identify affected drafts in this
  client’s views for the active profile only. Never enumerate other
  clients’ drafts. Cancel by default. Resolve or explicitly discard each before
  reviewing the destructive edit anew. Never silently discard on approval.
  An external deletion clears selection and disables the old pin and Apply.
  Retain an unavailable draft for comparison or explicit discard only while
  authorized. Purge on [read loss](canvas-layout.md#personal-independence-and-collaboration-boundaries).
  Identical labels or a recycled ID cannot rebind it.

## Edit beside Play

[UI-091 and UX-075](../../design/catalog-activity.md) illustrate a proposed
comparison. Show **Project** values and revision beside **Running** with
its own pinned revision, generation and observation. Refresh read-only
editor overlays only on a frame matching target, revision, generation,
camera and access. Otherwise mark stale. Never paint a project edit over
a world frame or present a draft as observed physics. Mass, transforms,
collisions and logic stay on the run’s inputs. Restart explicitly to
try the edit. Only consumers with a declared [generation adoption](../simulation/integration-workflow.md)
boundary may acquire a new publication there. Keep [world-targeted edits](session-design.md#moving-a-paused-door)
and [isolated proposals](playable-previews.md) on their own routes.

**Proposed GUI-UX-008, GUI-EVENT-013 and SES-SCOPE-008 fixture.**
Extend [`live test_project_and_isolated_run`](../../../integration/live_tests.blood)
on two disposable targets. Use the same build, content, initial scene
(root Position `[12,2,1]`), fixed clock, seed where applicable and `use`
at tick 1. Pin world and private run before editing. Compare at ticks 0
and 1 by source identity, phase, transform, simulation state and input
cursor. Validate each incarnation separately. Keep the control unchanged.

In the other Inspector type 14 for X, cancel, repeat and Apply once before
stepping. Require project X = 14 and the same running inputs and outcomes
as control. Mark the different pins. A second client checks project and
live world, never another writer’s private run. Reopen the world explicitly
from the saved revision, then start a fresh run and verify X = 14. Reject
an old frame. Repeat with denied write and failed publication. Require
no implicit world edit, run reset, write back or mixed generation. Trace
visual leases separately under E2E-RUN-005.
