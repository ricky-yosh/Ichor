# Creator workflow acceptance plan

All three [product decisions](decisions.md#approved-decisions) are approved.
The [implementation ledger](implementation.md) tracks the implemented
paths and their remaining gaps. The [local runs](work.md) cover typed
scene and replay references, isolated previews, authored music and offline
audio. An unchecked item still needs part of the full acceptance journey.

## Point & Tell

[D-POINT-TELL](../docs/decisions-made/point-and-tell.md) · [Reference and scope](../docs/architecture/tooling/point-and-tell.md)

- [ ] **M3** Run [AG-EDIT-006](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  through the regular CLI and RPC with fixed sample references. Run both
  [orders of correction and apply](../docs/architecture/tooling/point-and-tell.md#floor-to-railing)
  across two clients. Use the plan and direct write paths without a trial,
  microphone or editor.
- [ ] **M5** Produce a real replay with [VER-REPLAY-001/005](../docs/architecture/tooling/verification-design.md#testable-contract-ids).
  Distinguish two emitters, then two events from the same emitter. Verify
  the chosen occurrence. Refuse an obsolete trial after a scope correction.
- [ ] **M6** Run [GUI-UX-009](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  on the railing and the landing. Repeat with typing and speech. Verify
  keyboard correction and denied microphone access. Retain the authorized
  target comparison without raw speech.

## Playable previews

[D-PLAYABLE-PREVIEW](../docs/decisions-made/playable-previews.md) · [Trial lifecycle](../docs/architecture/tooling/playable-previews.md)

- [ ] **M3–M4** Prepare [pure and stale plans](../docs/architecture/tooling/agent-authoring.md#authoring-specific-contracts)
  and pin the base and candidate inputs. These checks cannot demonstrate play.
- [ ] **M5** Run [VER-RUN-004](../docs/architecture/tooling/verification-design.md#testable-contract-ids)
  headlessly against a matched live control. Record tick, save, history,
  product and effect comparisons. Check [admission and late effects](../docs/architecture/tooling/playable-previews.md#admission-and-isolation).
  Exercise [SES-PREVIEW-024](../docs/architecture/tooling/session-design.md#testable-contract-ids)
  from two clients, including stale acceptance, discard races, restart and lost replies.
- [ ] **M6** Play both choices in [GUI-UX-010](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks).
  Inspect the single accepted edit through the CLI and check authorized
  Undo and Redo. Confirm a separate direct edit still needs no GUI approval.

## Music authoring

[D-MUSIC-AUTHORING](../docs/decisions-made/music-authoring.md) · [Composition and handoff](../docs/architecture/tooling/music-authoring.md)

- [ ] **M4** Run [E2E-ASSET-003](../docs/architecture/delivery/asset-workflow.md#editable-game-music).
  Reopen the source, change the ending and compare the two revision manifests
  headlessly. Run the [interrupted cook](../docs/architecture/tooling/song-and-level.md#interrupt-the-cook)
  through direct apply. A tool handoff can supply the source.
- [ ] **M5** Run [E2E-RUN-007](../docs/architecture/simulation/integration-workflow.md#missing-end-to-end-checks).
  Repeat via a private trial. Audition each published product afresh.
  Compare pre-adoption and post-adoption
  triggers and an overlapping leased voice. Pin the offline format,
  timing and signal tolerances before comparing.
- [ ] **M6** Run [GUI-UX-011](../docs/architecture/tooling/canvas-experience.md#measurement-plan-and-proposed-contract-checks)
  with a creator, the chosen tool path and a real listening device.
- [ ] **M7** Cold-load the release package without authoring tools. Repeat
  the completion event and check the chosen product and notices. Remove
  a required product and require export refusal. Reuse [EXPORT-001–005](../docs/architecture/delivery/distribution.md#export-contracts)
  and [release closure](../docs/architecture/delivery/distribution.md#release-closure).

## Evidence gates

- [ ] **M0** Review the [open choices](../docs/research/creator-workflows.md)
  and name intended fixtures. Map [Blood gates](decisions.md#blood-qualification-gates)
  to schemas, isolation, host services, native adapters and replay as applicable.
- [ ] **M7** On each claimed authoring target, repeat the interaction and
  listening cases. Interrupt capture, trial play and playback separately.
  Check recovery or safe refusal without stale bindings, accidental acceptance
  or leaked resources under [QUAL-05–07](../docs/architecture/delivery/qualification-design.md#future-contract-tests).
  Repeat the [competing trial](../docs/research/streaming/pressure.md#competing-trial)
  with real contention on applicable targets. Game package evidence
  cannot qualify authoring tools.
- [ ] **M8** Record outstanding scopes explicitly. Keep [evidence](evidence.md)
  per fixture, target and build.
