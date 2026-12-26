# Reactive canvas GUI mockups

**Early SVG wireframes.** For current UI tasks use the [still and interaction
references for the task](../../../design/README.md) and compare the [running editor](../../../../editor/README.md).
These sketches preserve earlier layout ideas and accessibility notes.
They use native text and shapes without scripts or external assets.
Their timing and geometry are illustrative.

Follow the [Agent Activity walkthrough](../canvas-experience.md#agent-activity)
for interaction details. The top search stays visible in normal mode. Follow is off by default. A floating Activity
list is a personal layout choice, separate from a one-change pop-out.

## Earlier sketches superseded in part by the canvas review

| Original concept | Use today |
| --- | --- |
| [1. Quiet Canvas](01-calm-start.svg) | Follow the [welcome wireframe](../canvas-experience.md#quiet-canvas--welcome) for top search. The bottom command bar in this sketch is outdated. |
| [2. Follow](02-reactive-scene.svg) | The user explicitly enabled Follow and opened the Inspector and Activity. Disregard the automatic-panel caption. Follow the [edit comparison rule](../canvas-events.md#showing-an-accepted-edit). |
| [3. Split Lens](03-personal-docking.svg) | Deliberate personal placement. The automatic-panels caption is historical. Quiet suppresses emphasis. [No mode opens panels automatically](../canvas-events.md#activity-history-and-distraction-policy). Use the same top search as Quiet Canvas. |

## 4. Duplicate view — multi-window

![Two monitors showing independent cameras on the same project and a pinned tab group](04-two-windows.svg)

[Open original SVG](04-two-windows.svg). The pinned-group caption is historical. Follow the
[workspace decision](../../../decisions-made/editor-workspaces.md). There is no
cross-workspace pin. Window recovery and view duplication are local layout operations. Both views identify the same project revision.

## 5. Open command bar — discover then review

![Expanded command bar with typed operation effects and a separate material edit review](05-command-bar.svg)

[Open original SVG](05-command-bar.svg). Follow enabled assumes a prior opt-in. The focus ring and read/edit/job labels illustrate navigation; picking a result does not submit a mutation.

## Semantic annotations

These are static images, not executable or keyboard-focusable controls. Their image descriptions are provided by SVG title/description and Markdown alt text. The real semantic tree must expose named buttons/actions and group headings, keyboard equivalents for docking, visible focus, non-color status text, and scalable/high-contrast typography. For example, the welcome order is prompt preview → Copy prompt → next prompt preview → Open → Create → Connect → command bar; the selected project/session identity and confirmation appear before connection. In the command-bar review, search input → results list → selected result → parameter fields → Cancel/Apply is the keyboard path; Escape dismisses and restores prior focus. A retained Activity view, tab and detached window each need named local layout actions. Selecting them cannot mutate an engine target. See [accessibility and reduced distraction](../canvas-experience.md#accessibility-and-reduced-distraction).
