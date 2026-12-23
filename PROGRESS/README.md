# Ichor progress

Start with the [decision-to-check guide](decisions.md#approved-decisions),
[generated matrix](matrix.md) and [implementation ledger](implementation.md). The milestones
sequence evidence for the full code-first 2D and 3D engine. They set no
deadline or feature cut.

## Where to look

| Need | Canonical location |
| --- | --- |
| What is agreed, what still needs a decision and what changed since earlier audits | [Decisions](decisions.md) · [Alignment findings](alignment.md) · [Coverage](coverage.md) |
| Which capabilities are planned and which checks cover them | [Capability registry](capabilities.json) · [generated matrix](matrix.md) |
| Where each check has code, a test or a remaining gap | [Implementation references](implementation.md) · [Integration work](work.md) |
| How to choose tests and replay failures | [Verification strategy](../docs/architecture/tooling/verification-design.md#choosing-a-test) · [Regression evidence](evidence.md#reproduce-a-failure) |
| How to run process checks and which host pairs remain | [Native drivers](../integration/README.md) · [Migration evidence](native-parity.md) |
| What to measure before promoting an uncontracted candidate | [Scope and profile review](scope-review.md) |
| What implementation work depends on what | [Implementation queue](queue.md) · [Milestone dependency map](milestones.md) · [gate registry](gates.json) |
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
- The [implementation ledger](implementation.md) records links to code and test declarations. Keep integration observations in the [work log](work.md). Derive verified results from the approved scope and immutable run records for the exact profile and build.

### Baseline status

Development is underway. The [matrix](matrix.md) shows which owner checks have
a direct implementation and test reference (`recorded`) and which still have
only related examples (`pending`). Even a direct reference can cover a small
part of a contract. Neither label qualifies a target or closes a milestone.
See [local Blood observations](blood-runs.md) for probe scope and limitations.
Use the [gate registry](gates.json) for profile prerequisites.

## Traceability and future automation

Schema v2 separates non-counting groups, exact contractual leaves, and uncontracted design scope candidates. The architecture remains the authoritative assertion text. A scope candidate records a documented design/research area with no dedicated acceptance contract, not an approved feature or a completed implementation. Its milestone is indicative, not an approved dependency.

The renderer validates unique IDs, owner paths, scope sources, milestone references, and the full canonical inventory. It emits a definition digest and matrix, which are reproducible at the checkout containing this registry and renderer. The baseline commit identifies the architecture corpus, not the revision introducing the tracking tools.

For future evidence, join the exact contract ID to registered fixture/profile and immutable result; derive status, freshness and blockers from the exact tuple. Never infer a pass from a source commit or research document.

## Working with this directory

Humans and agents update the relevant canonical owner document, decision or fixture, then the registry only when its routing/count changes. Use the evidence workflow for actual runs and keep historical results retrievable. Review the changed scope, prerequisite and oracle before accepting a promotion. Never use PROGRESS as a duplicate backlog, a replacement for an ADR, or a place to invent passing evidence.

### Reproduce the inventory and matrix

Update [implementation.md](implementation.md) when a check gains a direct
test, a test moves or its remaining work changes. List each contracted ID
once in its registry group. Share a row only when the code, test and gap
apply to every listed ID. Keep uncontracted candidates in [scope review](scope-review.md).
Regenerate the matrix and queue from the repository root.

```sh
python3 PROGRESS/tools/render.py
python3 PROGRESS/tools/queue.py
```

For a read-only review, run the following checks. The implementation
checker resolves source paths and exact test names in this checkout.
The matrix renderer also checks the ID and group mapping in documentation
copies without engine files. The three validators need only Python.

```sh
python3 PROGRESS/tools/implementation.py
python3 PROGRESS/tools/render.py --check
python3 PROGRESS/tools/queue.py --check
```

With the [Blood workspace](../integration/README.md) ready, run the
regression cases against disposable copies.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test integration/ --tag progress --engine native --timeout 600
```

The renderer also compares the dependency rows in `gates.json`
with the [subsystem map](../docs/architecture/dependencies.md). Update
the map first and refresh those rows from it before rendering. These
checks supply no runtime evidence. See [report scope by revision](coverage.md#report-scope-by-revision)
before comparing the separate Projections checks across branches.

## Inspect canonical contract changes in pull requests

The read-only [comparison](../.github/workflows/contract-projection.yml)
compares the PR merge base to its head with the base revision's definition
and pinned Projections v0.5.0. Its Actions summary gives counts and up to
20 IDs per change type. No report is uploaded by this job.

The [shared parser](tools/contract_definitions.py) reads Markdown under
`docs/architecture/` recursively. It recognizes ID-leading table rows and
bullets (including indented continuations), plus the service table's
second-column IDs. The six listed indexes and `B-*` probes are excluded.
It compares the owner path and definition text for each ID. A moved owner
can count as a modification. The parser includes links in a definition
but does not follow them. It ignores surrounding prose, registry routing
and engine results.

For an eligible same-repository PR to `main`, one bot comment shows the
current comparison status, counts when available, **Files changed** and
the Actions run. **Open interactive report** appears only after approval
and confirmation of the exact head under [PR Artifacts](projections-native.md).
Merging this workflow authorizes no report.

[Disclosure policy](projections-native.md#what-leaves-the-runner) ·
[Offline checks and rollout](projections-native-checks.md)
