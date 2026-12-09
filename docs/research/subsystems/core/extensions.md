# Scripting and extensibility

**Recommendation for review.** Design registration, teardown, and discoverable extension operations first. Compare linked Blood modules, native plugins, and sandboxed guests against distinct trust and deployment needs.

**Scope:** game logic, engine plugins, project modules, optional user mods, and foreign code. This is a full-engine design question; no single reference game constrains the extension model. **No dependency or runtime is selected here.**

## Capability map

| Layer | Purpose | Likely authority |
| --- | --- | --- |
| Engine modules/plugins | Add engine capabilities and register types, systems, asset formats, backends, and tools | Trusted, build-time Blood code |
| Game modules | Compose a project's behavior and data using normal engine APIs | Blood application code |
| Optional scripts/mods | Let users author or install behavior outside the project's trusted build | Sandboxed runtime with explicit capabilities, if modding is a goal |
| Native integrations | Bind platform SDKs, performance libraries, or specialized code | Trusted platform-specific code behind narrow interfaces |

These are distinct trust and distribution boundaries; avoid one generic plugin hook that silently combines them. Game logic and engine extensions should compose through the same typed world, scheduler, and subsystem interfaces. Keep hot paths in the native runtime where appropriate; script calls are not a required per-entity/per-pixel abstraction.

## Prior art and alternatives

| Approach | Strengths | Costs / limitations |
| --- | --- | --- |
| Blood as the first-class language | One code-first mental model; direct typed engine APIs; potential for optimized game logic | Compiler, FFI, module, reflection, ABI, and target support are unknown until Blood ships |
| Embedded language (Lua/Luau/Wren-class) | Small embedding boundary; fast edit/run loop; mature patterns for user-authored behavior | Adds language/tooling surface, API bindings, value conversion, lifecycle/GC concerns; sandboxing requires deliberately restricting host capabilities. Lua's official C API is explicitly designed for host embedding ([Lua manual](https://www.lua.org/manual/5.4/manual.html)) |
| WebAssembly modules/components | Language-neutral distribution, typed interface contracts, and host-controlled imports; suitable candidate for untrusted mods | Runtime/toolchain/platform support and call costs need measurement. Component Model interfaces are discoverable and composable through WIT ([interfaces](https://component-model.bytecodealliance.org/design/interfaces.html), [worlds](https://component-model.bytecodealliance.org/design/worlds.html)); Wasmtime documents fuel/epoch interruption for bounded execution, with overhead and policy tradeoffs ([interruption](https://docs.wasmtime.dev/examples-interrupting-wasm.html)) |
| Native dynamic libraries | Full native access and low call overhead; useful for trusted platform integrations | Foreign code is not sandboxed. ABI/version skew, crashes, signing, target packaging, and safe unload/hot-reload are hard. Godot's GDExtension demonstrates a versioned C interface plus generated bindings ([overview](https://docs.godotengine.org/en/stable/engine_details/engine_api/gdextension/index.html), [JSON interface source](https://docs.godotengine.org/en/latest/engine_details/engine_api/gdextension/gdextension_interface_json_file.html)). Bevy's dynamic plugin crate is explicitly deprecated as unsound and notes Rust has no stable ABI ([docs](https://docs.rs/bevy_dynamic_plugin/latest/bevy_dynamic_plugin/)) |
| Static composition | Predictable deployment, optimizer visibility, and simple ownership | Extensions must be present at build time; slower iteration unless build caching/incremental linking works |

**Distinguish tool reload from runtime mod loading.** A development build may relink/restart quickly without promising that arbitrary native modules can be unloaded safely in a live game. Bevy's current `dynamic_linking` feature is documented as a compile-time iteration aid, not a release distribution mechanism ([docs](https://docs.rs/bevy_dylib/latest/bevy_dylib/)); Godot likewise labels reloadable native extensions mainly for development/debugging ([configuration](https://docs.godotengine.org/en/stable/engine_details/engine_api/gdextension/gdextension_file.html)).

## Candidate architecture

1. Make Blood the intended first-class language for game and trusted engine code, subject to evidence that Blood can target the required host platforms and call the required APIs.
2. Define language-neutral subsystem contracts and stable serialized schemas. Derive or generate Blood bindings and agent-facing operation descriptions from these contracts where feasible; do not require runtime reflection to be the source of truth.
3. Give modules explicit identity, version/compatibility range, required capabilities, dependencies, registration phase, and teardown hooks. Registration should be deterministic and report conflicts before play.
4. Keep project composition and optional user mods separate. If modding is supported, prefer a sandboxed guest boundary with explicit imports and resource limits. WASM components are a promising candidate, not a decision; compare embedding a focused scripting language and verify targets before choosing.
5. Expose extensions through the same authoritative engine state and typed JSON-RPC/CLI operation descriptions as core features. Agents should be able to discover module metadata, inspect schemas/capabilities, invoke safe operations, test lifecycle failures, and read diagnostics without the GUI. High-frequency runtime behavior remains in-process.
6. Make reload semantics explicit: restart/rebuild, data-only reload, script-instance reload, or native unload are separate guarantees. Define state migration and rollback before offering live code reload.

## Decision dependencies

Module/API stability depends on ECS/world, scheduler phases, events, asset registration, serialization/schema versioning, capability security, and packaging. Hot reload additionally needs safe resource ownership, callback cancellation, system deregistration, and migration/rollback. Sandboxed mod loading needs threat model, deterministic execution expectations, resource accounting, signing/trust UX, and target-runtime coverage. Agent operations depend on shared state, schemas, command boundaries, and permission/capability reporting.

## Blood gates

The repository identifies Blood as intended but unreleased and contains no language specification or toolchain evidence ([Blood research](../../blood.md)). Defer ABI, plugin binary format, FFI ownership rules, dynamic linking, reflection/code generation, build integration, hot reload, and platform support until a versioned spec and working experiments exist. Collect compiler targets, calling convention/data layout, callback/threading rules, error/exception behavior, memory/lifetime model, module system, codegen/metadata, linker support, and license/distribution terms. Until then, keep contracts and serialized data language-neutral and treat generated bindings as a hypothesis.

## Open questions

- Is end-user modding a product requirement? If yes, who can publish modules and what can they access?
- Should game code be compiled into the host executable, loaded as a trusted module, or support both modes?
- What minimum capability model is shared across RPC clients, scripts, and mods?
- Is cross-platform bitwise determinism required for script execution or replay, and what restrictions would it impose?
- Which targets must run downloaded/user-authored modules, especially web and mobile targets?
- What does a supported compatibility promise cover: source API, serialized data, native ABI, or sandbox interface?

## Primary references

- [Lua 5.4 reference manual](https://www.lua.org/manual/5.4/manual.html)
- [WebAssembly Component Model: interfaces](https://component-model.bytecodealliance.org/design/interfaces.html) and [worlds](https://component-model.bytecodealliance.org/design/worlds.html)
- [Wasmtime execution interruption and fuel](https://docs.wasmtime.dev/examples-interrupting-wasm.html)
- [Godot GDExtension overview](https://docs.godotengine.org/en/stable/engine_details/engine_api/gdextension/index.html) and [interface JSON schema source](https://docs.godotengine.org/en/latest/engine_details/engine_api/gdextension/gdextension_interface_json_file.html)
- [Bevy dynamic plugin safety/deprecation notes](https://docs.rs/bevy_dynamic_plugin/latest/bevy_dynamic_plugin/) and [dynamic linking feature](https://docs.rs/bevy_dylib/latest/bevy_dylib/)
