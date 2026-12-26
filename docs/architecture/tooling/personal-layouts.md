# Reopen, recall or share a layout

[Decision](../../decisions-made/editor-workspaces.md) · [Profile owner](canvas-layout.md#persistence-migration-and-diagnostics) · [Workspace references](../../design/catalog-workspaces.md) · [Current reducer](../../design/audit/workspace.md)

These are reversible implementation choices for GUI-LAYOUT-007/009/010.
They select no storage format. Qualify them with real profiles and native
windows before claiming support.

## Three different actions

| When | Read | Effect |
| --- | --- | --- |
| Reopen a project | Last complete private session layout for this principal, client and project | Recover permitted windows, workspaces and their current arrangements. Restore neither a named snapshot by default nor a temporary Maximize overlay. |
| Save or recall by name | A local workspace arrangement, e.g. **Debug** | Save a stable ID and revision with pane structure, proportions, tab kinds, active slots and eligible private view references. Save As creates another entry. Only explicit Update replaces the chosen revision. |
| Share a template | A reviewed structural projection of a named revision | Export a separate immutable, versioned file on user request. No upload, live link, project edit or recipient change. The recipient previews and imports a local copy before choosing Apply. |

Treat a layout name as a label. Save As, rename and import require a
distinct local name. On collision ask for a different name or cancel.
Only Update can overwrite, after confirmation by ID and revision. Moving a divider, closing a window or recalling
Debug cannot update the named copy. Renaming or removing that copy leaves live
views intact. Sharing again creates a new export. A delivered file cannot be
recalled by changing a grant. Never put secrets in it.

## Validate before applying

- Build the shared projection from an allowlist. Include schema, reviewed
  author alias and template label, opaque source project and generation
  scope, required capabilities, redaction summary, registered shareable
  pane kinds, tab order, split axes, proportions and active slots. Use
  file-local references. Preview exactly what leaves the device. Block
  export when disclosure is denied or a required field cannot be made safe.
- Exclude machine and display IDs, paths, credentials, grants, project and
  asset data, private names, targets, pins, cameras, history, cursor and
  focus paths, drafts, opaque payloads, commands, keymaps and preferences.
  Prefer unbound slots to leaking what someone was inspecting.
- Treat imported data as untrusted. Bound size, depth and nodes before
  allocation. Validate version, references and tree. Reject unknown fields,
  executable content, cycles or invalid geometry without publishing. Report
  scope mismatch before import. Allow cancellation or explicit structure-only
  repair. Never resolve targets by name. Show unsupported kinds as inert
  placeholders and omit denied detail. Report repairs before confirmation.
- On Apply, recheck profile, permissions, local revision and current view
  identities. Reuse compatible editors once. Allocate fresh IDs for new
  slots. Never steal a detached editor, retarget dirty work or copy pending
  commands. If any view would lose work, keep the old tree and offer review
  or cancellation. Publish one [local transaction](canvas-layout.md#tree-and-invariants)
  only after all hosts can accept the result. Keep navigation preferences,
  shortcuts, Follow, [graphics](../presentation/presets/inspection.md#workspace-selection)
  and project Undo independent.

## Compare two profiles

1. Save **Debug** with Scene, Debugger and Log. Move Log. Restart into that
   later arrangement (UX-054), then explicitly recall Debug (UX-055). Verify
   exact split, tab and focus restoration at fixed dimensions. Change the
   layout again. Check saved bytes before and after Update, a stale Update,
   a rejected Save As collision, removal and interrupted persistence.
2. Put unique synthetic markers in every excluded class. Inspect exported
   fields and bytes. Import as a second principal with fewer grants. Observe
   no marker or active layout change. Apply explicitly. Require fresh IDs,
   unavailable slots where appropriate, zero new grants, no subscription to
   denied data, no job launch and no project write.
3. Repeat with malformed, oversized and newer files, a different generation,
   a removed tool, read loss after review, a dirty view, a missing monitor
   and an interrupted Apply. Check cancellation and explicit repairs. Recover
   one complete arrangement, no partial change or silently updated template.
   Reopen both profiles independently. Sharing and import have no v3 clip.
