# Build, export, and distribution

An export is a reproducible transformation from a project revision, engine version, target profile, and build configuration into a runnable artifact plus a manifest. It should report exactly which inputs, toolchain versions, asset products, and settings were used.

```text
project + engine + target profile
             ↓ validate / import / compile
       build graph and diagnostics
             ↓ package / sign if needed
 runnable artifact + manifest + symbols
```

The same build/export operation should be available to the GUI, regular CLI, and agent JSON-RPC tools. GUI progress and logs reflect shared authoritative build state; automation must not need GUI interaction. Development builds can retain source maps/symbols, reloadable assets, and diagnostics. Release builds should apply target-specific optimization, asset packaging, permissions/entitlements, signing, and validation where relevant. Keep debug symbols and build manifests separable from the distributable while retaining a way to reproduce and diagnose a release.

Distribution is broader than creating an executable: desktop archives/installers, web hosting bundles, mobile packages, and console submission artifacts have distinct conventions. Ichor should provide export profiles and validation hooks, while store accounts, signing identities, and console SDK credentials remain user-controlled inputs. Engine packaging must preserve third-party license notices and dependency provenance.

## Decisions now

- Define export as a deterministic, inspectable, target-specific build graph with a machine-readable manifest and structured diagnostics.
- Provide development and release profiles, reproducible toolchain/configuration capture, and build steps callable outside the GUI.
- Separate project-level export configuration from the underlying build-system implementation. Preserve a path for custom toolchain backends and platform packaging hooks.
- Make outputs explicit: runnable payload, asset bundle(s), manifest, symbols/diagnostics as separate artifacts, and signing/package metadata as target requires.

## Evaluate

- CMake provides configurable builds and shareable presets ([presets reference](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html)); it may help build native dependencies but should not be assumed to model Blood projects or all exports.
- SDL3 illustrates vendored versus system dependencies and static versus shared builds, with platform-specific caveats ([CMake guide](https://github.com/libsdl-org/SDL/blob/main/docs/README-cmake.md)). Ichor needs dependency provenance and licensing review whichever package strategy it chooses.
- Emscripten has its own build/runtime integration points, including filesystems and asynchronous APIs ([guide](https://emscripten.org/docs/porting/)); web output needs browser deployment validation in addition to compilation.
- Evaluate content-addressed caches, remote build cache, signing integration, and delta patching as scale and platform requirements become clear. These are capabilities to leave room for, not prerequisites to define the product.

## Blood release gates

The actual build graph, linker, native library integration, cross compiler, debug formats, and packaging interface depend on Blood's compiler/toolchain and public ABI. Gate CMake/Ninja/other build backend choice, dependency acquisition, target presets, and supported export list on a working Blood toolchain for each target. Console exports additionally require authorized SDKs and certification workflows. The architecture can define reproducibility, profiles, manifests, and headless operation now without claiming a particular executable layout.

[Read the comparative subsystem research](../../research/subsystems/delivery/distribution.md)
