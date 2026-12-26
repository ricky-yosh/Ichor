# Panes, tabs and windows

[Design index](README.md) · [Editions and limits](revisions.md) · [Workspace decision](../decisions-made/editor-workspaces.md)

Compare UX-043 v2 with UX-089 v3 and UI-102 with UI-103. Native handles, stationary siblings, exact geometry and input routing need separate observations.

The descriptions are observations. Open **scope** for authority, applicable checks and missing evidence.

## Stills

| Reference | What to compare | Coverage |
| --- | --- | --- |
| [UI-060 Two panes](ui-images/panes/ui-060-two-panes-v2.png) | **v2** · Scene and boat share a vertical boundary. | [scope](../../PROGRESS/matrix.md#design-ui-060) |
| [UI-061 Three editors](ui-images/panes/ui-061-mixed-split-v2.png) | **v2** · Scene beside a stacked pair. Compare the two axes. | [scope](../../PROGRESS/matrix.md#design-ui-061) |
| [UI-062 Four views](ui-images/panes/ui-062-four-views-v3.jpg) | **v3** · Right is active with a Maximize hint. [alternative](ui-images/alternatives/panes/ui-062-four-views-study.png) · Earlier grid without that prompt. | [scope](../../PROGRESS/matrix.md#design-ui-062) |
| [UI-063 Pane-local tabs](ui-images/panes/ui-063-local-tabs-v3.jpg) | **v3** · Model and Harbor share a tab strip above the boat. [alternative](ui-images/alternatives/panes/ui-063-local-tabs-study.png) · Tabs over the scene alongside an independent model pane. | [scope](../../PROGRESS/matrix.md#design-ui-063) |
| [UI-064 Split preview](ui-images/panes/ui-064-split-drop-v2.png) | **v2** · An edge target previews a split before release. | [scope](../../PROGRESS/matrix.md#design-ui-064) |
| [UI-066 Maximized view](ui-images/panes/ui-066-restore-v3.jpg) | **v3** · Right fills the workspace with Restore available. [alternative](ui-images/alternatives/panes/ui-066-restore-study.png) · Scene with a split thumbnail. | [scope](../../PROGRESS/matrix.md#design-ui-066) |
| [UI-067 Detached editor](ui-images/panes/ui-067-native-detach-v3.jpg) | **v3** · Separate Inspector with an unsaved draft and return action. [alternative](ui-images/alternatives/panes/ui-067-native-detach-study.png) · Scene and model shown on separate displays. | [scope](../../PROGRESS/matrix.md#design-ui-067) |
| [UI-070 Keyboard pane focus](ui-images/panes/ui-070-key-focus-v3.jpg) | **v3** · An overlay identifies Material in a three-editor split. [alternative](ui-images/alternatives/panes/ui-070-key-focus-study.png) · Numbered pane hints and a shortcut legend. | [scope](../../PROGRESS/matrix.md#design-ui-070) |
| [UI-088 Independent cameras](ui-images/panes/ui-088-cameras-v2.png) | **v2** · The same scene is framed differently across views. | [scope](../../PROGRESS/matrix.md#design-ui-088) |
| [UI-095 Minimal headers](ui-images/panes/ui-095-minimal-headers-v3.jpg) | **v3** · Compare which pane titles and controls remain visible. [alternative](ui-images/alternatives/panes/ui-095-minimal-headers-study.png) · Two editors and a separate property column. | [scope](../../PROGRESS/matrix.md#design-ui-095) |
| [UI-096 Persistent headers](ui-images/panes/ui-103-harbor-context-v3.jpg) | **v3** · The ledger intends persistent headers. The shared JPEG shows titles with Harbor active at one instant. [alternative](ui-images/alternatives/panes/ui-096-persistent-headers-study.png) · Earlier header controls in another split. | [scope](../../PROGRESS/matrix.md#design-ui-096) |
| [UI-102 Model active](ui-images/panes/ui-102-model-context-v3.jpg) | **v3** · Model context at the bottom center of the window. [alternative](ui-images/alternatives/panes/ui-102-model-context-study.png) · Earlier split and tool indicators. | [scope](../../PROGRESS/matrix.md#design-ui-102) |
| [UI-103 Harbor active](ui-images/panes/ui-103-harbor-context-v3.jpg) | **v3** · Same arrangement. The toolbar identifies Harbor. [alternative](ui-images/alternatives/panes/ui-103-harbor-context-study.png) · Earlier mixed scene and model arrangement. | [scope](../../PROGRESS/matrix.md#design-ui-103) |
| [UI-112 Focus mode](ui-images/panes/ui-112-focus-mode-v3.jpg) | **v3** · Scene without surrounding chrome. [alternative](ui-images/alternatives/panes/ui-112-focus-mode-study.png) · Scene retains the toolbar. | [scope](../../PROGRESS/matrix.md#design-ui-112) |

## Motion

| Reference | What to compare | Coverage |
| --- | --- | --- |
| [UX-038 Split across and down](ux-videos/panes/ux-038-across-down-v2.mp4) | **v2 · 7.8 s** · A scene splits beside another editor, then the right side divides again. | [scope](../../PROGRESS/matrix.md#design-ux-038) |
| [UX-039 Drag and dock](ux-videos/panes/ux-039-drag-dock-v1.mp4) | **v1 · 7.8 s** · An editor travels as a preview card, the target highlights, then panes share space. | [scope](../../PROGRESS/matrix.md#design-ux-039) |
| [UX-040 Resize limits](ux-videos/panes/ux-040-resize-v2.mp4) | **v2 · 7.8 s** · Drag a divider toward a limit and compare its constrained resting position. | [scope](../../PROGRESS/matrix.md#design-ux-040) |
| [UX-041 Swap panes](ux-videos/panes/ux-041-swap-v2.mp4) | **v2 · 7.8 s** · A target highlights before two editors exchange positions. | [scope](../../PROGRESS/matrix.md#design-ux-041) |
| [UX-042 Close a pane](ux-videos/panes/ux-042-close-v2.mp4) | **v2 · 7.8 s** · Remove an editor and compare the reclaimed area. | [scope](../../PROGRESS/matrix.md#design-ux-042) |
| [UX-043 Two-pane Maximize](ux-videos/panes/ux-043-two-maximize-v2.mp4) | **v2 · 7.8 s** · Two panes to Scene alone and back. Preserve this v2 case. | [scope](../../PROGRESS/matrix.md#design-ux-043) |
| [UX-044 Tab and detach](ux-videos/panes/ux-044-tab-detach-v3.mp4) | **v3 · 9.5 s** · Select Model, see Detach to window, two frames, then Model inline. [alternative](ux-videos/alternatives/panes/ux-044-tab-detach-study.mp4) · Island and Rowboat tabs plus a floating drag card. | [scope](../../PROGRESS/matrix.md#design-ux-044) |
| [UX-045 Pane focus](ux-videos/panes/ux-045-focus-v3.mp4) | **v3 · 7.56667 s** · Key hints change active pane and toolbar context in a mixed split. | [scope](../../PROGRESS/matrix.md#design-ux-045) |
| [UX-062 Header reveal](ux-videos/panes/ux-062-header-focus-v3.mp4) | **v3 · 7.9 s** · Pane titles and a Model focus hint appear over the mixed split and recede. [alternative](ux-videos/alternatives/panes/ux-062-header-focus-study.mp4) · Different headers and tools around a model selection. | [scope](../../PROGRESS/matrix.md#design-ux-062) |
| [UX-063 One toolbar](ux-videos/panes/ux-063-toolbar-v3.mp4) | **v3 · 6.33333 s** · Harbor, Model and Material change the bottom context in place before Harbor returns. | [scope](../../PROGRESS/matrix.md#design-ux-063) |
| [UX-068 Enter and leave Focus](ux-videos/panes/ux-068-reduce-distractions-v3.mp4) | **v3 · 7.06667 s** · Chrome recedes to the canvas and returns after a second toggle. | [scope](../../PROGRESS/matrix.md#design-ux-068) |
| [UX-069 Change one camera](ux-videos/panes/ux-069-cameras-v2.mp4) | **v2 · 7 s** · Compare the other view while one camera changes. | [scope](../../PROGRESS/matrix.md#design-ux-069) |
| [UX-078 Cancel a move](ux-videos/panes/ux-078-cancel-drag-v2.mp4) | **v2 · 7.8 s** · Drag toward another pane, cancel with Escape and recover the initial arrangement. | [scope](../../PROGRESS/matrix.md#design-ux-078) |
| [UX-079 Reduced motion](ux-videos/panes/ux-079-reduced-motion-v3.mp4) | **v3 · 6.83333 s** · Reduced motion callout, four views, Right maximized, then four views again. [alternative](ux-videos/alternatives/panes/ux-079-reduced-motion-study.mp4) · Rail and split layout with separate reduced-motion callouts. | [scope](../../PROGRESS/matrix.md#design-ux-079) |
| [UX-084 Nest a split](ux-videos/panes/ux-084-nest-v2.mp4) | **v2 · 7.8 s** · Divide a leaf within an existing arrangement and inspect adjacent panes. | [scope](../../PROGRESS/matrix.md#design-ux-084) |
| [UX-085 Equalize sizes](ux-videos/panes/ux-085-equalize-v2.mp4) | **v2 · 7.8 s** · Compare a nonuniform division before and after an equalize action. | [scope](../../PROGRESS/matrix.md#design-ux-085) |
| [UX-086 Merge as tabs](ux-videos/panes/ux-086-merge-v2.mp4) | **v2 · 7.8 s** · Move onto another group and compare the resulting tab strip. | [scope](../../PROGRESS/matrix.md#design-ux-086) |
| [UX-087 Place an asset](ux-videos/panes/ux-087-asset-drop-v2.mp4) | **v2 · 7 s** · Move a buoy from the library toward the scene and inspect the placed target. | [scope](../../PROGRESS/matrix.md#design-ux-087) |
| [UX-089 Four-pane Maximize](ux-videos/panes/ux-089-four-maximize-v3.mp4) | **v3 · 7.5 s** · Lower-right pane covers an asymmetric grid and Restore reveals it. Compare geometry independently of the cropped chrome. [alternative](ux-videos/alternatives/panes/ux-089-four-maximize-study.mp4) · Scene, model and material split with Model maximized. | [scope](../../PROGRESS/matrix.md#design-ux-089) |
