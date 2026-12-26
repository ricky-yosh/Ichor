# Ichor • Sea Glass reference patch v3

Design direction for an architecture and documentation audit. These clips simulate interaction. No product behavior has been verified. Apply the approved rules below first, then the revised studies and stills. Use older examples only where they agree. UX numbers and atlas numbers are separate namespaces.

## Approved behavior

**Floating inspector.** Start near the selection in clear space. Treat the selected bounds, toolbar, occupied panes and workspace navigation as exclusions. Preserve camera position and zoom. Use compact controls when space is scarce. Keep a manual position predictable. During unfinished input keep the editor still. A deliberate drag by the user can move the editor without changing its draft. UX-61 shows a width change with a clean inspector. UX-81 holds a dirty field through unrelated activity.

**Docked inspector.** An optional pane owns layout space and uses the same fields as the floating inspector. Support move, resize, float, native detach and hide. UX-65 shows a 14 kg draft through layout changes. UX-80 returns it to the canvas. Floating inside the workspace and opening a native window are distinct operations.

**Target and placement.** Pin binds a specific object or asset identity. Placement is independent. In UX-66 Rowboat RB-07 has mass 12 kg and Lighthouse LT-02 has intensity 5.00. Unpin releases that target. Pier PR-03 is the active selection in the final state. A clean unpinned inspector follows the active selection. A field with a draft keeps its original target, property and text even while another pane is active. Pinning is unnecessary for draft safety.

**Concurrent edits.** UX-64 follows a clean selection, then retains the Rowboat mass draft while Material is active. UX-73 and UX-91 both start at 12 kg with the human typing 14. Sol saves 16 on that very same property. Show the saved value and draft inline without changing keyboard focus, target, camera or pane. UX-73 explicitly applies 14. UX-91 accepts 16 on the pinned inspector. No implicit commit on blur, switch, move, hide or detach. No unsolicited agent panel.

**One toolbar.** Anchor one contextual toolbar at the bottom center of the workspace window, including dock and side rail in the width. Keep the current editor label. Changing active pane may change tools and label, never their anchor. Reserve vertical clearance for bottom navigation. The top command search remains available in normal mode. Integrated tabs are preferred. A separate strip and top, bottom or retractable side navigation remain preferences.

**Native windows.** UX-46 detaches the inspector, reclaims its slot and changes workspace while the detached inspector remains open. Ordinary native Close restores that same pane to its source slot. Returning to Scene reveals its unsaved 14 kg draft. A second detach explicitly docks it left instead. UX-44 covers an editor tab. Preserve camera, zoom, selection, scroll and drafts. No cross-workspace window pin. UX-53 and UX-77 concern an entire workspace and display recovery, a separate scope.

**Maximize.** UX-89 temporarily covers an asymmetric four-view layout from the lower right. Restore reveals unchanged sibling bounds. UX-79 cuts between corresponding states with reduced motion. UX-68 hides workspace chrome for focus. Native OS maximize affects the window only. None of these actions should rewrite the saved split tree.

## Proposed details for review

- Example identifiers, values, copy, keyboard shortcuts, tab symbols, timing, widths and positions are illustrative. The example project is Tidepool with Scene, Modeling and Review. Terrain illustrates overflow. This project label has no menu chevron.
- Prefer the nearest free rectangle, then compact form. If a resize makes a draft physically unreachable, preserve it and offer explicit recovery. Decide the exact fallback, minimum size and handling of a deliberately overlapping manual placement.
- UX-57 compares overlay and reserved rail space. Neither is mandated as the default. UX-75 illustrates live preview mass updates after Apply. Decide which authoring changes can safely propagate to a running preview.
- Decide fallback destinations when the original split or workspace has been removed, handling of deleted draft targets, and recovery after a second competing save. UX-90 covers a clean deletion only. Confirm behavior with unsaved input before allowing destructive actions.
- Monitor diagrams use illustrative title bars. The OS controls their appearance. Keyboard and preference studies use state changes without a pointer. Other clips use staged cursor paths and cuts. Reflow, timing and physics are conceptual.

## Acceptance checks for the implementation audit

1. Record pane identity, selected object ID, camera transform, draft string, caret and focus owner. Repeat the UX-64 and UX-46 paths with an incomplete decimal. Verify no write, retargeting or lost caret. Confirm the previous layout reclaims space and only one copy of the pane exists.
2. Interleave a saved agent change with input. Verify both values and target are announced without focus transfer. Check each resolution once, including a fresh change before Apply. Ensure the old saved value cannot silently overwrite the newer one.
3. At narrow and wide widths test all rail edges, overlay and reserved space, keyboard-only navigation, enlarged text and two pinned inspectors. Check toolbar midpoint against the whole window. Check selected bounds against the initial inspector and confirm unchanged camera scale.
4. Test explicit redock, Close with inactive source workspace, monitor loss and reopening. Compare every pane rectangle, view state and selection before and after restore. Confirm independent camera states while edits to shared data propagate.
5. Provide visible focus, textual pending and pinned states, named controls, keyboard alternatives to dragging and cancellable movement. Verify reduced motion reaches the same layout without travel. Verify screen reader announcements, contrast and target sizes in the actual implementation.

## Legacy references

Keep UX-43 v2 for the simple two-pane overlay. Retire UX-43 v1 inside the first pilot reel and archive. Use UX-89 for four panes. Retire atlas 93 and 94 as toolbar options in favor of stills 102 and 103. This does not retire UX-93 or UX-94. Atlas 81 is an expanded companion to the left edge in UX-59. Atlas 105 uses the floating variant of the common conflict controls. Earlier shell variants, including UX-70, 76 and 90, are behavior references only. Apply the v3 toolbar, search, naming and target rules throughout. Unlisted studies retain their original IDs. This patch leaves the original files intact.

## Editable retake prompts

**Draft continuity.** Show Tidepool in 16:9 with warm ivory chrome, dark pine type and muted teal focus. Select [target ID] in Harbor. Type [draft] into [field] with [saved value]. Switch to [pane], detach the inspector and switch workspace. Keep one visible draft at the same target. Close the OS window and return to Scene. Hold the restored field. Preserve camera and selection.

**Concurrent change.** In the same shot have Sol save [agent value] to the identical field. Keep the caret still. Show [draft] and [agent value] in the existing inspector. Explicitly choose [resolution]. No extra chat panel, camera motion or new selection.

**Viewport stress.** Use [rail edge] and [window width]. Open the optional inspector near the white selection brackets, clear of navigation and the centered toolbar. Show compact mode. Maximize [pane] over stationary neighbors and restore precisely. Repeat with reduced motion.

## Replacement ledger

Every UX row replaces the prior clip with that ID in the pilot or v2 package. Times include a 1.3 second chapter card.

Reel | ID | Revised study
--- | --- | ---
0:00 | UX-61 | Narrow the window
0:08 | UX-81 | Place clear of the selection
0:18 | UX-93 | Expand beside the dock
0:25 | UX-65 | Dock, resize, hide and recover
0:37 | UX-80 | Float a draft
0:45 | UX-66 | Pin two targets
0:55 | UX-64 | Keep the original draft
1:07 | UX-73 | Apply the human value
1:18 | UX-91 | Accept the agent value
1:28 | UX-75 | Edit during preview
1:38 | UX-46 | Detach, close and redock
1:55 | UX-44 | Detach an editor tab
2:06 | UX-50 | Move the editor only
2:14 | UX-53 | Move a workspace
2:23 | UX-77 | Recover a display
2:30 | UX-54 | Reopen two layouts
2:40 | UX-55 | Apply a saved template
2:52 | UX-45 | Navigate by keyboard
3:01 | UX-63 | Switch tools in place
3:08 | UX-62 | Reveal pane controls
3:17 | UX-89 | Maximize over four panes
3:26 | UX-79 | Reduce motion
3:34 | UX-68 | Focus mode
3:43 | UX-56 | Expand the rail
3:50 | UX-57 | Overlay or reserve
4:00 | UX-58 | Reveal at the edge
4:07 | UX-59 | Compare four edges
4:18 | UX-92 | Header or second row
4:26 | UX-94 | Bottom navigation
4:33 | UX-60 | Find a hidden workspace

## Atlas replacements

The following still numbers replace the same v2 numbers. The center column identifies the source clip.

Still | Study | State
--- | --- | ---
62 | UX-89 | Four independent viewports
63 | UX-44 | Editor tab group
65 | UX-65 | Dedicated inspector
66 | UX-89 | Maximize over siblings
67 | UX-46 | Independent native window
69 | UX-55 | Save a layout
70 | UX-45 | Keyboard focus
71 | UX-92 | Separate navigation
74 | UX-50 | Editor transfer
75 | UX-53 | Independent displays
78 | UX-55 | Apply a template
80 | UX-59 | Left rail
81 | UX-59 | Expanded left rail variant
82 | UX-56 | Right rail
83 | UX-56 | Expanded right rail
84 | UX-94 | Bottom tabs
86 | UX-58 | Hidden rail
90 | UX-54 | Restored scene
91 | UX-75 | Running preview
95 | UX-62 | Header reveal
96 | UX-63 | Persistent headers
97 | UX-57 | Overlay
98 | UX-57 | Reserved space
100 | UX-92 | Separate strip
101 | UX-92 | Integrated header
102 | UX-63 | Active model
103 | UX-63 | Active harbor
104 | UX-64 | Shared inspector
105 | UX-73 | Local conflict
106 | UX-81 | Everyday workspace
107 | UX-64 | Multi-editor draft
108 | UX-61 | Compact inspector
109 | UX-60 | Overflow
110 | UX-66 | Pinned identities
112 | UX-68 | Focus mode
