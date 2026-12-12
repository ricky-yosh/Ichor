# Reactive canvas GUI mockups

Static, accessible SVG concepts for the proposed GUI. These are original visual wireframes, not implementation specifications. They contain native text and shapes, no scripts or external assets. The text, timing and geometry are illustrative.

Follow the [Agent Activity walkthrough](../canvas-experience.md#agent-activity)
for interaction details. The top search stays visible. A floating Activity
list is a personal layout choice, separate from a one-change pop-out.

## 1. Quiet Canvas — first launch

![Blank workspace with copyable external-agent onboarding](01-calm-start.svg)

[Open original SVG](01-calm-start.svg). Copying prompts grants no access and starts no process; the command bar discovers typed tools, not conversations.

## 2. Follow — contextual scene

![Scene with recent committed changes and focused inspector](02-reactive-scene.svg)

[Open original SVG](02-reactive-scene.svg). The working indicator is factual job/transaction activity, not an agent thought transcript. The person has already opened the preview and inspector. For hidden targets see the [edit comparison rule](../canvas-events.md#showing-an-accepted-edit). “Pause following” affects presentation only.

## 3. Personal docking — Split Lens

![Pinned scene tree, docked inspector, floating activity and quiet controls](03-personal-docking.svg)

[Open original SVG](03-personal-docking.svg). Personal panels are deliberate, not the first-launch default; quiet mode suppresses transient auto-reveals while preserving pinned views.

## 4. Duplicate view — multi-window

![Two monitors showing independent cameras on the same project and a pinned tab group](04-two-windows.svg)

[Open original SVG](04-two-windows.svg). Window recovery and view duplication are local layout operations. Both views identify the same project revision.

## 5. Open command bar — discover then review

![Expanded command bar with typed operation effects and a separate material edit review](05-command-bar.svg)

[Open original SVG](05-command-bar.svg). The focus ring and read/edit/job labels illustrate navigation; picking a result does not submit a mutation.

## Semantic annotations

These are static images, not executable or keyboard-focusable controls. Their image descriptions are provided by SVG title/description and Markdown alt text. The real semantic tree must expose named buttons/actions and group headings, keyboard equivalents for docking, visible focus, non-color status text, and scalable/high-contrast typography. For example, the welcome order is prompt preview → Copy prompt → next prompt preview → Open → Create → Connect → command bar; the selected project/session identity and confirmation appear before connection. In the command-bar review, search input → results list → selected result → parameter fields → Cancel/Apply is the keyboard path; Escape dismisses and restores prior focus. A pinned panel, tab and floating window each have named local layout actions; selecting them cannot mutate an engine target. See [accessibility and reduced distraction](../canvas-experience.md#accessibility-and-reduced-distraction).
