# Build, export, and distribution

**Recommendation for review.** Trace one export through content cooking, native packaging, signing, and delivery. Record provenance and expose each stage to the headless client.

**Status:** research synthesis; recommendations are provisional, not dependency selections.

## Capability map

```text
versioned project + engine + target profile + toolchain lock
  → validate → import/compile → package/strip → sign (optional)
  → artifact(s) + manifest + symbols + machine-readable diagnostics
  → store / web host / installer / server deployment
```

The same export job must be invokable through GUI, regular CLI, and discoverable typed JSON-RPC. GUI views should subscribe to authoritative job state; agents should never need to click through a GUI. Keep store credentials, signing keys, console SDK access, and publishing authority outside project source and under explicit owner control.

## Established patterns and evidence

- Godot keeps export presets in version control while isolating confidential export credentials, supports command-line debug/release export, and supports headless export. This is a strong precedent for checked-in target intent plus separate secrets and GUI-independent automation ([Godot export configuration and CLI](https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html), [command-line export](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html)).
- SteamPipe uses build/depot scripts and supports binary-delta patching; this demonstrates that engine exports and store delivery are separate layers and that stable artifact layout can improve incremental distribution ([Steamworks upload documentation](https://partner.steamgames.com/doc/sdk/uploading)).
- CMake presets show a shareable, versioned configuration approach for native build workflows. CMake may be useful underneath native dependencies, but it should not define Ichor's project model or be presumed to model Blood builds ([CMake presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html)).
- Godot dedicated-server exports can remove or strip visual resources and use headless mode. This supports target-specific asset inclusion and server packaging as export-profile behavior ([Godot dedicated server export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html)).

## Options and tradeoffs

| Build/distribution shape | Benefits | Costs / risks |
| --- | --- | --- |
| Engine-owned build graph and exporters | Uniform diagnostics, dependency tracking, agent API, manifest, asset pipeline integration | Significant implementation; must adapt to Blood toolchain and target-native SDKs |
| External build system as project authority | Mature generators/caches and easier native dependency builds | Language/project semantics leak into engine model; GUI/RPC consistency becomes harder |
| Engine-owned project/export model with pluggable build backends | Stable user and agent workflow; permits native tools per target | More integration seams and backend compatibility testing |

**Recommendation:** make Ichor's project/export model authoritative and backend-neutral; use pluggable build backends where toolchains demand them. Treat an export as a deterministic, inspectable job with a machine-readable manifest recording project revision, engine version, target profile, toolchain/configuration, asset products, and artifact hashes. Preserve debug symbols and build diagnostics separately from shipped payloads. Add content-addressed/remote caches and delta packaging as scalable capabilities, not prerequisites.

## Agent and headless requirements

CLI and JSON-RPC should expose target discovery, validation/dry-run, export, artifact listing, job status, logs, and structured errors. A headless worker should be able to import assets and export without a GUI or display server; tests should run the produced artifact where the target permits. The manifest should make agent results reproducible and comparable. Publishing/uploading should be a separate command boundary from local packaging so an agent can prepare and inspect artifacts without silently releasing them.

## Dependencies and Blood gates

Depends on project identity/versioning, serialization, asset import/build graph, platform profiles, target SDKs, CLI/RPC, and diagnostics. Blood release gates include actual compiler/linker behavior, native dependency interop, target triples, debug formats, optimization modes, runtime packaging, deterministic output limits, and CI availability. Avoid choosing CMake/Ninja, dependency vendoring, binary layout, or supported export targets until a Blood build can be prototyped. Console submission requires authorized SDKs and platform validation. Store integrations and signing should be optional adapters; retain dependency license/provenance records.

## Open questions

- What level of byte-for-byte reproducibility is feasible across Blood/toolchain versions, and which inputs belong in the build manifest?
- Should import products be local-only initially, or should the project model support remote/content-addressed caches from the beginning?
- Which artifact formats and package managers matter for each eventual target family?
- How should Ichor represent signing, secrets, release channels, and user confirmation for publishing while retaining an agent-accessible workflow?

**Reproducibility check.** Hash cooked content and unsigned packages separately from signed deliverables. Record which stage introduced a timestamp or signing-service output before diagnosing a mismatch.
