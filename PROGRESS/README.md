# Ichor progress

**Design and tracking baseline — not implementation evidence.** Start here when working on Ichor. At `1d82dd3`, the architecture has 223 proposed acceptance contracts and no executed engine tests, approved target profile, or available Blood toolchain evidence. The product goal remains a full, general-purpose 2D/3D code-first Blood engine; the milestone order is a path to evidence, not a feature cut or deadline.

## Where to look

| Need | Canonical location |
| --- | --- |
| What capabilities exist and which requirements/tests cover them | [Capability registry](capabilities.json) · [baseline matrix](matrix.md) |
| What implementation work depends on what | [Milestone dependency map](milestones.md) · [gate registry](gates.json) |
| Which architecture choices are approved; what Blood must establish | [Decision and probe index](decisions.md) |
| How to report implemented/verified/blocked work and qualify a release | [Evidence and maintenance workflow](evidence.md) |
| What was independently audited and what remains | [Coverage audit](coverage.md) |
| Why this tracking model instead of a manual feature checklist | [Research and alternatives](research.md) |

## One source of truth per concern

- Product scope and actual contract text stay in [architecture and decisions](../docs/README.md). A `CAP-*` requirement identifies a capability and its primary contract-owner document and exact ID; it does not copy the assertions.
- The [registry](capabilities.json) is the one maintained requirements-to-contract routing table. Each contracted leaf owns one explicit ID from its owner file, not mentions/examples. The 45 additional scope and profile-evidence candidates own no IDs and require review before becoming acceptance contracts. New or moved IDs must be reviewed and mapped exactly once; cross-domain fixtures may reference the same IDs without counting additional owner contracts.
- Milestones refer to capabilities and progressively scoped fixture gates, not independently maintained feature percentages or dates.
- Decisions remain in [accepted decisions](../docs/decisions-made/README.md) and [decision queue](../docs/architecture/decision-queue.md); Blood probes remain in [research](../docs/research/blood.md).
- Future implementation, fixture manifests and immutable runner records are evidence sources. Generate status from records for the exact profile and build, never manually mark a whole capability passing.

### Baseline status

All 225 contracted leaves across 31 groups are `planned`. See [Debug setup and Copy Diagnostics](../docs/research/debug-and-diagnostics.md) for the latest proposals. No fixture manifest, runner result or verified profile is registered here. Implementation eligibility is blocked by absent B-01/toolchain evidence and unresolved dependent choices (design preparation can proceed); unresolved evidence is a blocker for dependent work, not a failed engine test. No percentage or release date is implied.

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
```

The documentation-only renderer does not execute engine tests. The second command fails on matrix drift. Review parser conventions and inventory changes together; no runtime evidence is created.

## Inspect canonical contract changes in pull requests

[Interactive Pages previews](projections-pages.md) are off pending the
Campaign GM pilot. The current ZIP contains both full snapshots.

The **Ichor contract projection** GitHub Actions report compares the pull
request's merge base with its head. It lists added, modified and removed
canonical contract IDs in the job summary and saves the full comparison, with
both definition texts, as an artifact with the `ichor-canonical-contracts` prefix. Download and
unzip it, then open `canonical-contracts.html` in your browser. The self-contained
page does not require a server; `canonical-contracts.json` is available for tools.
The matrix hash can tell you that a definition changed; this report shows which
one changed, even when the visible matrix row has not moved. It uses the same
parser as the matrix generator. It does not interpret surrounding prose, decide
readiness, or validate that the engine satisfies the contract.

CI runs the Projections 0.5.0 CLI with the **base branch revision's** definition
for both snapshots, a read-only token and no persisted credentials. It reads
Markdown from the compared revisions without running their scripts. The report
starts after the workflow and extractor reach the target branch.

A separate default-branch workflow creates or updates one GitHub Actions bot
comment for eligible same-repository PRs against the default branch. It shows
counts and links to the Actions run and artifact. The publisher checks the
current PR head and reads only the bounded counts in the artifact name. It
skips ambiguous runs and leaves the previous comment in place if a current
report is unavailable. Artifacts expire after 14 days. Use this command to simulate publication locally with
in-memory GitHub responses.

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
