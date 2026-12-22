# Proposed sound checks

[Sound design](README.md) → **Checks** → [Decisions and gates](../../../../PROGRESS/sound-design.md)

Register the [two fixtures](workflows.md) under the [evidence rules](../../../../PROGRESS/evidence.md).
Pin source hashes, recipe revision, content generation, cue and event IDs,
parameter sequence, selection seed/history, build, codec, mixer, sample format,
rate, channel layout and capture range. Compare commands exactly. Use exact PCM
on a qualified repeatable offline profile or preregister alignment, peak and
RMS error tolerances before running. Missing required evidence is incomplete.

| ID | Proposed acceptance condition |
| --- | --- |
| SOUND-001 | Reject a corrupt recording and unresolved rights without adoption. Adopt two cleared stems and save the door. Reopen and recook offline from originals. Require stable cue and layer IDs, editable offsets, gains and fades, and identical pinned product hashes. A missing stem blocks publication without replacing last-good. |
| SOUND-002 | Exercise procedural and optional AI providers separately. For remote generation deny upload and verify zero outbound requests. Cancel a job before adoption and verify no project change. Adopt a cleared result from another job and rebuild with the provider absent. Verify lineage, output digest and attribution survive replacement of the provider. |
| SOUND-003 | Render the two-layer door with no world loaded. Verify [sample offsets](../../simulation/audio.md#trace-a-missing-sound) and gain against the fixture and compare the same cooked dry signal in gameplay. Require one intent per opening transition. Verify local start, stop and lease release separately on a device. Null output cannot pass listening. |
| SOUND-004 | Run the footstep trace in preview and gameplay. Require both takes of each pair before repetition, equal selection traces and the declared unknown fallback. Changing emitter must isolate history. Reject comparisons against an older generation. |
| SOUND-005 | Apply the CLI gain edit with the panel open. Check the committed layer at 13 with Follow on and off, preserve the draft, reject the stale drag and read the human revision 14 via CLI. Complete a revision 12 render late, expire the subscription and resnapshot. No stale playback substitution, duplicate edit, unsolicited sound or focus theft. |
| SOUND-006 | Cold-load both bindings from the release package without source tree, provider access or editor. Verify reachable media hashes, required notices and selected cues. Fail export for missing rights or products. Scan package closure for credentials, generator weights, private prompts and unused takes. |

Reuse [SVC-AUDIO-001/002](../../service-contracts.md) for device loss and
offline mixer behavior, [AG-JOB-001/002](../agent-interface.md) for preview
failure and cancellation, and [session contracts](../session-design.md) for
revision, authorization and recovery. These checks cover their composition.
