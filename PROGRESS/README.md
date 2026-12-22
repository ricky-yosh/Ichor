# Ichor progress

Start with the [decision-to-check guide](decisions.md#approved-decisions),
[generated matrix](matrix.md) and [coverage audit](coverage.md). The milestones
sequence evidence for the full code-first 2D and 3D engine. They set no
deadline or feature cut.

## Where to look

| Need | Canonical location |
| --- | --- |
| What is agreed, what still needs a decision and what changed since earlier audits | [Decision status](decisions.md) · [Current coverage](coverage.md) · [Historical findings](readiness-audit.md) |
| Which capabilities are planned and which checks cover them | [Capability registry](capabilities.json) · [generated matrix](matrix.md) |
| What to measure before promoting an uncontracted candidate | [Scope and profile review](scope-review.md) |
| What implementation work depends on what | [Milestone dependency map](milestones.md) · [gate registry](gates.json) |
| How the headless backend and CLIs lead to the editor | [Module map](../docs/architecture/dependencies.md) · [Control fixtures](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile) · [Live editing](../docs/architecture/tooling/canvas-contract-map.md#character-comparison-fixture) |
| How to check Point & Tell, playable previews before committing and music composition | [Approved creator workflows and acceptance checklist](creator-workflows.md) |
| Which traffic warrants a codec trial | [JSON-RPC boundary](../docs/architecture/tooling/session-design.md#control-and-preview-data) · [Dense preview candidate](../docs/research/engine-protocol/transforms/README.md) |
| How to seed disposable tests and preview a local report | [Debug CLI and Copy Diagnostics](../docs/research/debug-and-diagnostics.md) |
| How the first audition differs from full sound authoring | [Sound plan and Blood gates](sound-design.md) |
| How to test a break, support failure and persistent rubble | [Destruction sequence and evidence gaps](destruction.md) |
| Which characters need learned gait, corrections or conventional movement | [Four-way Character Control trial](../docs/research/physics/locomotion/README.md) |
| How to qualify 3D hair motion from one lock to a crowd | [Hair motion sequence and evidence gaps](hair-motion.md) |
| What a portrait and a crowd must demonstrate | [Character shading checklist](character-shading.md) |
| How weather, gameplay visibility and lighting stay consistent | [Atmosphere checklist](atmosphere.md) |
| How to detect missing objects, detail changes and geometry stalls | [Visibility and geometry checklist](geometry.md) |
| When a chunk can be drawn, played and safely unloaded | [World streaming checklist](streaming.md) |
| How swimming, paint and critical cues survive visual changes | [Water and decals checklist](surfaces.md) |
| How to compare particle execution and overdraw | [Emitter and collision checks](../docs/research/rendering-simulation/particles.md#proposed-checks) |
| What every graphics preset must preserve | [Workloads, warnings, lighting and rubble](surfaces.md#checks-before-presets) |
| How saved previews survive restart and preserve gameplay | [Workspace and one-off Final](../docs/architecture/presentation/presets/inspection.md#workspace-restart-and-one-off-final) · [Preset checklist](presets.md) |
| Which architecture choices are approved; what Blood must establish | [Decision and probe index](decisions.md) |
| How to report implemented/verified/blocked work and qualify a release | [Evidence and maintenance workflow](evidence.md) |
| What was independently audited and what remains | [Coverage audit](coverage.md) |
| Why this tracking model instead of a manual feature checklist | [Research and alternatives](research.md) |

## One source of truth per concern

- Product scope and actual contract text stay in [architecture and decisions](../docs/README.md). A `CAP-*` requirement identifies a capability and its primary contract-owner document and exact ID; it does not copy the assertions.
- The [registry](capabilities.json) routes each contracted leaf to one explicit ID in its owner file. Additional scope and profile-evidence candidates own no contract IDs and require review before promotion. Map new or moved IDs exactly once. Cross-domain fixtures can reuse an ID without counting it again.
- Milestones refer to capabilities and progressively scoped fixture gates, not independently maintained feature percentages or dates.
- Decisions remain in [accepted decisions](../docs/decisions-made/README.md) and [decision queue](../docs/architecture/decision-queue.md); Blood probes remain in [research](../docs/research/blood.md).
- Future implementation, fixture manifests and immutable runner records are evidence sources. Generate status from records for the exact profile and build, never manually mark a whole capability passing.

### Baseline status

The [generated matrix](matrix.md) reports current counts. All contract leaves
are planned. No fixture manifest, runner result or verified profile is
registered. M0 design review can proceed. M1 needs an accessible toolchain
and B-01 evidence to exit. [Later stages](milestones.md) depend on the
decisions and probes needed by each profile.

## Traceability and future automation

Schema v2 separates non-counting groups, exact contractual leaves, and uncontracted design scope candidates. The architecture remains the authoritative assertion text. A scope candidate records a documented design/research area with no dedicated acceptance contract, not an approved feature or a completed implementation. Its milestone is indicative, not an approved dependency.

The renderer validates unique IDs, owner paths, scope sources, milestone references, and the full canonical inventory. It emits a definition digest and matrix, which are reproducible at the checkout containing this registry and renderer. The baseline commit identifies the architecture corpus, not the revision introducing the tracking tools.

For future evidence, join the exact contract ID to registered fixture/profile and immutable result; derive status, freshness and blockers from the exact tuple. Never infer a pass from a source commit or research document.

## Working with this directory

Humans and agents update the relevant canonical owner document, decision or fixture, then the registry only when its routing/count changes. Use the evidence workflow for actual runs and keep historical results retrievable. Review the changed scope, prerequisite and oracle before accepting a promotion. Never use PROGRESS as a duplicate backlog, a replacement for an ADR, or a place to invent passing evidence.

### Reproduce the inventory and matrix

From the repository root:

```sh
python PROGRESS/tools/render.py
python PROGRESS/tools/render.py --check
python PROGRESS/tools/test_render.py
```

The first command rebuilds the matrix. For a read-only review run just the
last two commands. They check for matrix drift and exercise the documentation
validator. The renderer also compares the dependency rows in `gates.json`
with the [subsystem map](../docs/architecture/dependencies.md). Update
the map first and refresh those rows from it before rendering. These
checks supply no runtime evidence. For the separate Projections suite,
check [which report workflow applies to your revision](coverage.md#report-scope-by-revision).

## Inspect canonical contract changes in pull requests

Check [report scope by revision](coverage.md#report-scope-by-revision)
first. GitHub `main` uses native PR Artifacts. The older workflows in
this branch keep [Pages previews](projections-pages.md) disabled.
The ZIP and proposed full viewer each contain both snapshots.
**Files changed** opens the current PR diff, which may be ahead of the
last published report head.

The **Ichor contract projection** compares the PR merge base to its head.
The summary gives counts and up to 20 IDs per change type. The
[shared parser](tools/contract_definitions.py) reads Markdown under
`docs/architecture/` recursively. It recognizes ID-leading table rows and
bullets (including indented continuations), plus the service table's
second-column IDs. The six listed indexes and `B-*` probes are excluded.
It compares the owner path and definition text for each ID. A moved owner
can count as a modification. The parser includes links in a definition
but does not follow them. It ignores surrounding prose, registry routing
and engine results.

The `ichor-canonical-contracts` artifact includes self-contained
`canonical-contracts.html` and the comparison in `canonical-contracts.json`.
Both contain PR-supplied text, including unchanged entries. Treat the ZIP
as untrusted input. Inspect JSON as data. Open only locally rebuilt or
otherwise trusted HTML in a browser.

CI runs the Projections 0.5.0 CLI with the **base branch revision's** definition
for both snapshots, a read-only token and no persisted credentials. It reads
Markdown from the compared revisions. The PR job itself is untrusted.
The [Pages publisher](projections-pages.md) uses its own trusted main
revision and never consumes the artifact contents.

A separate default-branch workflow creates or updates one GitHub Actions bot
comment for eligible same-repository PRs against the default branch. It shows
counts and links to the diff, Actions run and artifact. The publisher checks the
current PR head and reads the PR number, attempt and bounded counts from
the artifact name. These inline counts alone do not authorize a page. It
skips ambiguous runs and leaves the previous comment in place if a current
report is unavailable. Artifacts expire after 14 days. Without a Pages
refresh, a sticky comment can outlive the ZIP. The Actions run link remains.
Simulate the publisher locally with in-memory GitHub responses.

```sh
python3 -B -m unittest -v PROGRESS/tools/test_projection_comment.py
```

To try the local historical control with [Projections 0.5.0](https://github.com/githubnext/projections/releases/tag/v0.5.0)
installed, run the following from a checkout containing the reviewed projection
definition. The `--trust` flag permits that local extractor to run; inspect the
definition and its source before using it.

```sh
output="$(mktemp -d)"
projections compare 215bc6e4a72f9cfc54c3cb701f9b28e0a725408e..8d18e89130371e911f9b38a96a3c59a4c6b91d4b \
  -p canonical-contracts --definition-revision working-tree --trust \
  --html "$output/canonical-contracts.html" --json \
  > "$output/canonical-contracts.json"
python3 -B .github/projections/canonical-contracts/summary.py "$output/canonical-contracts.json"
```

This compares the mainline before and after PR #6 landed. It should report only
`SVC-UI-001` modified, with no definitions added or removed.
