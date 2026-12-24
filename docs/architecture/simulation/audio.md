# Audio

Audio is a real-time service connected to, but not executed inside, the world scheduler. Ichor owns the stable audio graph, voice lifecycle, asset identity, spatial contract, and diagnostics; a replaceable backend handles mixing and device output. Runtime commands are batched across a bounded thread boundary, with null and offline modes for headless work.

The callback path must stay real-time safe, and long assets must support streaming. Games can build audio behavior in code while the engine leaves room for data-authored adaptive workflows. See the [audio subsystem research](../../research/subsystems/devices/audio.md) for library and middleware comparisons, performance/portability notes, Blood gates, and open questions.

[Compose and revise music](../tooling/music-authoring.md) ·
[Design and audition a sound](../tooling/sound-design/README.md).
Both feed versioned products into the audio service. Check
[music in play](integration-workflow.md#missing-end-to-end-checks)
separately from streaming and device recovery.
For [cinematic cues](../tooling/authoring/cinematics.md#direct-the-boat-shot),
compare sample offsets across camera cuts and repeated auditions.

## Trace a missing sound

**Proposed.** Join the authorized [replay occurrence](../tooling/point-and-tell.md)
to the committed event, play intent, generation, voice decision, dry
render and mix. Distinguish a missing event, a refused or virtualized
voice, masking and device loss. If a stage lacks evidence, say where
the trace ends. A successful intent alone cannot establish audibility.
Keep these bounded test artifacts outside [support reports](../tooling/copy-diagnostics.md#recording-policy).

For the [two-layer door](../tooling/sound-design/workflows.md), use a
60 Hz fixture with a 48 kHz offline mix and a known start sample. At
normal speed the next tick starts 800 samples later. The motor starts
1,920 samples after the latch. Verify the offset in the cue mix with
impulse stems, even across a buffer boundary. Rounding the offset to
whole ticks fails. Pin the product when committing the intent. Hold
its lease until cancellation is acknowledged or the voice drains,
and in either case until the queue and callback release their last use.
Hold a callback across cancellation and check that retirement waits.

Mute only the final bus, then suppress the event in a separate run.
Require matching dry output only in the muted run. Withhold that capture
and require an incomplete comparison. Repeat device loss separately.
