# What the references establish

[Design index](README.md) · [Scope by ID](../../PROGRESS/matrix.md#design-references) · [Source map](provenance.tsv)

## Authority and limits

Apply the product owner’s current corrections first, then accepted decisions,
then approved studies **within scope**. Use current code and tests to describe
the implementation. Keep unresolved studies exploratory. A later export date
or a newer filename cannot establish approval.

The owner’s 26 December 2026 audit request supplies the
[workspace rules](../decisions-made/editor-workspaces.md) and explicit
revision corrections below. The original **Sea Glass v3 studio decision
ledger** and associated private design-studio history were unavailable to
this audit. Reconcile those originals before claiming further approval.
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

- [UI-071](../../PROGRESS/matrix.md#design-ui-071) and
  [UI-100](../../PROGRESS/matrix.md#design-ui-100) share the top-row JPEG
  for UX-092. Only the earlier UI-100 alternative shows the extra tab row.
- [UI-096](../../PROGRESS/matrix.md#design-ui-096) is byte-identical to
  [UI-103](../../PROGRESS/matrix.md#design-ui-103). The image shows Harbor
  active. Request a distinct persistent-header comparison before sign-off.
- The active-pane and repeated toolbars in UI-093/094 are superseded by
  [UI-102/103](catalog-panes.md#stills). Ignore the extra strip fragment in
  UI-081. [UX-093/094](catalog-navigation.md#motion) remain independent.
- Keep the two-pane UX-043 v2 and four-pane UX-089 v3 witnesses. The latter
  also has a mixed-pane alternative. Compare [044, 062, 079 and 089](catalog-panes.md#motion),
  [050, 054, 055 and 077](catalog-workspaces.md#motion) and
  [081](catalog-inspection.md#motion) at the indicated actions. Their
  differences survive the v3 patch. Retain unaffected v1/v2 studies.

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
