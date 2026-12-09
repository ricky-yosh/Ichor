# Asset pipeline

**Recommendation for review.** Keep source identity stable and derived outputs traceable. Compare dependency-aware incremental cooking with clean rebuilds and require an explanation for each changed output.

Assets span authored images, meshes, materials, scenes, animation, audio, fonts, shaders, and game data. The engine needs one discoverable content lifecycle across 2D and 3D, with type-specific importers and runtime loaders.

```text
source + importer settings → dependency scan / validation → versioned importer
    → derived-data cache → runtime asset handle → editor preview or cooked package
```

An importer declares source types, output types, a settings schema, dependencies, and target capabilities. Its deterministic cache key includes source content, importer/version, settings, and relevant platform profile. Dependency changes invalidate only affected products. Build outputs should include a manifest/catalog for stable IDs, dependency closure, hashes, target variants, and diagnostics. Package construction should be reproducible from declared inputs.

Use stable asset IDs for authored references and human-readable project paths for organization. A rename/move updates path metadata while preserving identity; a copied asset gets a new identity unless explicitly imported as the same asset. Resolve IDs through a registry/catalog at runtime rather than persisting host filesystem paths. Asset handles expose typed load state, failure, and residency; async loading and streaming are available where platform capabilities permit. Specify unload/eviction policy, memory budgets, and cancellation semantics.

Development mode supports source reimport, previews, dependency inspection, importer logs, and optional hot reload. Shipping mode loads cooked, validated data without requiring the source tree, GUI, or development tools. Addressable remote content, patching, downloadable packs, mods, and user-generated content fit as later capabilities on the same manifest/loader boundary, with explicit signatures, compatibility, and sandbox policy.

## Design choices and prior art

- **File-centric project with sidecar metadata:** transparent to Git and other tools; metadata can become stale or generate merge conflicts. Godot keeps assets in ordinary files and emphasizes existing VCS, while its import process creates hidden internal imported outputs and reimports on source checksum change ([filesystem](https://docs.godotengine.org/en/stable/tutorials/scripting/filesystem.html), [import process](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/import_process.html)). Stable UIDs can reduce path coupling, but moving files outside the editor can still require reference repair.
- **Asset database/catalog:** fast lookup and explicit dependency accounting; requires database/index recovery and careful concurrent edits. Unity Addressables demonstrates catalogs, groups, dependency downloads, remote catalogs, and content update workflows ([settings](https://docs.unity3d.com/Packages/com.unity.addressables@1.21/api/UnityEditor.AddressableAssets.Settings.AddressableAssetSettings.html), [runtime API](https://docs.unity3d.com/Packages/com.unity.addressables@1.21/api/UnityEngine.AddressableAssets.Addressables.html)). This is evidence for useful concepts, not a dependency or editor model decision.
- **Incremental processing and watchers:** Bevy's processor tracks source hashes and dependencies, reprocesses dependants, and hot reloads results; its own release notes also document migration gaps as a maturity concern ([Bevy 0.12 asset processing](https://bevy.org/news/bevy-0-12/)). Watchers are an optimization, not correctness: rescan/hash on startup and offer explicit refresh for dropped events or network filesystems.
- **Interchange then cook:** glTF 2.0 is a credible 3D scene/mesh/animation interchange boundary; it does not define the whole game-world or runtime asset model ([Khronos glTF](https://www.khronos.org/gltf/)). KTX2/Basis and other platform-aware texture formats can reduce package or download size at a runtime transcoding cost ([KTX Developer Guide](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXDeveloperGuide.md)). Compare decoded memory, GPU formats, CPU cost, quality, and platform support before choosing defaults.

Do not require a particular DCC application. Keep source data, importer settings, derived outputs, and runtime representation distinct. Image/audio/mesh decoders, compression codecs, filesystem watchers, and database choices need license and platform review plus profiling.

## Dependencies and agent access

Depends on platform file/network IO, stable asset identity, serialization descriptors, module registration, renderer/audio/physics import targets, and distribution profiles. Importers and asset operations should be registered through a typed extension contract. Expose list/inspect/import/reimport/dependency/build/validate operations through CLI and discoverable RPC, returning structured progress and errors. The GUI subscribes to the same authoritative state. Headless validation must work with no window, GPU, or audio device; where an importer truly requires a target capability, report that requirement explicitly.

Agent tests should create a fixture project, import and inspect an asset, modify a source and confirm dependent invalidation, rename while checking persistent ID, force a missing dependency, and build/cold-load a cooked package headlessly. Include deterministic-output checks and case-sensitive path checks across target profiles.

## Decisions now

- Define typed assets by stable project identity, importer settings, dependency graph, versioned derived products, diagnostics, and explicit runtime lifecycle.
- Support file-backed sources in development and cooked/package sources in shipping behind a logical asset-loading interface.
- Make import, inspection, validation, and build operations available without the GUI; publish state/progress/errors for CLI/RPC/GUI synchronization.
- Preserve reimportability and make cooking deterministic from declared inputs.

## Open questions

- File-centric metadata/sidecars, a generated catalog, or a hybrid? Which data is source-controlled versus rebuildable cache?
- What are the default async, streaming, eviction, and memory-budget semantics across desktop, web, and memory-constrained targets?
- Which standard interchange formats and codecs should ship by default, and under what license/support policy?
- Which packaging/update mechanisms are required for the first distribution targets? How do signatures, remote downloads, mods, and user-created content fit?
- Blood's stable filesystem, async/task, FFI, memory ownership, codec ecosystem, and target support gate concrete libraries and importer implementation, not the importer contract or headless workflow.

## Research links

[Godot filesystem](https://docs.godotengine.org/en/stable/tutorials/scripting/filesystem.html) · [Godot import process](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/import_process.html) · [Bevy asset processing](https://bevy.org/news/bevy-0-12/) · [Unity Addressables](https://docs.unity3d.com/Packages/com.unity.addressables@1.21/manual/AddressableAssetsOverview.html) · [glTF](https://www.khronos.org/gltf/) · [KTX](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXDeveloperGuide.md)
