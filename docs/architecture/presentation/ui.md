# UI

Ichor needs player-facing UI and developer-facing tools, backed by shared text, layout, rendering, and input foundations where practical. Game UI must support localization, accessibility, focus/navigation, and multiple input devices. Editor UI adds inspectors, asset tools, timelines, logs, and session controls; see the proposed [reactive canvas](../tooling/reactive-canvas.md) for how these tools appear without permanently populated panels. Game UI and personal developer layouts remain separate responsibilities.

In a controlled game run, expose the authorized semantic tree and actions
through the shared session. Keep private editor layout and drafts local to
the [editor](../tooling/canvas-layout.md#personal-independence-and-collaboration-boundaries).
Game tests do not require an editor window.

Compare the [inventory authoring options](../../research/subsystems/presentation/player-ui.md)
and [UI foundations](../../research/subsystems/presentation/ui.md). No widget
model, toolkit or Blood binding is selected.

## Player controls

**Proposed for shipped games.** Ichor routes input per player, manages modal
focus and dispatches typed game actions. Game logic validates the action and
owns the resulting state. Widget authoring, layout and drawing can vary.
Retained controls and immediate-mode functions both qualify if they expose
the same inspectable control IDs, roles, localized labels, enabled states,
bindings, focus and actions. Scope IDs to a live screen instance. A developer
or agent revises the source or layout asset behind a control, then compares
the resulting semantic snapshot.

A passive HUD or projected nameplate can share text and styling without
taking focus. Menus and dialogue choices can claim a focus scope. Route
pointer, keyboard, controller and assistive activation through the same
enabled control. Assign each activation an identity before layout can repeat.
Dispatch once at the [simulation boundary](../simulation/input.md#tick-assignment-and-replay)
and record the assigned action for replay. Drawing never applies an effect.
Tools can drive this path in a controlled run. Normal play needs no RPC.

## One press, one intended action

Planned cases for [SVC-UI-001](../service-contracts.md), tracked under
[M5 player UI](../../../PROGRESS/matrix.md#cap-ui--player-ui-semantic-focus-boundary).
Use the [input fixture](../tooling/agent-ux.md#2d-gameplayui-workflow-agent-ux-2d-gameplay-ui-v1-proposed-fixture-selection)
as a starting point. Keep the simulation running on fixed ticks.

1. Start at 50/100 health with two potions. Bind the same controller button
   to **Use** in the modal inventory and **Wave** in gameplay, with no
   pass-through. Open the inventory with focus on the potion. Select it and move
   focus to Use with a valid navigation action. Check both keyboard and
   controller focus before and after. Tab and directional navigation stay
   inside the modal.
2. Press confirm once. A gameplay consumer independently polls that button
   every tick. Log its result alongside the routed gameplay events.
   Raw diagnostics show the physical press, but gameplay sees neutral.
   Require one accepted action on the selected stack (illustratively
   `UseItem(potion-stack)`), one potion left, health 75 and zero waves.
3. Hold through several ticks and a repeated layout pass. Close the modal
   with a separate Back input while still holding confirm. Keep the consumed
   button masked through release, including any release edge. Require the
   same counts and neutral poll results throughout. On a fresh press after
   release require the poll to report pressed, one Wave event, exactly one
   wave in total and no further use. Replay assigned frames and compare
   the tick trace.
4. Reset for each route. Click Use via pointer hit testing, confirm via
   keyboard focus, or activate the control headlessly by instance and ID.
   Never call the inventory service directly.
   Compare the command and stack ID with
   step 2 and require the same counts and health. Inspect localized label
   and role separately. Hide the focused control and require focus on Close.
   On device loss, cancel capture and check the neutral transition in
   [SVC-INPUT-001](../simulation/input.md#who-owns-a-held-press).

## Same inventory on a terminal

Mount the same authored inventory and bindings on a rotated world panel.
Reset to the two-potion fixture and save the current focus target.
Project the nearest visible panel hit into local layout coordinates. A nearer
opaque wall blocks input even if it has no controls. Click Use behind the
wall and require zero activations. Remove the wall, click again and require the
same command and outcome as the overlay.
In a separate run put the wall back between press and release and require
cancellation. Route non-pointer input only to the active interaction.
On close or removal, discard capture and stale actions and restore the
previous eligible focus target, otherwise the declared fallback or no focus.

## Evidence by profile

Use the same authored inventory for these proposed
[SVC-UI-001](../service-contracts.md) cases. Register each separately if
included in a profile. They do not close the broader text and device gaps.

| Stage | Compare |
| --- | --- |
| M5 semantic | Record action IDs, focus, input frames, polling and authoritative game state for the overlay and terminal. Use declared hit geometry for the occlusion cases without requiring a GPU. |
| M6 rendered | Pair [captures](rendering-design.md#testable-contracts) with action traces. Verify visible occlusion, pointer alignment and text reflow at 200% with long and right-to-left labels. |
| M7 device | On each claimed platform record OS, assistive technology and input route. With a live screen reader, verify spoken selection, quantity, activation and focus return on the overlay and accessible terminal. Neither semantic snapshots nor captures qualify this path. |
