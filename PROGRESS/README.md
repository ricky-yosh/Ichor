# Ichor progress

Use the [live queue](queue.md#cross-stage-journeys) to pick one workflow
or [stage](queue.md#contracted-work). Its **Coverage** link opens the
exact row in the [matrix](matrix.md), the coverage index for the full
2D and 3D engine. Milestones sequence evidence. They set no feature cut.

## Follow one feature

1. Find the [decision](decisions.md#approved-decisions) and follow the
   matrix owner link. Search that file for the exact ID to read its assertion.
   [Proposals](../docs/architecture/decision-queue.md) and
   [scope candidates](scope-review.md) still need review.
2. For editor work, check [current routes and limits](../docs/design/audit/README.md).
   Open the row's design IDs and any
   [missing states](matrix.md#design-gaps). Starting with an image or clip?
   Use [Design references](matrix.md#design-references) to go back to the checks.
3. Use **code**, **test** and the [ledger](implementation.md#reading-the-references)
   for the named declaration, other cases and remaining work. Check
   [runs](work.md) by ID and scope. Apply the [evidence rules](evidence.md),
   including [UI acceptance](evidence.md#ui-acceptance), before claiming a result.

For example, take **Point & Tell** from the [M6 queue](queue.md#m6).
[GUI-UX-009](matrix.md#gui-ux-009) links [41](matrix.md#design-41) and
[54](matrix.md#design-54) to the [editor assertion](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks).
The [speech test](../editor/speech_tests.blood) covers denied input.
Check the [scene and replay cases](creator-workflows.md#point--tell) too.
A comparison of corrected targets on both clients, real microphone refusal
and matching running-app screenshots still need evidence.

Use the [ledger checks](../docs/architecture/tooling/workspace-witnesses.md#ledger-checks)
to trace an original Sea Glass interaction. For a case without a clip, follow
[private recovery](../docs/architecture/tooling/draft-recovery.md#kill-and-reopen)
from [GUI-LAYOUT-013](matrix.md#gui-layout-013) to [current exit behavior](../docs/design/audit/workspace.md#what-survives-a-process-exit)
and [remaining observations](work.md#sea-glass-reconciliation).

For **Maximize** use the [worked route](../docs/design/audit/README.md#trace-a-change)
from GUI-LAYOUT-014 to both clips and the current model test. The
[reviewed run](work.md#editor-audit) leaves exact native restoration open.

For the [new authoring journeys](../docs/architecture/game-development-workflows.md#authoring-journeys),
start from [18](matrix.md#design-18). [MESH-003](matrix.md#mesh-003)
requires [S05](matrix.md#mesh-workspace-001), including resuming an
unfinished edit beyond the end of the clip.

For a narrow terminal lookup, replace the ID and owner path as needed.

```sh
rg -F GUI-UX-009 PROGRESS/{queue,matrix,implementation,work}.md docs/architecture/tooling/canvas-experience.md
```

## One source of truth per concern

- [Architecture](../docs/architecture/README.md) owns each assertion.
  The [registry](capabilities.json) maps it once. Schema v3 adds ordered
  `surfaces` by group with optional leaf overrides. Use `backend`, `CLI`,
  `GUI` or an empty list for independent infrastructure. A multi-surface
  recorded row names only the surfaces its primary test exercises. To
  route a supplemental test file from the last ledger cell, start its
  link label with `CLI · ` or `backend, CLI · `, for example. The matrix
  labels these files **related** and reserves **ref** for the named test.
- The [catalog](../docs/design/README.md) owns IDs, titles and paths.
  Update `design_references` in the registry once per ID, including studies
  without a contract. Link to the relevant IDs and describe the limit.
  Only cite accepted decisions for the part they establish. Use
  `unillustrated` for missing states. Regenerate both directions together.
  For reference changes follow the [edition and alias rules](../docs/design/revisions.md).
  The [v3 ledger](../docs/design/sea-glass-v3.md) is an immutable input.
  Its two tables supply the atlas-to-clip links. Keep the
  [source map](../docs/design/provenance.tsv) complete.
  [Build the checker](#reproduce-the-inventory-and-matrix) and run
  `"$tools/progress" media` to compare routes, hashes and sizes. Add
  `--decode` with ffprobe, ffmpeg and xmllint to decode stills and clips
  and parse SVG roots. These checks validate the library only.
- [Milestones](milestones.md) and [gates](gates.json) route checks,
  [Blood prerequisites](decisions.md#blood-qualification-gates) and
  [profile approval](decisions.md#pending-decisions). Reuse IDs across
  fixtures. Candidates have indicative stages and own no acceptance IDs.
- [Implementation](implementation.md) records pointers. [Work](work.md)
  records scoped observations. Keep [local probes](blood-runs.md),
  [outstanding host pairs](native-parity.md#pairs-still-required) and
  [formal verification](evidence.md#what-a-status-means) distinct.

[Cross-stage comparisons](queue.md#cross-stage-comparisons) ·
[Control fixtures](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile) ·
[Design and review history](../docs/history.md)

## Reproduce the inventory and matrix

Update [implementation.md](implementation.md) when a check gains a direct
test, a test moves or its remaining work changes. List each contracted ID
once in its registry group. Share a row only when the code, test and gap
apply to every listed ID. Keep uncontracted candidates in [scope review](scope-review.md).
Build the standalone checker from the repository root with
[Blood 0.0.26](../docs/research/blood-setup.md). Keep the binary outside
the product build directory.

```sh
tools=$(mktemp -d)
sh tools/ci/build-tools.sh "$tools" progress
```

After changing the inputs, regenerate the matrix before the queue.
The queue checks the matrix before writing anything.

```sh
"$tools/progress" render
"$tools/progress" queue
```

For a read-only review, run the following checks. The implementation
checker resolves source paths and exact test names in this checkout.
The matrix renderer also checks the ID and group mapping in documentation
copies without engine files. The commands use the current directory
as the checkout root. The tests run from the standalone package.

```sh
"$tools/progress" implementation
"$tools/progress" render --check
"$tools/progress" queue --check
"$tools/progress" media
(cd PROGRESS/native && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native)
```

With the [Blood workspace](../integration/README.md) ready, run the
regression cases against disposable copies.

```sh
ICHOR_PROGRESS_BIN="$tools/progress" BLOOD_NO_VERDICT_CACHE=1 blood test integration/ --tag progress --engine native --timeout 600
```

The renderer also compares the dependency rows in `gates.json`
with the [subsystem map](../docs/architecture/dependencies.md). Update
the map first and refresh those rows from it before rendering. These
checks supply no runtime evidence. [Blood CI](../tools/ci/README.md)
runs them without publishing contract text or posting PR comments.

## Inspect canonical contract changes

The [parser](native/definitions.blood) reads Markdown under
`docs/architecture/` recursively. It recognizes ID-leading table rows and
bullets (including indented continuations), plus the service table's
second-column IDs. The six listed indexes and `B-*` probes are excluded.

Review changes to the owner files alongside the generated matrix and queue.
The definition digest covers the owner path and definition text for each ID,
including links as written. It excludes the linked pages, surrounding prose,
registry routing and engine results. The renderer checks routing separately.
