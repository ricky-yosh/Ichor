# Scripting and extensibility

## Proposed direction

Blood is the primary language for game logic and engine extension. Ichor’s public engine API should be code-first and composable, so game behavior uses the same world, schedule, assets, and typed APIs as engine plugins. Design the core API around Blood while keeping subsystem contracts and serialized data language-neutral.

Keep extension mechanisms distinct: engine plugins extend engine capabilities; game modules organize a project; optional sandboxed scripts/mods execute user-supplied behavior. Provide capability-scoped APIs and explicit lifecycle/registration points. Do not force performance-critical loops through a generic scripting bridge.

## Alternatives

- **Blood-only:** strongest language coherence and direct performance; external modding is tied to Blood distribution/tooling.
- **Embedded Lua/LuaJIT:** lightweight embeddable scripting with established game use and JIT performance; adds another language, VM lifecycle, and platform/security questions ([LuaJIT](https://luajit.org/luajit.html)).
- **WebAssembly Component Model:** portable language-neutral modules with explicit interfaces and sandboxing; component tooling/platform support and host overhead must be validated ([Wasmtime overview](https://docs.wasmtime.dev/introduction.html), [Wasmtime plugin example](https://docs.wasmtime.dev/wasip2-plugins.html)).
- **Native dynamic libraries:** direct access and performance; ABI stability, platform signing, crash isolation, and hot reload are difficult.
- **Static plugins:** simple distribution and optimizer visibility; extensions must be known at build time.

## Proposed contracts to decide now

- Blood is the intended first-class authoring language; engine architecture is not reduced to one sample game.
- Document extension interfaces around typed engine capabilities, registration, lifecycle, and stable data contracts.
- Preserve a future path for sandboxed mods without making an unreleased VM choice part of the core architecture.
- Native runtime code owns hot paths; remote tooling and optional scripts issue commands through explicit APIs.

## Dependencies and open questions

Plugin APIs depend on stable subsystem interfaces, versioning, event/lifecycle rules, capability boundaries, and packaging. Hot reload depends on module unloading, resource ownership, and system registration rollback. Decide whether end-user modding is a supported goal and whether it targets Blood packages, Wasm components, or another sandbox.

## Blood-dependent

The [local probes](../../../PROGRESS/blood-runs.md#local-observations)
exercise module startup, restart and failure. Qualify ABI, dynamic linking,
reflection, code generation, hot reload and plugin targets separately under
the [Blood gates](../../research/blood.md).

[Read the comparative subsystem research](../../research/subsystems/core/extensions.md)
