# Sound design delivery plan

[Progress](README.md) → [Sound workspace](../docs/architecture/tooling/sound-design/README.md) → [Proposed checks](../docs/architecture/tooling/sound-design/checks.md)

The [integration log](work.md#integration-and-verification) records a local
stems and package check. At `d70a7b8` the [victory checks](work.md#private-trials-and-victory-events)
compared live and saved scene events, rejected damage on the same tick
and exercised a reversible private ending. Those checks covered event
selection and rendered sound data. Device listening and release approval
remain open.

## Beta workflows

The [implementation ledger](implementation.md#cap-sound) links each SOUND
ID to code and a test declaration. The [work log](work.md#music-and-offscreen-editor-checks)
records which checks ran.

- **Edit a cue.** [CLI cases](../integration/audio_package_tests.blood) cover WAV stems,
  rights, candidate cancellation, layer gains and publication. The
  [Music panel](creator-workflows.md#music-authoring) keeps a private edit
  when another writer changes the saved gain. Original WAVs and generated
  sweeps share a review step. Audition individual layers, a loop or the
  full arrangement. A [private ending trial](../engine/audio/README.md)
  can use a verified victory from a current or saved 60 Hz scene.
- **Compare what plays.** [Offline cases](../engine/audio/mixer_tests.blood)
  compare dry samples, door timing and surface-specific footstep choices.
  A [scene event](../engine/gamecode/runtime_tests.blood) can carry an
  optional surface name. The [footsteps example](../docs/examples/footsteps.md)
  carries that choice into the game. In the [process case](../integration/footsteps_tests.blood),
  changing the fallback affects a newly built run. The previous run keeps
  its cue and picture until closed or access ends. Installed gameplay
  resumes the sequence across launches.
- **Play a release.** The [macOS player](../player/README.md#controls-and-sound)
  starts muted. **Sound on** enables linked music and event effects.
  Up to 32 effects from a tick share one mix. Music and tick mixes use
  four playback slots. At capacity the player skips the newest clip and
  keeps earlier clips playing. **Mute** stops active and queued sound.
  [Output checks](../player/sound_tests.blood) exercise overlap and cleanup
  without a listening device. The terminal player runs silently.

## First milestone

For the proposed M5 door fixture, use two approved recordings, M3 editing
and M4 import and cook. Check SOUND-001 and SOUND-003 with the CLI.
Retain the [offline timing and missing-sound comparison](../docs/architecture/simulation/audio.md#trace-a-missing-sound)
separately from hands-on listening, Stop and device recovery. A headless
run covers the offline portion. Generation and the M6 panel are outside
this first fixture.

The wider profile adds SOUND-004 surface selection at M5, SOUND-002
provider checks and SOUND-005 shared editing at M6, then SOUND-006 release
evidence at M7. The [general asset workflows](../docs/architecture/delivery/asset-workflow.md)
also require hand-authored and generated sources. Record their evidence
separately. Graph routing, spatial audio and streaming remain
[scope candidates in the matrix](matrix.md#cap-audio--audiodevice-and-offline-mixing).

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

A dedicated cue model remains an optional extension to the
[scene-edit pilot](../docs/architecture/tooling/scene-edit-verification.md).
Keep regression checks focused on changed behavior, permissions, privacy and
data integrity. Apply the [covered-change policy](../AGENTS.md#model-based-testing)
to each qualified harness.
Run relevant tests for each change to a covered workflow and retain the
[regression evidence](evidence.md#evidence-record) for failures.
Use offline audio and device fixtures for signal and listening checks.

[Next · Register exact fixtures and artifacts](evidence.md)
