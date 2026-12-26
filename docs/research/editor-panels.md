# Editor panels and command search

**Panel research · 13 December 2026.** These P1.1 comparisons predate
the [native Blood UI decision](../decisions-made/native-storage-and-ui.md#editor).
The [workspace decision](../decisions-made/editor-workspaces.md) now settles
object pins, nested splits, window return, Maximize, toolbar placement,
integrated navigation, shortcut customization and explicit layout sharing.
Treat earlier alternatives on those points as historical.
Use the [current editor](../../editor/README.md) and [design references](../design/README.md)
for UI work. Compare the remaining interaction choices against the
[canvas proposal](../architecture/tooling/reactive-canvas.md) and
[accepted-edit feedback](../architecture/tooling/canvas-events.md#showing-an-accepted-edit).

## Discover a tool and keep a useful view

[VS Code’s command palette](https://github.com/microsoft/vscode-docs/blob/4a7b499a600f8cce47dc8703749005c84cf3d8f6/docs/editing/getting-started/userinterface.md#L325-L339) finds actions.
[Godot’s Inspector](https://github.com/godotengine/godot-docs/blob/a272665d44635ec24da0d73835198b3273c58053/tutorials/editor/inspector_dock.rst#L6-L51) filters properties of a selection.
Ask a newcomer to brighten a selected light without naming the Inspector.
Compare the [top search and selection rail](../architecture/tooling/canvas-experience.md#first-open-from-blank-to-useful)
with search alone and persistent columns. Count wrong targets, completion,
time to the right field and canvas space. Known-alias timing alone cannot
answer this. Check that inspecting the light does not frame or edit it.

Try reusing a visible compatible Inspector, then revealing its existing tab
on a human request. Never discard a draft. Compare offering a read-only peek
with asking to open a second view when the first is busy. An Inspector pin,
as in [Unity’s property editors](https://github.com/Unity-Technologies/UnityCsReference/blob/8e8c216c04ca7eea8b7433e800926be39317fd4d/Editor/Mono/Inspector/Core/PropertyEditor.cs#L3111-L3147), can
keep two lights available for comparison. [Pinning and floating](../architecture/tooling/canvas-layout.md#docking-tabbing-floating-and-pinning)
already have distinct meanings. Side-by-side cameras justify an explicit
duplicate. [Agent Activity](../architecture/tooling/canvas-experience.md#agent-activity)
remains a single live list.

## Return to a workspace

[VS Code](https://github.com/microsoft/vscode-docs/blob/4a7b499a600f8cce47dc8703749005c84cf3d8f6/docs/configure/custom-layout.md#L60-L65) remembers arrangements.
[Godot](https://github.com/godotengine/godot-docs/blob/a272665d44635ec24da0d73835198b3273c58053/tutorials/editor/customizing_editor.rst#L80-L125) also saves named layouts.
Compare [personal recovery](../architecture/tooling/canvas-layout.md#persistence-migration-and-diagnostics)
with recalling a named **Debug** layout. Save Scene, Debugger and Log, move
Log, then restart. Expect the last working arrangement. Explicitly loading
Debug should recall the saved copy without running a game. Test monitor
loss, compatible view reuse and cancelling a switch that would hide a draft.
Only **Update Debug** replaces the local snapshot. Godot also records selected
paths. Keep those out of [shared templates](../architecture/tooling/personal-layouts.md).
[VS Code profile export and import](https://github.com/microsoft/vscode-docs/blob/4a7b499a600f8cce47dc8703749005c84cf3d8f6/docs/configure/profiles.md#L134-L165)
shows explicit file transfer and recipient review. Limit Ichor’s export to
safe structural data. It needs neither extensions nor an online service.

[tmux](https://github.com/tmux/tmux/blob/3.5a/tmux.1#L3232-L3235) toggles a pane within a window.
[WezTerm](https://github.com/wezterm/wezterm/blob/e404ea204a8094a27deae186d66c922ba6bb1b72/docs/config/lua/keyassignment/TogglePaneZoomState.md#L5-L7) restores the
previous splits. Test [Zoom Panel / Restore Layout](../architecture/tooling/canvas-layout.md#zoom-panel--restore-layout)
with an accessible remappable shortcut. [VS Code’s keybinding editor](https://github.com/microsoft/vscode-docs/blob/4a7b499a600f8cce47dc8703749005c84cf3d8f6/docs/configure/keybindings.md#L14-L62)
exposes duplicate bindings and reset. Compare [native equivalents](../architecture/tooling/canvas-experience.md#native-shortcuts)
on each host. A key hint cannot establish delivery or IME safety.

[VS Code’s working-copy backup tracker](https://github.com/microsoft/vscode/blob/17baf841131aa23349f217ca7c570c76ee87b957/src/vs/workbench/services/workingCopy/common/workingCopyBackupTracker.ts#L345-L405)
matches backups to editors and can open them inactive with preserved focus.
For Ichor, [authorize first](../architecture/tooling/draft-recovery.md#offer-recovery)
and offer explicit resumption. Opening an editor cannot establish the
outcome of a submitted edit. Test those independently.

## Edits and explicit requests

Ordinary “change the light” work follows the [edit rule](../architecture/tooling/canvas-events.md#showing-an-accepted-edit).
“Show me the Inspector” can direct the user to **Inspect selected**.
An external agent has no authority to operate the GUI. A future suggestion
could offer a local **Show** action subject to current access.

[VS Code tasks](https://github.com/microsoft/vscode-docs/blob/4a7b499a600f8cce47dc8703749005c84cf3d8f6/docs/debugtest/tasks.md#L287-L304) separate reveal, focus and
reuse. The earlier options were Follow-triggered reveals or **Show results
when ready** with one expiring request per person, workspace, session, job
and result kind. Both create a race with later typing or a workspace switch.
The [accepted result policy](../architecture/tooling/canvas-events.md#review-a-job-result)
keeps outcomes available. Start with an explicit read when the user is ready,
without delayed opens. Test discovery and time to review against the
[non-interruption requirements](../architecture/tooling/canvas-contract-map.md#job-results-without-interruption).
Follow starts off and only adds scoped edit feedback.

## What still needs a prototype

The separate Rust project named Rune is a design reference only. It exposes a [split tree](https://github.com/anomalyco/rune/blob/b443c77ec957f0b401152e629067f7f82e307930/crates/rune-headless/src/dock.rs#L1-L11)
and an [application-owned dock](https://github.com/anomalyco/rune/blob/b443c77ec957f0b401152e629067f7f82e307930/crates/rune-kit-core/src/shell/dock.rs#L66-L93). The application
supplies tab grouping and persistence policy. Verify keyboard docking,
focus and input composition, screen readers, mixed DPI, viewport detachment
and restore on each claimed platform. The [Blood probes](blood.md) must
establish builds, lifetime and callback rules, affinity, schemas and native
surfaces. Exercise those checks with the [selected Blood UI](../decisions-made/native-storage-and-ui.md#editor).
