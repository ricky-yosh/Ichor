# Audio

**Recommendation for review.** Compare device I/O with higher-level mixing libraries. Keep the real-time callback isolated and assess command latency, underruns, and offline capture.

## Engine capability

Audio is a real-time service connected to, but not executed inside, the world scheduler. The public model should cover asset-backed clips and streams; voices/instances; buses, routing and sends; gain, pan, pitch, looping, fades and scheduling; effects; spatial emitters/listeners; device selection; capture where supported; and lifecycle/error diagnostics. Support both straightforward code-first playback and richer adaptive audio authoring workflows. A game must be able to use Ichor audio without adopting a particular external authoring tool.

Keep stable engine asset identity, graph semantics, voice lifecycle, spatial coordinate conversion, serialization, and diagnostics in Ichor. Backends adapt device output and low-level mixing. Game systems issue batched commands or events; a dedicated audio/render thread consumes bounded command queues. The callback path must avoid blocking, allocation, file access, logging, and unbounded work. Return telemetry through bounded snapshots/events. Provide null and offline-render backends for headless servers, CI, deterministic orchestration tests, and asset validation.

## Reference architectures and reusable implementations

- **miniaudio** is a compact C library with device I/O, decoding, an engine/node graph, effects, spatialization, memory loading and streaming. Its resource manager supports asynchronous decoding partly to keep expensive work off the audio thread. The documented spatial model includes position, orientation/cones, attenuation and Doppler, while advanced HRTF and environmental occlusion are not part of its current high-level spatializer. It exposes transparent structs; isolate that ABI/object layout behind an adapter. [Overview](https://miniaud.io/) · [Manual](https://miniaud.io/docs/manual/)
- **CPAL** is RustAudio's low-level cross-platform I/O abstraction, not an engine mixer. Its published platform matrix spans desktop, Android, Apple mobile, and WebAssembly, with backend-specific requirements and latency choices. The RustAudio ecosystem's own landscape review flags duplex input/output synchronization as a limitation worth checking for microphone/capture use cases. Consider only if Blood's Rust/native interop and target needs fit. [CPAL](https://github.com/RustAudio/cpal) · [RustAudio audio landscape](https://github.com/RustAudio/audio-ecosystem/blob/main/current_audio_landscape.md)
- **Kira** is a higher-level Rust audio engine with static and streaming sound types, nested mixer tracks, effects, parameter tweening and spatial tracks. It is a useful reference for a code-first API and for keeping audio time/automation distinct from frame updates. Its own docs say streaming playback is desktop-only, so it is not automatically a universal backend. [Kira tracks and effects](https://docs.rs/kira/latest/kira/track/) · [Kira sound data](https://docs.rs/kira/latest/kira/sound/)
- **OpenAL Soft** is a mature open-source 3D audio implementation and relevant spatialization/EFX precedent. It represents a stronger low-level spatial API direction than a minimal panner; evaluate current platform/backend and licensing/build constraints before adoption. [OpenAL Soft](https://github.com/kcat/openal-soft) · [Effects extension guide](https://openal-soft.org/)
- **FMOD Studio and Wwise** illustrate a different layer: designer-facing event authoring, adaptive music, mixer snapshots, live iteration/profiling, and project-built banks consumed by runtime APIs. They are proprietary licensed options and should be evaluated as optional integrations, not a dependency or required content workflow. Their tool workflow is also a useful bar for Ichor's own GUI and agent-inspectable audio state. [FMOD Studio](https://www.fmod.com/studio) · [FMOD API guide](https://www.fmod.com/docs/api/core-guide.html) · [Audiokinetic Wwise](https://github.com/audiokinetic/Gyms)

No candidate is selected. A likely evaluation should separate device backend, mixer/graph, codecs/asset pipeline, spatialization/DSP, and authoring integration instead of assuming one library covers every engine responsibility.

## Agent-native development and diagnostics

Expose typed queries for audio devices and capabilities, active voices, asset readiness/streaming state, bus graph and levels, listener/emitter transforms, voice limits/virtualization, underruns, callback timing, and recent errors. Project-level graph edits and runtime controls should flow through the shared authoritative state and schema used by RPC, CLI, and GUI. A development-only CLI can mute, seek, trigger events, render an offline range, or capture a diagnostic trace. Changes made in the GUI must be reflected in the same state visible to agents.

The game runtime must never require a GUI or per-frame tool calls. World-to-audio synchronization should batch changed transforms and listener state per frame/tick. Audio is usually presentation state and cannot be assumed replay-deterministic across devices; replay should preserve event/parameter intent and optionally render through a fixed offline backend for regression checks. Diagnostics should identify the point where sound was dropped, virtualized, late, or unable to load.

## Dependencies and performance

Depends on asset identity/VFS, codec and streaming policy, platform device lifecycle, thread/command-queue facilities, world transforms and coordinate/unit conventions, scheduler integration, simulation replay/event boundaries, and tool schema/state inspection. Avoid coupling the asset system to one audio decoder or requiring sounds to be fully resident. Bound voice counts and graph complexity; define overload behavior (priority, virtualization, reject command, or steal voice) explicitly. Mix at a chosen sample rate/format and resample at controlled boundaries when required. Measure callback deadline misses and underruns on target hardware.

## Recommendations to carry forward

- Define Ichor's graph, voice, asset, spatial, scheduling and diagnostic contracts before selecting an implementation.
- Keep the device/mixer backend behind an adapter, and make a null/offline backend part of the architecture from the start.
- Treat real-time safety, streaming, lifecycle recovery and profiling as core requirements, not performance polish.
- Support runtime-created sound graphs and leave room for data-authored adaptive events. Evaluate open-source and commercial authoring integrations independently from the core runtime.
- Do not commit to HRTF, convolution, capture, or platform-specific latency guarantees until target and quality requirements are explicit.

## Unresolved questions

1. Is microphone/capture and duplex I/O a core engine capability, optional module, or provider extension?
2. Which codec formats and licensing constraints are acceptable for built-in decoding? Which should be user/provider extensions?
3. What are baseline voice count, memory/streaming budgets, callback latency and underrun targets across device classes?
4. Does core spatial audio require only attenuation/panning, or should a higher quality HRTF/occlusion/room model be a required capability? Which of those can be optional plugins?
5. Is an audio designer workflow in the first product surface expected to be event/bank based, graph based, or both? What must remain usable entirely from code and CLI/RPC?
6. How should replay represent event timing when wall-clock audio and simulation time diverge or the output device changes rate?

## Blood gates

The graph contract, thread isolation, tool surface, null backend, and offline-render semantics can be designed now. Backend selection waits for Blood's thread/atomic and callback ABI, C/Rust interop, native library packaging, supported desktop/mobile/web/console targets, and asset/decoder integration capabilities. Some web runtimes require user activation or distinct audio worklet/thread support; device APIs and latency vary by platform. Keep those differences capability-reported rather than pretending all targets are identical.
