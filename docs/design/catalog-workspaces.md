# Workspace lifecycle

[Design index](README.md) · [Editions and limits](revisions.md) · [Workspace decision](../decisions-made/editor-workspaces.md)

Compare [automatic restore, named recall and template sharing](../architecture/tooling/personal-layouts.md) separately. No clip illustrates export or import. Display illustrations need reproduction on real hosts.

The descriptions are observations. Open **scope** for authority, applicable checks and missing evidence.

## Stills

| Reference | What to compare | Coverage |
| --- | --- | --- |
| [UI-069 Save a layout](ui-images/workspaces/ui-069-save-template-v3.jpg) | **v3** · Name a local layout Four views. “Save template” here shows no sharing. [alternative](ui-images/alternatives/workspaces/ui-069-save-template-study.png) · Layout picker with saved entries. | [scope](../../PROGRESS/matrix.md#design-ui-069) |
| [UI-072 Workspace overview](ui-images/workspaces/ui-072-overview-v2.png) | **v2** · Compare several available arrangements before selection. | [scope](../../PROGRESS/matrix.md#design-ui-072) |
| [UI-073 New workspace](ui-images/workspaces/ui-073-create-v2.png) | **v2** · A chooser illustrates creating another workspace. | [scope](../../PROGRESS/matrix.md#design-ui-073) |
| [UI-074 Move between workspaces](ui-images/workspaces/ui-074-move-editor-v3.jpg) | **v3** · Pick a destination for the Rowboat editor. [alternative](ui-images/alternatives/workspaces/ui-074-move-editor-study.png) · Nested destination submenu. | [scope](../../PROGRESS/matrix.md#design-ui-074) |
| [UI-075 Workspaces on displays](ui-images/workspaces/ui-075-displays-v3.jpg) | **v3** · Different views occupy two display frames. [alternative](ui-images/alternatives/workspaces/ui-075-displays-study.png) · Display assignment dialog. | [scope](../../PROGRESS/matrix.md#design-ui-075) |
| [UI-078 Layout templates](ui-images/workspaces/ui-078-templates-v3.jpg) | **v3** · “Layout templates” offers local Apply, Rename and Remove. No export or import. [alternative](ui-images/alternatives/workspaces/ui-078-templates-study.png) · Workspace gallery with preview. | [scope](../../PROGRESS/matrix.md#design-ui-078) |
| [UI-079 Keyboard workspace switch](ui-images/workspaces/ui-079-key-switch-v2.png) | **v2** · A switcher identifies a destination. | [scope](../../PROGRESS/matrix.md#design-ui-079) |
| [UI-090 Session restore](ui-images/workspaces/ui-090-resume-v3.jpg) | **v3** · Four views after reopening. [alternative](ui-images/alternatives/workspaces/ui-090-resume-study.png) · Restore prompt over a previous session. | [scope](../../PROGRESS/matrix.md#design-ui-090) |
| [UI-099 Dense workspace](ui-images/workspaces/ui-099-dense-v2.png) | **v2** · Multiple editors and controls occupy one arrangement. | [scope](../../PROGRESS/matrix.md#design-ui-099) |

## Motion

| Reference | What to compare | Coverage |
| --- | --- | --- |
| [UX-047 Start from a preset](ux-videos/workspaces/ux-047-preset-v2.mp4) | **v2 · 8 s** · Choose an arrangement and inspect the resulting panes. | [scope](../../PROGRESS/matrix.md#design-ux-047) |
| [UX-048 Switch and return](ux-videos/workspaces/ux-048-switch-v1.mp4) | **v1 · 8 s** · Leave the current workspace and return to its layout. | [scope](../../PROGRESS/matrix.md#design-ux-048) |
| [UX-049 Reorder workspaces](ux-videos/workspaces/ux-049-reorder-v2.mp4) | **v2 · 8 s** · A workspace tab moves along the strip and settles at a new index. | [scope](../../PROGRESS/matrix.md#design-ux-049) |
| [UX-050 Move an editor](ux-videos/workspaces/ux-050-destination-v3.mp4) | **v3 · 7.5 s** · Pick Modeling in a dialog. A notice and reclaimed space precede the destination visit. [alternative](ux-videos/alternatives/workspaces/ux-050-destination-study.mp4) · Move submenu with destinations beside the pane. | [scope](../../PROGRESS/matrix.md#design-ux-050) |
| [UX-051 Choose from overview](ux-videos/workspaces/ux-051-overview-v2.mp4) | **v2 · 7 s** · A gallery opens over a layout and a different arrangement becomes active. | [scope](../../PROGRESS/matrix.md#design-ux-051) |
| [UX-052 Switch by keyboard](ux-videos/workspaces/ux-052-keyboard-v2.mp4) | **v2 · 7 s** · A switcher moves the highlight before the workspace changes. | [scope](../../PROGRESS/matrix.md#design-ux-052) |
| [UX-053 Arrange across displays](ux-videos/workspaces/ux-053-multi-display-v3.mp4) | **v3 · 7.16667 s** · The entire Modeling workspace moves to Display 2 and returns. Compare editor-only transfer in UX-050. | [scope](../../PROGRESS/matrix.md#design-ux-053) |
| [UX-054 Reopen the project](ux-videos/workspaces/ux-054-reopen-v3.mp4) | **v3 · 8.5 s** · Scene and Modeling precede Recent projects. Reopen restores Modeling, then Scene with four views. No draft crash is shown. [alternative](ux-videos/alternatives/workspaces/ux-054-reopen-study.mp4) · Review layout, three-workspace recent card and a different restored split. | [scope](../../PROGRESS/matrix.md#design-ux-054) |
| [UX-055 Save and apply layout](ux-videos/workspaces/ux-055-templates-v3.mp4) | **v3 · 10.4 s** · Save Four views locally, change the arrangement and recall the saved grid. [alternative](ux-videos/alternatives/workspaces/ux-055-templates-study.mp4) · Hull review saved, then the workspace template gallery. | [scope](../../PROGRESS/matrix.md#design-ux-055) |
| [UX-077 Lose a display](ux-videos/workspaces/ux-077-unplug-v3.mp4) | **v3 · 6.06667 s** · Display 2 disconnects. Modeling returns to Display 1 with a notice. [alternative](ux-videos/alternatives/workspaces/ux-077-unplug-study.mp4) · Built-in and Studio cards, all-workspaces notice and a different recovered split. | [scope](../../PROGRESS/matrix.md#design-ux-077) |
| [UX-082 Duplicate a workspace](ux-videos/workspaces/ux-082-duplicate-v2.mp4) | **v2 · 9 s** · Duplicate an arrangement and change the framing in one copy. | [scope](../../PROGRESS/matrix.md#design-ux-082) |
| [UX-083 Close and reopen](ux-videos/workspaces/ux-083-reopen-tab-v2.mp4) | **v2 · 8 s** · A workspace disappears from the strip and is reopened. | [scope](../../PROGRESS/matrix.md#design-ux-083) |
| [UX-095 Reset and recover](ux-videos/workspaces/ux-095-reset-v2.mp4) | **v2 · 8 s** · Reset confirmation, changed arrangement and a local undo affordance. | [scope](../../PROGRESS/matrix.md#design-ux-095) |
