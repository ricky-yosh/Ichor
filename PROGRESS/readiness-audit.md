# Documentation and implementation readiness

**Historical review · 13 December 2026.** The branch names, counts and
open findings below describe that review. Follow the [decision guide](decisions.md)
and [implementation ledger](implementation.md) for current scope.
The [Blood comparison](../docs/research/blood-verification.md) superseded
the Tear plan. Use the [current test policy](../AGENTS.md#model-based-testing)
and [two-client harness](../verification/README.md) for development.
The [workspace decision](../docs/decisions-made/editor-workspaces.md)
and [source audit](../docs/design/audit/README.md) supersede the open
status of personal layout and Zoom below.

## Source comparison

The starting branch `codex/player-ui-actions` at `e7c3935` and GitHub
[`main` at `8d18e89`](https://github.com/ricky-yosh/Ichor/commit/8d18e89130371e911f9b38a96a3c59a4c6b91d4b)
had the same tree (`cc2cc1b`). Local `origin/main` still pointed at `215bc6e`.
The six PRs visible at review were merged. No open PR appeared.

| Evidence | What it establishes |
| --- | --- |
| [#1](https://github.com/ricky-yosh/Ichor/pull/1) and [#2](https://github.com/ricky-yosh/Ichor/pull/2), including review fixes | Scope, control and physics boundaries, proposed engine contracts and the original 223-check tracking baseline. Preserve the M5/M6 and pre-run/post-run approval splits. |
| [#3](https://github.com/ricky-yosh/Ichor/pull/3) and [#4](https://github.com/ricky-yosh/Ichor/pull/4) | Development-only model testing policy and [planned CLI pilot](../docs/architecture/tooling/scene-edit-verification.md). No runner or execution evidence. |
| [#5](https://github.com/ricky-yosh/Ichor/pull/5) and [#6](https://github.com/ricky-yosh/Ichor/pull/6) | [Editor feedback](../docs/architecture/tooling/canvas-events.md#showing-an-accepted-edit) and [player controls](../docs/architecture/presentation/ui.md) have separate proposed tests. |

The available chat includes the sound-authoring request and commit instruction,
lighting and player UI research requests, and the panel and zoom requests.
The workspace brief `Ichor-panel-research.md`, *Ichor editor panels — evidence
and prototype cases* (13 December), includes “Zoom Panel / Restore Layout”.
It is research. Other project chat history could not be retrieved. The public
[Campaign GM architecture](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/41175ceebf244a9f666a094ef75ccb43361c0768/docs/architecture/README.md)
was checked only to distinguish its workflows. No approval is inferred from a
recommendation, branch or missing chat.

## Findings

The [coverage inventory](coverage.md) separates proposed checks from areas
without a contract. "Agreed but missing" below refers to requests to keep a
written proposal. Neither request approved an implementation.

### Scope, gates and evidence

| Classification | Evidence and disposition |
| --- | --- |
| Contradictory or stale | The [project](../README.md) and [design](../docs/README.md) introductions described an engine already built in Blood. The [decision index](../docs/decisions-made/README.md) records intent. Updated both and routed the [progress index](README.md) to the current generated inventory. |
| Contradictory or stale | The starting [coverage review](coverage.md) asked for reference games already named in [game targets](../docs/decisions-made/game-targets.md). Corrected the remaining question to [which scene first](../docs/open-questions/scope/first-game.md). |
| Missing acceptance coverage | Seven [open questions](../docs/open-questions/README.md) had records but no milestone references in [the graph](gates.json). Routed scope, ownership, identity and time to M0, shared editing to M3, assets to M4 and platform access to M6/M7. Clarified internal M2 checks versus M3 client tests. |
| Still open | [M0](milestones.md#dependency-dag) needs a first scenario, intended target, scoped P0 reviews and a signed-off evidence plan. [Blood probes](../docs/research/blood.md) and target qualifications remain incomplete. |
| Missing acceptance coverage | The [gate registry](gates.json) named P1.4a/b without listing both approval artifacts. Recorded the [#2 review resolution](https://github.com/ricky-yosh/Ichor/pull/2#discussion_r4868135996) at M7 and M8. M1 now calls out the [Q1 package manifest](../docs/architecture/delivery/qualification-design.md#qualification-ladder) in the B-01 evidence. |
| Missing acceptance coverage | [The renderer](native/render.blood) hashes contract text but cannot detect changes to linked fixture steps alone. [Evidence registration](evidence.md#evidence-record) now calls out those inputs explicitly. No manifests are registered. |
| Contradictory or stale | [Game workflows](../docs/architecture/game-development-workflows.md) still described historical totals and required every probe for any claim. Linked current owners and scoped prerequisites. [Performance](../docs/architecture/performance-design.md#reference-budget-worksheet) no longer requires a display goal for simulation-only profiles. |
| Missing acceptance coverage | The review identified 39 areas without dedicated checks. See the [later inventory](coverage.md) and [proposed comparisons](scope-review.md#scope-review). A passing boundary check would still leave the wider behavior open. |
| Still open | Five target families and the performance budget lack [profile evidence](scope-review.md#missing-profile-evidence). An approved workload, thresholds, target access and measured results are still needed for the selected claim. |

### Shared control and editor

| Classification | Evidence and disposition |
| --- | --- |
| Contradictory or stale | M3 explicitly permits headless work but the starting matrix placed GUI/CLI convergence there. Moved SES-CONVERGE-012 to M6 and separated [job identity, publication and presentation fixtures](../docs/architecture/tooling/agent-contract-map.md#control-fixtures-by-profile). Refreshed the [Tear inventory](https://github.com/ricky-yosh/Ichor/blob/2d46f84ea4e816039e2ba5431faca3e7418db1ad/docs/architecture/tooling/tear-scene-edits.md) after #4. |
| Missing acceptance coverage | [Session retries](../docs/architecture/tooling/session-design.md#mutations-and-retries) distinguish durable project outcomes from volatile sessions. Aligned SES-RETRY-006, SES-CONFLICT-005 and SES-CURSOR-021 with restart, authorized path disclosure and duplicate delivery cases. |
| Contradictory or stale | [Frontend integration](../docs/architecture/tooling/frontend-integration.md) said its four checks were absent, though registered. E2E-UI-001 also consumed the player control check expanded in #6. It now uses editor startup and session checks. Indexed the [player inventory comparison](../docs/research/subsystems/presentation/player-ui.md) separately. |
| Agreed but missing | The requested [Zoom Panel / Restore Layout](../docs/architecture/tooling/canvas-layout.md#zoom-panel--restore-layout) section was in the workspace brief only. Linked the research and proposed an M6 [Scene round trip](../docs/architecture/tooling/canvas-contract-map.md#zoom-round-trip). At that review no shortcut or toolkit was approved. Later decisions cover [Rune](../docs/decisions-made/native-storage-and-ui.md#editor) and [customizable shortcuts](../docs/decisions-made/editor-workspaces.md#owner-clarifications). |
| Contradictory or stale | Earlier [sketches](../docs/architecture/tooling/mockups/README.md) put search at the bottom or implied agent edits opened panels. Marked those details superseded by #5. [Command search](../docs/architecture/tooling/canvas-experience.md#agent-activity) and [edit feedback](../docs/architecture/tooling/canvas-events.md#showing-an-accepted-edit) remain the reference. |
| Still open at review | The [earlier options](../docs/research/editor-panels.md#edits-and-explicit-requests) preceded [object pins, named layouts and default-off Follow](../docs/decisions-made/editor-workspaces.md). See [non-disruptive result review](../docs/architecture/tooling/canvas-events.md#review-a-job-result) for the replacement. |

**Outside Ichor · Missing acceptance coverage.** Campaign GM separately proposes
[draft protection](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/41175ceebf244a9f666a094ef75ccb43361c0768/docs/architecture/sync.md#protect-the-draft)
and [private Follow feedback](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/41175ceebf244a9f666a094ef75ccb43361c0768/docs/architecture/follow.md#gm-only).
Its [J2-L.1 and J2-L.7](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/41175ceebf244a9f666a094ef75ccb43361c0768/docs/architecture/journeys.md#j2-live-comparisons)
are proposed checks for camera stability and projector isolation. The brief's case
would zoom Map, restore a private note at the same caret and leave player
output unchanged. It remains outside Ichor's matrix and would need separate
[Mac and projector evidence](https://github.com/ricky-yosh/ttrpg-gm-campaign-manager/blob/41175ceebf244a9f666a094ef75ccb43361c0768/docs/architecture/display.md).

### Sound, content and release

| Classification | Evidence and disposition |
| --- | --- |
| Agreed but missing | The requested sound plan was committed on local `codex/sound-design` (`d009760`, based on `db51823`) but absent from both starting trees. Restored the [proposal and workflows](../docs/architecture/tooling/sound-design/README.md) and [six planned checks](../docs/architecture/tooling/sound-design/checks.md). The agreement was to document the workflow. No provider, device or runtime design was approved. |
| Missing acceptance coverage | The local sound commit registered `D-SOUND-DESIGN` without routing it to reviews. [M4–M7](sound-design.md) now distinguish imported stems, generation, device playback, panel synchronization and release. Generic asset custody and runtime audio coverage remain separate. |
| Still open | A cue-edit model would extend the [scene pilot](../docs/architecture/tooling/scene-edit-verification.md). [Sound verification](sound-design.md#blood-evidence) now distinguishes this optional extension from the [required tests for covered workflows](../AGENTS.md#model-based-testing) after harness verification. |
| Missing acceptance coverage | The [asset workflow](../docs/architecture/delivery/asset-workflow.md#added-end-to-end-assertions) required paired generated and hand-authored sources outside the owner bullets. Added explicit digest, rights and rejection observations to both paths. Broader custody and variant policy stay open. |
| Duplicated | [Export](../docs/architecture/delivery/distribution.md#export-contracts) reused the file check from [QUAL-09](../docs/architecture/delivery/qualification-design.md#future-contract-tests). Distinguished package contents from installed files. Individual run outcomes now use the [evidence vocabulary](evidence.md#what-a-status-means). |
| Missing acceptance coverage | Save policy was routed only to M8 despite earlier schema and update checks. Routed review to M4 and M7 as well. [E2E-PROD-001](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces) owns progression and backup recovery independently of product migration and replay. |

### Simulation, player UI and rendering

| Classification | Evidence and disposition |
| --- | --- |
| Contradictory or stale | The [dependency map](../docs/architecture/dependencies.md) listed GPU, device clock and rendering without profile limits. Scoped them to the outputs under test and refreshed the matching graph rows. [Offline audio and semantic UI](../docs/architecture/service-contracts.md) can be checked without live devices. |
| Missing acceptance coverage | [Input timing](../docs/architecture/simulation/input.md#tick-assignment-and-replay) called for boundary and clock cases. Made those explicit in [E2E-RUN-001](../docs/architecture/simulation/integration-workflow.md). The [player UI cases](../docs/architecture/presentation/ui.md#evidence-by-profile) now distinguish M5 semantics from M6 text and M7 physical device gaps. |
| Missing acceptance coverage | The [physics decision](../docs/decisions-made/physics-backends.md) requires an intended filtered hit. [PHYS-OBS-001](../docs/architecture/simulation/physics.md#fixture-profile-contracts) now checks which body wins before and after changing the filter, alongside query timing. |
| Contradictory or stale | The rendering overview required a GPU for offscreen capture while qualification allowed an explicitly qualified software renderer. [Presentation modes](../docs/architecture/presentation/rendering.md#presentation-modes) now own that distinction. Neither path has qualified. |
| Still open | Local `codex/lighting-solver-experiments` at `f995272` branched from `215bc6e`. Its [lighting](../docs/research/subsystems/presentation/lighting.md) and [solver-stage](../docs/research/physics/evaluation/stages.md) comparisons were absent on the starting branch. Recovered as research only. No adapter, learned method, GPU path or benchmark outcome is approved. |
