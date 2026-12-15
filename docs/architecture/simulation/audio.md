# Audio

Audio is a real-time service connected to, but not executed inside, the world scheduler. Ichor owns the stable audio graph, voice lifecycle, asset identity, spatial contract, and diagnostics; a replaceable backend handles mixing and device output. Runtime commands are batched across a bounded thread boundary, with null and offline modes for headless work.

The callback path must stay real-time safe, and long assets must support streaming. Games can build audio behavior in code while the engine leaves room for data-authored adaptive workflows. See the [audio subsystem research](../../research/subsystems/devices/audio.md) for library and middleware comparisons, performance/portability notes, Blood gates, and open questions.

[Design a sound, audition it and use it in a game](../tooling/sound-design/README.md)
