# What the references establish

[Design index](README.md) · [Scope by ID](../../PROGRESS/matrix.md#design-references) · [Source map](provenance.tsv)

## Authority and limits

Apply the product owner’s current corrections first, then accepted decisions,
then approved studies **within scope**. Use current code and tests to describe
the implementation. Keep unresolved studies exploratory. A later export date
or a newer filename cannot establish approval.

The owner supplied the original [Sea Glass v3 reference patch](sea-glass-v3.md)
after the audit at `8416809`. This copy is unchanged. Read its
[approved behavior](sea-glass-v3.md#approved-behavior) with the
[workspace decision](../decisions-made/editor-workspaces.md). Keep the
[proposed details](sea-glass-v3.md#proposed-details-for-review), example
values, key hints and retake prompts separate from acceptance. Current
owner decisions take precedence. No private chat is needed to use this tree.

The [first catalog](https://github.com/ricky-yosh/Ichor/pull/21),
[authoring decision](../decisions-made/asset-authoring.md) and
[cloud import](https://github.com/ricky-yosh/Ichor/pull/24) have different
scope. Import preserved variants for review.

## Counting and review

- The original 70 IDs include R01–R03, 01–59 and S01–S08. The import adds
  54 UI and 58 UX routes. Two UI records redirect. Original **38** and
  **UX-038** are independent. Keep R01/R02, R03/S01, 25/26, 33/34, 44/45
  and 50/51 together physically with separate assertions.
- 59 + 54 − 2 gives 111 current numbered UI routes. Add three R states and
  subtract two shared files for 112 primary stills. There are also 35 earlier
  comparisons. The stated 95 motion studies cannot be reconciled one to one
  from local names. There are 38 original clips and 58 independent imported
  primaries, plus nine distinct alternatives. No inferred UX-001–037 mapping.
- Review used decoded images, hashes and evenly spaced frames from start
  through intermediate states to end. Full decoding checks file integrity.
  Frames cannot establish real input capture, timing between samples,
  persistence, native window behavior or service outcomes. Compare those in
  [running-app evidence](../../PROGRESS/evidence.md#ui-acceptance).

## Revision rulings

The [replacement table](sea-glass-v3.md#replacement-ledger) specifies 30
motion studies. Its times include chapter cards in a reel. Use the individual
files for frame comparisons. The [atlas](sea-glass-v3.md#atlas-replacements)
names 35 replacements from those studies. The [matrix](../../PROGRESS/matrix.md#design-references)
links each pair both ways. A link records the intended source, even where
the actual still is a variant. See the [originals by hash](provenance.tsv).

- [UI-071](../../PROGRESS/matrix.md#design-ui-071) and
  [UI-100](../../PROGRESS/matrix.md#design-ui-100) intentionally share the
  **separate** workspace strip below search from UX-092. Only the earlier
  UI-100 comparison adds editor tabs below it. UI-101 integrates the tabs.
- [UI-096](../../PROGRESS/matrix.md#design-ui-096) intends persistent headers
  in UX-063 but shares [UI-103](../../PROGRESS/matrix.md#design-ui-103)
  byte for byte. Titles are visible in one Harbor frame. Obtain a distinct
  Always comparison through focus change before visual sign-off.
- [UI-081](../../PROGRESS/matrix.md#design-ui-081) expands the **left** edge
  of UX-059. Use its rail only. Ignore the extra toolbar fragment. Retire
  UI-093/094 in favor of [UI-102/103](catalog-panes.md#stills). Keep
  [UX-093/094](catalog-navigation.md#motion) for dock clearance and bottom tabs.
- [UI-105](../../PROGRESS/matrix.md#design-ui-105) shows the floating
  conflict controls. Compare UX-073 applying 14 with UX-091 taking 16
  while pinned. UX-061 shows a **clean** resize. UX-081 holds a draft
  through a different target’s update. UX-090 covers clean deletion only.
  See [placement, deletion and second saves](../architecture/tooling/inspector-continuity.md).
- UX-075 and UI-091 compare authoring beside a run. Keep the depicted
  [preview update](../architecture/tooling/inspector-continuity.md#edit-beside-play)
  proposed. Approval of explicit Apply gives no authority to rewrite live physics.
- Keep UX-043 v2 for two panes and UX-089 v3 for four. Exclude UX-043 v1
  in the old pilot reel. Missing chrome in a Maximize frame cannot override
  normal search or imply Focus. Older shells, including UX-070/076/090,
  supply behavior only. Use the current toolbar, search, naming and target rules.
- Listed v3 studies replace earlier versions for comparison. Preserve
  distinct [044, 062, 079 and 089](catalog-panes.md#motion),
  [050, 054, 055 and 077](catalog-workspaces.md#motion) and
  [081](catalog-inspection.md#motion) alternatives for history. Retain
  unlisted revisions under their existing IDs.

## Recovery

The [TSV](provenance.tsv) inventories the 282 original media paths and five
architecture SVGs. Each path is repository-relative. Recover any exact
original using its first column at
[the complete import](https://github.com/ricky-yosh/Ichor/tree/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/design).
For example, from a clone with history, use a fresh directory outside the tree.

```sh
git show "d891aebac6355c15b54fa027db44e7ffa3582dac:$original" > "$recovery/file"
shasum -a 256 "$recovery/file"
```

Compare size and SHA-256 to the row. A separate verified local checkpoint
preceded moves. Current links need neither history nor that backup.
**Edition** records the source label, with “loose” and “topic” for undated
exports. **Primary** is a lookup choice. **Shared** serves two assertions.
**Alias** and **duplicate** reuse identical bytes. **Alternative** preserves
a distinct comparison. Only superseded images have no active file.
The [historical diagrams](../architecture/tooling/mockups/README.md)
retain their annotations. No ZIP or separate comparison reel was found.
