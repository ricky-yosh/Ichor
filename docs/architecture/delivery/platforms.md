# Platform model

A target profile names the operating system, CPU and ABI, required host
services, packaging rules and distribution channel. A headless server
can require clocks, storage and sockets without a window, display or
audio device. A desktop editor needs its own [viewport and input evidence](../tooling/frontend-integration.md#blood-dependent-qualification).

Represent platform differences through capability profiles and replaceable adapters. A profile can expose graphics features, texture formats, input devices, storage limits, threading, networking, and lifecycle rules. Engine systems query capabilities or request services through stable interfaces; platform-specific code stays at adapter boundaries. Build/export should report unsupported requirements before producing an artifact.

Keep target families open: desktop, web, mobile, and consoles are all part of the long-term evaluation space. Do not promise a target until Blood's compiler and the relevant SDK/toolchain are available. Console access additionally depends on proprietary SDKs, contracts, and certification and cannot be validated from public sources alone.

## Candidate layers

- **Window/input/audio/device abstraction:** SDL3 is a candidate for broad desktop/mobile support and documents Emscripten builds; its own guide describes many operating systems and consoles, but platform availability does not guarantee Blood binding or licensed SDK access ([SDL overview](https://github.com/libsdl-org/SDL/blob/main/docs/README.md), [install](https://github.com/libsdl-org/SDL/blob/main/INSTALL.md)). Evaluate native platform APIs or another abstraction if SDL's API/FFI, licensing, lifecycle, or target coverage is a poor fit.
- **Graphics:** choose an engine rendering abstraction that can host multiple graphics backends and expose capability tiers. Evaluate wgpu, Vulkan/Metal/D3D/WebGPU native integrations, and vendor SDKs only after Blood interop and required target set are established. Keep public game-facing rendering APIs independent of a specific GPU API.
- **Web:** Emscripten documents distinct constraints for filesystems, graphics, audio, threading, networking, and asynchronous execution ([porting guide](https://emscripten.org/docs/porting/)). Treat browser support as a platform with explicit constraints, not a transparent native build.
- **Build systems:** CMake's presets offer shareable configuration for local and CI builds ([reference](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html)); evaluate it as an implementation backend. The public Ichor project/build model should remain language- and backend-aware.

## Recommendations for review (not approved decisions)

- Use platform profiles/capabilities and backend adapters; expose platform compatibility and missing capabilities to the build system and agent tools.
- Make platform-specific project configuration explicit and versioned, so the same project can be built reproducibly for multiple targets.
- Treat each target as a product surface requiring end-to-end validation, not as a compiler triple alone.

## Blood release gates

Use the [qualification ladder](qualification-design.md#qualification-ladder)
for each [selected profile](../../../PROGRESS/scope-review.md#missing-profile-evidence).
Establish SDK access and an actual Blood build first. Probe ABI, linking,
devices and browser restrictions where relevant. Require target-specific
adapter tests before selecting libraries. C or C++ support alone cannot
qualify Blood.

[Read the comparative subsystem research](../../research/subsystems/delivery/platforms.md)
