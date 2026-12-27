# Content design: assets, serialization, and iteration

This page turns the asset and serialization research into a delivery contract. It follows authored content from a source file to an inspected editor result, a hot-reloaded development session, and a reproducible cooked package. It intentionally does not choose a codec, database, watcher, or Blood-specific implementation.

## Lifecycle and boundaries

[Source editing](../tooling/authoring/README.md) uses the project service
and [bsqlite](../../decisions-made/native-storage-and-ui.md#project-persistence).
A saved source can still need a cook, publication and explicit world adoption.

The content graph has four distinct products:

```text
authored source + project metadata
        ↓ discover / import / validate
versioned derived products + dependency graph
        ↓ load / upload / stream
runtime asset handles and scene data
        ↓ cook / package / manifest
target-specific, validated distribution content
```

Project and scene data are durable semantic documents; derived data is disposable and reproducible; runtime handles are process-local; cooked packages are versioned delivery artifacts. A source path is organization metadata, not an authored reference. References use stable asset IDs and persistent object IDs. A rename or move changes path metadata while preserving identity; a copy receives a new identity unless the author explicitly chooses to share one.

An importer declares source and output types, settings schema, dependencies, target capabilities, and its importer version. Its immutable implementation/worker digest is part of the identity; a version bump is still required for intentional schema or semantic changes. Dependency discovery is a deterministic first phase (or an explicitly recorded two-phase import), before the cache key for the final product is looked up. A derived-product key is a canonical digest of source content, importer identity and implementation digest, normalized settings, the complete observed dependency product keys, target profile, and the pinned toolchain/codec environment. The resulting manifest records IDs, hashes, dependency closure, diagnostics, provenance, and environment fingerprint. A build is reproducible from those declared inputs in the declared environment; a cache is an optimization, never the source of truth.

## Proposed contracts

These are language-neutral contracts suitable for CLI, RPC, GUI, and headless jobs. They are deliberately semantic rather than raw ECS memory.

`AssetRecord`

```text
asset_id: stable project identity
path: human-readable project-relative path (not a reference)
source_hash: content identity of authored input
type: registered source/output type
importer: name + version + canonical settings
dependencies: asset_id + observed product/version
products: target profile + derived hash + schema version + environment fingerprint
content_revision: monotonic catalog/product publication revision
state: absent | discovered | importing | valid | stale | failed
diagnostics: structured severity, code, path/field, message
```

`state` is evaluated against the current source and active catalog. A `stale` record
does not invalidate an immutable product held by an existing lease.
Distinguish product validity from source freshness. A historical export
needs its matching snapshot and current distribution rights. A current
export must reject a stale product for changed inputs (`CONTENT-023`).

Each interactive, headless, or server session resolves assets against a pinned
`ContentGeneration` (a catalog revision plus its product manifest). Import and
validation may prepare later generations, but they do not change what a running
session sees. Publishing a generation is an explicit, revisioned operation at a
scheduler-safe point; the operation either makes the complete manifest/product
set visible or publishes nothing. The catalog event identifies the new
generation. A running world keeps its pin until a separate adoption.

`AssetHandle<T>` exposes typed state, failure, residency, cancellation, and a product/content revision. A handle pins one product revision: after a successful reload, new resolutions use the replacement while existing handles continue to observe the old revision until released or explicitly refreshed. Eviction may move a handle to a documented unavailable state, but it must not silently change its value. Callers must not persist handles; they persist `asset_id` and resolve it through the active catalog/manifest, never through a host filesystem path.

A new [resolution or explicit refresh](../../../engine/content/runtime.blood)
checks current withdrawal against the source and its pinned dependencies,
even for an older generation. Affected reads fail with `asset.rights`.
A failed refresh preserves the earlier observation or its evicted state.
[Unrelated products](../../../engine/content/resolve_rights_tests.blood)
remain readable. This check uses the service catalog. It cannot recall
an independent offline installation.

`SerializedDocument`

```text
format_id + schema_version
type/field stable IDs (independent of source spelling and storage layout)
persistent object IDs and asset references
canonical ordering and encoding
unknown-field policy
diagnostics and migration history
```

Source scenes/prefabs should be reviewable and mergeable, normally canonical text or structured text with external binary assets. Cooked content should use a versioned binary/index representation optimized for target loading. Saves are game-owned durable schemas. Replay, network, and diagnostic snapshots are separate protocols with their own compatibility promises; none should imply compatibility with project files or raw ECS layout.

`Migration`

```text
(format_id, from_version, to_version) -> deterministic transform
preconditions -> transformed document + warnings
```

Migrations are ordered, registered with the owning type/module, and run before live-world mutation. A missing owner, missing migration edge, unsupported version, or failed precondition is a typed error; it must not fall back to an unrelated migration or partially mutate the live world. Validation checks duplicate IDs, missing/unsupported references, type/range constraints, and required data. Loading is transactional where practical, or reports exactly what was applied. Source documents must retain unknown optional fields (including their stable field IDs and values) when round-tripping; cooked products may reject or discard them according to their declared format policy. Unknown required fields are an explicit error. Removed field identifiers are never silently reused. Source and save documents may be migrated through registered edges; derived products are never rewritten in place: an old product is either deterministically re-cooked from its source or rejected as incompatible. Catalogs and published packages are immutable generations, so migration produces a new generation/package and failure leaves the prior one usable. Migration publication is transactional and must recover after a process crash without exposing a half-migrated product.

## Invalidation, cooking, and hot reload

Distinguish three graphs. Resolve cycles of persistent object references
after loading their ID table (`CONTENT-012`). Budget bounded cyclic
[residency groups](../runtime/streaming/partition.md) together. For a
derived product whose key needs its own unfinished hash, reject the
dependency cycle and name its path before cache lookup or publication.

**Proposed publication guard.** A cook prepares a candidate privately.
For a request to publish as current, serialize the final check and catalog
change with edits, Undo, cancellation and newer attempts. Check project
identity and revision, full input closure, expected catalog generation,
target profile, destination, current attempt, rights and publish authority.
Reject any mismatch. Reusing validated bytes under a fresh request is
possible. Reusing a superseded attempt's authority is unsafe.

After publication, explicitly adopt at an eligible world barrier. Recheck
the intended bindings and generation there. Record the world observation
and old and new pins. Refusal leaves the old world intact. An old reader
holds its [lease](../simulation/integration-workflow.md#missing-end-to-end-checks)
until release. See the [music race](../tooling/song-and-level.md).

Dependency edges are discovered during import and stored with the derived product. A source/settings/importer change marks that node stale and invalidates only affected descendants. If a previously declared dependency is missing, the dependent remains on its last valid product and reports a structured missing-reference diagnostic. If the importer intentionally removes a dependency and successfully produces a new product, descendants are invalidated/rebuilt according to the new graph. The system must rescan and hash on startup because filesystem events can be dropped; watchers are latency optimization, not correctness. Explicit refresh/reimport and a clean rebuild are required escape hatches.

For development hot reload, debounce changes, validate isolated products
and use the same publication and adoption checks. A world command pins
its observed revision. Reject or explicitly retry if the pin is unavailable.
Declare each type's policy for preserving state, reconstructing instances,
restarting the scene or refusing reload. Retire GPU, audio and native
resources after the final use. No promise of native code unloading.

Importers are extension code and have an explicit trust class. Trusted importers may run in-process only under the plugin lifecycle/ownership contract; untrusted or merely crash-prone importers run in an isolated worker/process with bounded time, memory, and cancellation where the target permits. A crash, timeout, cancellation, malformed output, or capability violation yields a structured diagnostic, discards the isolated product, and leaves the last valid product/catalog revision unchanged. Importer registration and product publication are separate transactions.

Data reload, script-instance reload, and native/plugin unload are separate capabilities. Code reload additionally requires callback cancellation, system deregistration, resource ownership, state migration, and rollback; it is out of the initial asset contract. Shipping builds load validated cooked products and do not require source files, GUI services, or development watchers.

## Evidence and trade-offs

Primary sources support the shape of these contracts, not a single implementation:

- Godot documents ordinary project files plus imported outputs and checksum-triggered reimport ([filesystem](https://docs.godotengine.org/en/stable/tutorials/scripting/filesystem.html), [import process](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/import_process.html)). This supports transparent sources and derived caches, while leaving stale sidecar metadata and external moves as risks.
- Bevy documents dependency-aware asset processing and hot reload, and its 0.12 release notes call out migration gaps ([asset processing](https://bevy.org/news/bevy-0-12/)). This supports incremental invalidation but is evidence that migrations require explicit coverage and should not be inferred from reload support.
- Unity Addressables documents catalogs, dependency closure, remote catalogs, and content updates ([overview](https://docs.unity3d.com/Packages/com.unity.addressables@1.21/manual/AddressableAssetsOverview.html)). Catalogs make lookup and patching explicit, at the cost of index lifecycle and recovery complexity.
- Godot resources demonstrate a text-friendly authoring/resource model ([resources](https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html)); Protobuf documents field-number evolution and reservation rules ([schema evolution](https://protobuf.dev/programming-guides/proto3/)); FlatBuffers documents schema evolution for compact buffers ([evolution](https://flatbuffers.dev/evolution/)). These support separate human-facing and runtime formats, not a decision to adopt any of them.
- Khronos defines glTF as a 3D interchange/runtime delivery format ([glTF](https://www.khronos.org/gltf/)) and KTX documents platform-aware texture trade-offs ([KTX guide](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXDeveloperGuide.md)). Neither defines Ichor scene semantics, migration, or all asset types.

The principal choices remain: sidecar/file-centric metadata versus a generated catalog versus a hybrid; text source plus generated binary versus a container/database; eager loading versus streaming/eviction; and strict replacement versus state-preserving hot reload. File-centric sources are Git-friendly and inspectable but need rescan/index recovery. Catalogs accelerate dependency and remote-content operations but add generated-state invalidation. Text improves diffs and agent editing but needs canonicalization and external handling for large binary data. Binary improves load cost but weakens inspection and compatibility diagnostics. Streaming and hot reload depend on target memory, resource lifetime, and synchronization capabilities.

Each generation entry records the source hash and dependency closure actually used to derive its product, plus importer/toolchain identity. A generation intended for a project snapshot must prove compatibility against that snapshot’s expected source hashes, recipes and transitive dependencies; unchanged products can be reused only if that closure matches. A missing, partial, ambiguous, cancelled or failed dependency scan never yields a final cache lookup/hit or published product; retain last-good and report which discovery failed.

## Agent-test IDs

The following stable IDs describe acceptance tests and should be callable headlessly, with structured diagnostics and no GUI requirement:

- `CONTENT-001` — create a fixture texture, import and inspect its typed record, product hash, and manifest entry.
- `CONTENT-002` — edit a source and prove only the changed asset and transitive dependants invalidate; unchanged product hashes remain equal.
- `CONTENT-003` — rename/move an asset and prove its stable ID and scene references survive while path metadata changes.
- `CONTENT-004` — duplicate an asset and prove the duplicate has a new ID unless explicit sharing is requested.
- `CONTENT-005` — remove or hide a previously declared dependency and report a structured missing-reference diagnostic without mutating the last valid product; separately exercise an importer that intentionally removes the dependency and verify the new graph and descendant invalidation.
- `CONTENT-006` — run import twice in clean processes with the same target profile, toolchain/codec versions, locale/normalization policy, canonical settings, filesystem-ordering policy, importer implementation digests, and dependency-scan results; compare deterministic derived bytes, manifests, environment fingerprints, and diagnostics. Report cross-environment differences rather than treating them as equal.
- `CONTENT-007` — build and cold-load a cooked package without the source tree, window, GPU, or audio device.
- `CONTENT-008` — change importer settings/version and show cache-key/product invalidation and provenance.
- `CONTENT-009` — publish a valid replacement, observe the catalog change and query the unchanged world pin. Refuse an unsafe adoption, then explicitly adopt at a safe point. New resolutions use the replacement. Old handles retain the prior revision until released or refreshed. A failed cook leaves the catalog unchanged.
- `CONTENT-010` — exercise each reload policy (preserve, reconstruct, restart, refuse) and report instance state explicitly.
- `CONTENT-011` — migrate a fixture across a field rename, removed field, missing optional field, unknown optional field, and unknown required field; verify source round-trip retention, idempotence, and diagnostics.
- `CONTENT-015` — run with a missing owner module, missing migration edge, unsupported version, and failed precondition; verify a typed failure, no live-world mutation, and preservation of the last valid document/product.
- `CONTENT-016` — crash, timeout, cancel, and emit malformed output from an importer or dependency scanner, including incomplete output/unreadable dependency; verify isolation/cleanup, structured diagnostics, and unchanged last-valid product/catalog revision.
- `CONTENT-017` — queue a world/tool command against an asset revision, publish a replacement before its barrier, and verify revision pinning yields either the pinned product or an explicit stale/retry result; verify the publication event carries the new revision.
- `CONTENT-018` — resolve an old asset handle after reload and verify it never silently changes value; exercise explicit refresh and eviction/unavailable behavior.
- `CONTENT-012` — resolve forward and cyclic persistent references after the complete ID table is known; reject duplicate IDs transactionally.
- `CONTENT-013` — case-sensitive path and Unicode-normalization fixture across target profiles; no silent aliasing.
- `CONTENT-014` — drop filesystem events, restart, rescan, and converge to the same graph as event-driven processing.
- `CONTENT-019` — change an importer implementation without changing its declared version and verify the implementation digest changes the cache key; add/remove a dependency and verify the deterministic scan discovers it before final cache lookup and invalidates descendants. Reject a [product-key cycle](#invalidation-cooking-and-hot-reload) without rejecting legal object cycles.
- `CONTENT-020` — mark a source stale while an older generation is pinned; verify the pinned product remains loadable and no newer product is substituted implicitly, then publish a complete replacement generation or publish nothing.
- `CONTENT-021` — migrate a source and a cooked product across schema versions, interrupt before publication, and verify no partial product/catalog is visible; verify incompatible cooked data is rejected or re-cooked rather than migrated in place.
- `CONTENT-022` — build twice from the same immutable export inputs and compare normalized package entries, manifest closure, and hashes; remove an input and verify no undeclared output from the previous build remains.

- CONTENT-023 — reimport a changed source with a failed scan; assert no cache hit/publication and last-good remains only historical. Pair the new project snapshot with a retained old product and assert current export rejects; unchanged compatible source/dependency closure may reuse products.

## Unresolved choices and evidence gaps

- Select the source/catalog ownership model and which metadata/cache files are source-controlled.
- Define default async, streaming, eviction, cancellation, and memory-budget semantics per target profile.
- Decide compatibility windows for old scenes, saves, cooked packages, mods, peers, and replays; define signature/trust policy for remote content.
- Specify format-specific unknown-field retention, whether migrations may be lossy, and the dry-run/backup UX. Source-document round-tripping requires retention; cooked products may declare a different policy.
- Qualify importer and codec licenses, isolation/sandboxing, crash/timeout/cancellation limits, and target support; compare decoded memory, quality, CPU cost, and package size.
- Verify Blood's filesystem/watchers, async/task and threading, reflection/code generation, ABI/FFI ownership, dynamic loading, and target packaging before selecting libraries or promising native reload. No Blood-specific implementation claim is made here; current evidence establishes requirements and tests only.

[Asset pipeline research](../../research/subsystems/content/assets.md) · [Serialization research](../../research/subsystems/content/serialization.md) · [Distribution](distribution.md) · [Runtime serialization](../runtime/serialization.md)

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
