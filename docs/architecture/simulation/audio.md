# Audio

Audio is a real-time service connected to, but not executed inside, the world scheduler. Ichor owns the stable audio graph, voice lifecycle, asset identity, spatial contract, and diagnostics; a replaceable backend handles mixing and device output. Runtime commands are batched across a bounded thread boundary, with null and offline modes for headless work.

The callback path must stay real-time safe, and long assets must support streaming. Games can build audio behavior in code while the engine leaves room for data-authored adaptive workflows. See the [audio subsystem research](../../research/subsystems/devices/audio.md) for library and middleware comparisons, performance/portability notes, Blood gates, and open questions.

[Compose and revise music](../tooling/music-authoring.md) ·
[Design and audition a sound](../tooling/sound-design/README.md).
Both feed versioned products into the audio service. Check
[music in play](integration-workflow.md#missing-end-to-end-checks)
separately from streaming and device recovery.
