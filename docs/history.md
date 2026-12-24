# Design and review history

Use these records to understand why a check or design changed. Counts,
branch names and results apply to the revisions cited. For current work,
start with [approved decisions](decisions-made/README.md), the
[implementation queue](../PROGRESS/queue.md) or [run records](../PROGRESS/work.md).

## Earlier reviews

| Question | Record |
| --- | --- |
| Why review identity and timing first? | [Early design sequence](architecture/design-sequence.md) · [Architecture precedents](research/architecture-precedents.md), including [Bevy](https://bevy.org/) |
| Which failures shaped the checks? | [Adversarial review](architecture/audit-verdict.md) · [Original inventory](architecture/contract-audit.md) · [Integration gaps](architecture/end-to-end-audit.md) |
| How did the inventory evolve? | [Tracking alternatives](../PROGRESS/research.md) · [Branch comparison](../PROGRESS/readiness-audit.md) · [Alignment review](../PROGRESS/alignment.md) · [Coverage audit](../PROGRESS/coverage.md) |
| Which changes reached the beta? | [Pre-merge branches](../PROGRESS/work.md#branches-before-the-merge) · [Regression fixes and replay witnesses](../PROGRESS/audit-fixes.md) · [Later CI runs](../PROGRESS/work.md#continuous-builds) |

## Superseded guidance

- **Storage and editor.** [Blood bsqlite](decisions-made/native-storage-and-ui.md#project-persistence)
  replaced Turso for local transactions behind the project service.
  [Rune](decisions-made/native-storage-and-ui.md#editor) uses Blood's native
  UI packages. The Rust project in the [panel study](research/editor-panels.md)
  was a design reference. Use
  [task-specific mockups and clips](design/README.md) for current work.
  [Earlier sketches](architecture/tooling/mockups/README.md) explain the
  changes to search placement and automatic panel opening.
- **Testing.** The [Tear plan and its replacement](research/blood-verification.md#does-tear-add-a-required-observation)
  explain the move to Blood. The comparison reviewed Tear's source without
  running Tear against Ichor. The [shell experiment](research/blood-process-probe.md)
  tested reduction. The [Blood harness](../verification/README.md) now
  exercises the real service and CLI clients.
- **Process checks and reports.** The [migration comparison](../PROGRESS/native-parity.md)
  includes retired [Projections reports](../PROGRESS/coverage.md#historical-reporting-scope).
  Use [active selectors](../integration/README.md#selection) and keep the
  [outstanding host pairs](../PROGRESS/native-parity.md#pairs-still-required).
