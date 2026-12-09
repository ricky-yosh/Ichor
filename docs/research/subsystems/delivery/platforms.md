# Platform architecture

**Recommendation for review.** Qualify capabilities for each target and build profile. A supported window backend alone says little about threads, audio, storage, or GPU features.

**Status:** research synthesis; recommendations are provisional, not dependency selections.

## Capability map

```text
project target profile
  ├─ OS / CPU / ABI / toolchain
  ├─ graphics + audio backend capabilities
  ├─ input, window, lifecycle, storage, threading, networking
  └─ package, signing, store, certification constraints
       ↓
build/export validation → platform adapters → runtime
```

A target is a supported product surface, not merely a compiler triple. Support entails toolchain, runtime adapters, packaging, device testing, and release maintenance. Model differences as explicit target profiles and capability queries, with backend adapters behind stable engine-facing interfaces. Avoid implying that any candidate library provides all platform coverage or that Blood can bind to it.

## Established patterns and evidence

- SDL3 is a useful portability precedent for windowing, input, audio, and related low-level access. Its maintainers list desktop, web/Emscripten, mobile, and console platforms, while explicitly warning that not all listed targets are tested; console forks may be NDA-only. This is evidence for an adapter layer and a tested-target matrix, not a guarantee of support ([SDL platform list](https://github.com/libsdl-org/SDL/blob/main/docs/README-platforms.md), [SDL overview](https://github.com/libsdl-org/SDL/blob/main/docs/README.md)).
- Web builds have materially different constraints around filesystems, graphics, audio, threading, networking, and asynchronous execution. Emscripten's porting guide treats these as integration concerns, supporting a dedicated web target profile rather than assuming native equivalence ([Emscripten porting guide](https://emscripten.org/docs/porting/)).
- Godot supports headless command-line export and dedicated-server presets, including stripping visual resources. This makes CI and server artifacts a first-class target path, not a GUI-only editor workflow ([Godot command line](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html), [dedicated server export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html)).

## Options and tradeoffs

| Pattern | Benefits | Costs / risks |
| --- | --- | --- |
| Native API per target | Full platform capability and control | Many adapters; higher maintenance and Blood FFI burden |
| Broad abstraction such as SDL | Reuses mature window/input/audio/platform work | Coverage varies by feature and target; API/ABI and licensing fit must be verified |
| Capability-profiled adapters with selective native escape hatches | Stable game-facing APIs while retaining target-specific features | Requires careful capability model and conformance testing |

**Recommendation:** define platform profiles, capability discovery, adapter boundaries, and a public tested-target matrix now. Keep native escape hatches available for advanced users. Select low-level libraries and actual supported targets only after a Blood toolchain/ABI proof and target priorities are known.

## Agent and headless requirements

Agents should be able to list installed toolchains and target profiles, query missing capabilities, validate a project for a target, run headless simulation/tests, inspect structured diagnostics, and request export through CLI/JSON-RPC. The GUI must display the same job and target state. Separate development-only debug access from shipped runtime features. Headless means no window/display/audio device requirement; it should not imply that graphics or audio systems are absent from the engine architecture.

## Dependencies and Blood gates

This depends on graphics, audio, input/window, storage, threading, asset pipeline, build/export, and tool RPC design. Blood release evidence needed: supported OS/CPU targets; C ABI/FFI and calling conventions; static/dynamic linking; runtime and threading model; compiler availability in CI; debug symbols/profiling; native GPU/audio interop; WASM/browser feasibility. Console SDKs and certification require authorized access, contracts, and hardware; public research cannot establish these. Until these gates clear, preserve full desktop/web/mobile/console ambition without promises or dependency approval.

## Open questions

- Which target families and minimum OS/device baselines should define the first tested matrix?
- Is SDL's API and licensing acceptable once Blood interop is demonstrated, or should Ichor own/select separate window, input, and audio adapters?
- What capabilities need a portable baseline versus a documented native extension point?
- How should platform profiles version and report hardware/driver-dependent capabilities?
