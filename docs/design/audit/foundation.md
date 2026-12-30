# From the executable to the controls

[Source audit](README.md) · [GUI-FOUND-001](../../../PROGRESS/matrix.md#gui-found-001) · [Interaction acceptance](../../architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)

## What reaches a window

- [`ichoreditor.main`](../../../editor/package.blood) uses `ui`, `ui.app`
  and `ui.desktop` with test-only `verify`. [`main` and `run`](../../../editor/main.blood)
  create one Editor, fork service and audio workers, and drive
  `Runner.next` through [`shell` and `draw`](../../../editor/canvas.blood)
  and [`update`](../../../editor/actions.blood). A local path picker can
  return without a project change. A service reply still needs scope and
  revision checks. Missing primary display exits with an explicit diagnostic.
- The same canvas draws search, identity/status, welcome or active groups,
  review and notices. [`content`](../../../editor/panels.blood) dispatches by
  panel kind. Preserve the disconnected, connecting, pending, uncertain,
  unavailable and retry states. Check empty lists, no matches, changed grants,
  host failure, receipt lookup and dismissal before calling a screen complete.
- [`synchronize`](../../../editor/main.blood) keeps frame and window-handle
  checks around image upload, invalidation and release. Keep old-surface
  rejection. [Scene handles](../../../editor/viewport.blood), the single
  graphics preview, [play](../../../editor/game.blood) and trial images
  have distinct sources. Sharing presentation must preserve their different
  stamps, owners and clocks. A screen capture cannot verify picking.

## Style and reuse

Compare [selection](../README.md#selection-and-inspector),
[context changes](../catalog-panes.md#motion) and
[working drafts](../catalog-inspection.md). The studies foreground the scene
with light chrome, compact labels, restrained teal highlights, outlined
selection and text beside conflict choices. Use these as comparison cues.
The accepted [foundation](../../architecture/tooling/frontend-integration.md#editor-ui-foundation)
requires semantic styling. No exact font, swatch, radius, spacing scale,
glyph library or motion duration was established by the available decisions.

- Rune supplies keyed `View` buttons, labels, fields, rows and scrolling.
  `title` hardcodes 17 semibold. `paragraph` truncates after a UTF-8 boundary
  at 4,096 bytes. `draw` and `start` use `Theme.dark()` directly. `group` sets
  a 1-unit border, 6-unit radius, fixed tab heights and local padding.
  Controls repeat literal gaps, text markers and labels. The inspected
  editor has no common semantic token mapping, icon vocabulary or family
  covering all required states. Changing theme alone would miss these uses.
- [Vector fields](../../../editor/transforms.blood), [Actor inputs](../../../editor/actor.blood)
  and [component data](../../../editor/component_data.blood) all render
  local rows of fields. Preserve numeric bounds, authored swatches, unknown
  data, field identity, read-only policy and reviewed writes when comparing
  reuse. Never recolor the scene, authored color or capture to fit chrome.
- Consolidate repeated view management, review feedback and loading/error
  presentation **after** [view ownership](workspace.md) is clear. Preserve
  revision-specific Apply, denial text and cancellation. The
  [player setup](../../../player/setup.blood) is a separate executable and
  trust boundary. The [in-game UI](../../architecture/presentation/ui.md)
  has its own input policy.

## Keyboard, focus and accessibility

`search_bar` registers Command/Control-K, Command-Shift-Option-Z and Escape,
plus Up, Down and Enter on active search. Five results per page show names
and effects. [`Editor.choose`](../../../editor/editor.blood) acts on the selected
tool after [`matches`](../../../editor/search.blood) ranks names and aliases. No parallel
native menu hierarchy or shortcut editor was found. Compare the fixed
registrations with the [customizable native command path](../../architecture/tooling/canvas-experience.md#native-shortcuts). [`Landing.control`](../../../editor/navigation.blood) resolves controls
again at delivery. [Transient tokens](../../../editor/transient.blood)
scope dismissal and focus return. Check wrong-window, delayed delivery and
lost composition against [game keys](../../../editor/game_view.blood),
[trial steps](../../../editor/trial_panel.blood) and exit cancellation.

[The memory tests](../../../editor/main_tests.blood) use `FakeShell` and
`OutlineText`. The quiet case checks packed accessibility text and focus.
[Activity tests](../../../editor/navigation_tests.blood) check semantic
landing. Neither supplies a physical focus ring, measured contrast, native
IME candidate behavior, announcements or a completed reader journey.
Compare pointer and keyboard through actions and fields, scroll, resize, move,
review, Escape and denied retry at enlarged text and high contrast.
Verify visible focus, names, roles, values and order on each claimed host.

At the [locked Blood revision](../../../package.lock), Rune exposes
[preedit and commit input](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/pkg/ui/window/core.blood#L661-L675)
and a [macOS accessibility bridge](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/pkg/ui/mac/a11y_mac.m).
Run VoiceOver on the application. On Linux,
[`UI_LINUX_A11Y_ENABLED` defaults to zero](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/pkg/ui/linux/shell_linux.h#L44-L46)
and [the capability is guarded](https://github.com/anomalyco/blood/blob/5e39bf1df33b6f948a10ad29dc8060682bf0233d/pkg/ui/linux/shell_linux.c#L2210-L2218).
Check the bridge on a running app and complete [desktop qualification](../../../tools/ci/README.md#linux-desktop-blocker)
before claiming AT-SPI. `WindowInfo` supplies size, scale and focus.
Verify monitor identity, usable bounds, origin, restore, native Close
and fullscreen separately. A platform API or mock host cannot qualify them.
