# Sound design delivery plan

[Progress](README.md) → [Sound workspace](../docs/architecture/tooling/sound-design/README.md) → [Proposed checks](../docs/architecture/tooling/sound-design/checks.md)

**Planned · execution blocked.** No Blood run, fixture registration, device
qualification or listening result exists. Keep the current audio service
contracts and open graph, spatial and streaming gaps in the [matrix](matrix.md).

## First milestone

Use M3 project editing and M4 import/cook to reach a small M5 door audition.
Require SOUND-001 and SOUND-003 on the two-stem fixture, including a retained
offline [timing and missing-sound comparison](../docs/architecture/simulation/audio.md#trace-a-missing-sound)
and an authorized listener's device playback record. A
headless-only run can report its subset. The first milestone can proceed with
approved imported recordings. The broader profile adds
SOUND-004 surface selection at M5, SOUND-002 provider checks and SOUND-005
shared panel at M6, then SOUND-006 release evidence at M7. Generation is
excluded from the first M4 import and M5 audition fixtures. Primary milestones identify where to assess each check.
Record exclusions before running and keep excluded capabilities planned.

The imported-stems case can run via CLI and does not depend on the M6
panel. It cannot satisfy either [general asset workflow](../docs/architecture/delivery/asset-workflow.md)
on its own. Each of those cases also needs a generated source alongside a
hand-authored one. Record their evidence separately.

## Open decisions

[Music authoring](creator-workflows.md#music-authoring) is already in
scope. Its choice of authoring tools is independent of the cue proposal.

`D-SOUND-DESIGN` groups these questions for review. Resolve only the relevant
choices in each sound fixture manifest. This parallel review adds no mandatory
gate for profiles that exclude sound.

- **Content and rights (P0.5, D-ASSET-POLICY).** Approve cue schema and migration,
  source storage, license reviewer, remote consent and retention rules. Decide
  which generators, formats and effects a profile permits.
- **Shared editing (P0.3, P1.1).** Choose preview permissions, artifact retention,
  device ownership and conflict UX. Keep audition controls personal by default.
- **Runtime (P1.5, P2).** Choose sample clock conversion, selection algorithm,
  voice limits, bus and spatial defaults, cook versus live effects and
  generation adoption boundary. Compare alternatives on both fixtures.
- **Qualification (P1.4a and P1.4b).** Pin target, offline comparator, decode memory,
  preview latency and callback budgets before measurement. Review measured
  results before signoff. No backend, vendor or numerical budget is approved.

## Blood evidence

Follow the [probe plan](../docs/research/blood-experiment-plan.md) and
[milestone dependencies](milestones.md). B-01 must establish a build and
headless launch. B-02 covers buffer ownership and lease teardown, B-04 bounded
handoff and cancellation, B-05 cue schema and typed operations, B-07 file,
local transport and applicable device lifecycle, B-08 timing and numeric
comparison. Require B-03 for foreign codecs, callbacks or DSP and B-06 for
module registration or reload claims. No native binding is assumed.

The [scene-edit pilot](../docs/architecture/tooling/scene-edit-verification.md)
does not cover sound. Rejected cue batches and stale edits are candidates
for a cue-specific Blood model that could reuse the planned harness.
Once qualified, follow the [covered-change policy](../AGENTS.md#model-based-testing).
Run relevant tests for each change to a covered workflow and retain the
[regression evidence](evidence.md#evidence-record) for failures.
Use offline audio and device fixtures for signal and listening checks.

[Next · Register exact fixtures and artifacts](evidence.md)
