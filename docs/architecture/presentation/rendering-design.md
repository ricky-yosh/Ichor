# Rendering design

This document turns the existing rendering direction into a testable boundary. It
does not select a graphics backend, shader compiler, render-graph library, AA
algorithm, or upscaler. Those choices depend on Blood, target devices, licensing,
and the eventual distribution matrix ([Blood evidence](../../research/blood.md)).

## Design

The graph consumes [typed per-view settings](presets/resolution.md),
independent of the preset name. Respect the simulation's
[gameplay visibility decisions](../simulation/weather.md#who-can-know-about-an-enemy).
Test [matched gameplay](../../../PROGRESS/presets.md) separately from capture fidelity.

```text
simulation safe point -> render-world snapshot -> graph compilation -> GPU execution
                                             \-> capture/diagnostics (or headless graph validation)
```

Gameplay owns authoritative world data. A snapshot owns the render-visible
values for one frame, including stable entity/asset IDs, transforms, animation
poses, camera state, visibility/layer state, and per-object motion data. The
renderer owns GPU resources, residency, uploads, history textures, and device
loss recovery. No game or tool code receives a backend resource handle by
default. Extraction records the source world/session revision, simulation tick,
fixed-tick endpoints used for interpolation, the interpolation factor and
discontinuity/reset reason, and the content generation of each referenced asset.
Those generations are pinned for the snapshot: extraction acquires an immutable
generation lease (or equivalent content-addressed retention token), held until
the submission fence signals. An asynchronous load or hot reload may prepare a
later generation, but cannot silently change the one resolved by an already
extracted snapshot. If an endpoint is unavailable, the snapshot records the
declared fallback (hold, extrapolate, or reset) rather than leaving the pose
undefined.

Every submission has an observable completion fence (or an equivalent backend
lifetime token). Snapshot-referenced assets, transient graph resources, and
history inputs remain valid until that fence signals. Renderer quiescence waits
for or safely cancels in-flight submissions before plugin deactivation or unload.
On device loss, the renderer marks affected fences/resources invalid, emits a
structured diagnostic, discards backend handles and temporal history, and
rebuilds from the still-valid snapshot/asset generations before presenting again.

A graph is a typed set of passes and resources. A resource is explicitly
transient, persistent, imported, or temporal-history; imported and history
resources declare acquire/release and invalidation ownership. A pass declares
reads, writes, load/store behavior, queue preference, and an optional ordering
edge. Compilation validates hazards, inserts required transitions/resolves and
queue ownership transfers, allocates transient resources, and emits a capture
description. Established pipelines (forward,
clustered forward, deferred) remain renderer choices; custom material shaders
and pass extensions are seams, not a promise that every pass is user-authored.
Opaque, transparent, 2D, UI, and post-processing ordering must be explicit.

Use logical coordinates and display pixels as distinct domains. Every capture
records coordinate convention, depth range/direction, units, color primaries,
transfer function, alpha convention, internal resolution, output resolution,
and active pipeline. UI/text defaults to display resolution; pixel-art can opt
into integer/nearest-neighbor scaling; 3D render scale is independently
configurable.

Resident GPU resource identity must distinguish resolved product hash/revision, device generation and compatible representation; reimport or cache eviction cannot replace resources behind an in-flight generation lease. Test replacement of the same asset ID with different bytes between extraction and completion; old submission uses old resource and new extraction sees new product (or reports unavailable).

## Shader portability boundary

Treat shader source as an authored asset with a stable Ichor interface, not as a
backend source file. A shader package contains entry points, stage, resource
bindings, specialization/variant declarations, required capabilities, reflection
metadata, debug source mapping, and a compiler/toolchain identity. The runtime
selects a qualified artifact for a target and rejects a missing or incompatible
variant before submission. Binding layouts and numeric/color conventions are
engine-owned and versioned.

There are three broad strategies, each intentionally still open. A qualified
shader fixture also declares its input data, output comparison metric, numeric
precision/color conversion rules, and tolerance profile. The profile is selected
per target/backend and recorded in diagnostics; “equivalent” without that
profile is not a passing result.

| Strategy | Established benefit | Cost or risk |
| --- | --- | --- |
| One portable source lowered to target languages | One authoring model and shared validation | Lowest-common-denominator features; generated-code and precision differences need tests |
| A portable intermediate representation with target backends | Explicit reflection and multiple target outputs | Compiler/IR versioning, legal redistribution, and backend feature gaps |
| Per-backend source behind one interface | Access to native features and diagnostics | Duplicate maintenance and semantic drift |

SPIR-V Cross is evidence that an IR can be translated/reflected across several
shader environments; Slang documents a source/compiler model with multiple
targets and reflection. Neither establishes Blood ABI support or feature parity
for Ichor. Keep an escape hatch for a qualified native shader, but require it to
declare capability requirements and provide a diagnostic when unavailable.

## AA and reconstruction

AA is a per-camera/pipeline capability, not a global default. The supported
shape is:

* spatial fallback (cheap, no history);
* MSAA where the target and pipeline support it;
* configurable supersampling/render scale; and
* a temporal-history interface that can host TAA or temporal upscaling.

Temporal methods require jitter, depth, correctly defined current-to-previous
motion, exposure/frame timing, and explicit invalidation for cuts, resize,
teleport, scene load, material/deformation discontinuity, and disocclusion.
Transparency/reactive masks are optional inputs until a concrete method makes
them contractual. A history reset is observable in captures and diagnostics.

Temporal upscaling (including neural/vendor implementations) is an optional
capability, not a promise of a specific vendor. AMD FSR 2's public integration
requirements demonstrate the minimum shape: depth, motion vectors, history,
delta time, jitter, and configuration/masks. Intel XeSS and NVIDIA DLSS show
that vendor implementations add device/runtime and model/toolchain constraints;
their quality or performance claims must not become Ichor-wide guarantees.
Validate any declared fallback at native resolution with the optional
upscaler unavailable. Apply the [active target policy](presets/changes.md#what-may-substitute)
before using it.

Keep pixel art and display-resolution UI out of temporal filtering by default.
Validation must include moving thin geometry, disocclusion, foliage/cutouts,
transparency, particles, animated/deformed meshes, emissive detail, text, UI,
pixel art, and camera cuts; still images cannot expose ghosting or flicker.

## Testable contracts

These IDs are proposed contract names for tests and typed diagnostics, not API
signatures.

| ID | Contract | Minimum assertion |
| --- | --- | --- |
| RENDER-SNAP-001 | Snapshot isolation | A frame observes one immutable snapshot revision; simulation mutation after extraction cannot alter it. |
| RENDER-SNAP-002 | Extraction provenance and asset pinning | A snapshot records source world/session revision, simulation tick, interpolation endpoints/factor and discontinuity policy, and resolved asset content generations; generation leases remain held through the fence and later reloads cannot alter that snapshot's resolved content. |
| RENDER-GRAPH-001 | Graph validity | Cycles, undeclared reads/writes, incompatible formats and missing producers fail before GPU submission with pass and resource names. Test [post and scene pass replacements](#replacing-one-pass), including same-format semantic mismatches for each claimed interface. |
| RENDER-GRAPH-002 | Lifetime and capture | Compiled graph reports pass order, resource classes/ownership, lifetimes, barriers/transfers/resolves, transient allocation, and per-pass timings when available. Resources and generation leases remain valid through the submission completion fence. |
| RENDER-LIFETIME-001 | Quiescence and device loss | Renderer shutdown reaches a safe point after in-flight fences signal or are safely cancelled; device loss invalidates handles/history, emits a diagnostic, and permits rebuild without use-after-free. |
| RENDER-SHADER-001 | Qualified variants | Every submitted shader identifies source/artifact/toolchain versions, target capability requirements, bindings, and reflection; unsupported variants fail diagnostically. |
| RENDER-SHADER-002 | Semantic portability | A shader fixture carries an explicit input/output metric, precision/color rules, and tolerance profile; each qualified target/backend reports pass/fail plus precision and color differences against that profile. |
| RENDER-COORD-001 | Frame conventions | Captures expose coordinate, depth, units, color/alpha, internal/output dimensions, jitter, and pipeline metadata. |
| RENDER-AA-001 | History protocol | Temporal passes receive documented jitter/depth/motion conventions and reset on every declared invalidation reason. |
| RENDER-AA-002 | Reconstruction fallback | Remove an optional temporal or neural capability. Require the permitted fallback and an explicit diagnostic. Repeat under Final with a recipe that forbids substitution. Require refusal with the missing capability named and no frame labelled Final. |
| RENDER-CAPTURE-001 | Reproducible capture | Fixed snapshot revision, asset versions, settings, dimensions, and frame sequence produce a comparable capture plus changed-region/tolerance results. |
| RENDER-HEADLESS-001 | Presentation modes | `none`, `null`, `offscreen`, and `windowed` have the declared resource and diagnostic behavior; a simulation-only `none`/`null` run has no window/GPU requirement and remains queryable at its mode's diagnostic level. |

### Replacing one pass

For the proposed M6 modularity check, pin a sprite view and a 3D mesh
view. In each applicable graph, replace one post-process pass with a
second implementation of its declared inputs and outputs. Keep game
code, snapshot, neighboring passes and adapter fixed. Compare the
resource bindings, capture and [gameplay trace](../../../PROGRESS/presets.md)
against the fixture's declared expectations. A dependency on private
handles from the old pass fails the substitution.

Then change a scene pass alone. In [native 2D](../../research/presets/tile-switch.md)
swap the sprite compositor and preserve masks, blend order, anchors and
the Y tie. In [3D](../../research/geometry/street.md) swap the shadow
pass. Keep the off-camera caster and the receiver's expected coverage.
One substitution proves only that interface on that adapter.

Repeat with an incompatible output format and with a matching format
but conflicting semantics. Try straight versus premultiplied alpha and
opposite depth directions. Require rejection naming the pass and resource
before submission. Feed incorrectly labelled data too. The rendered
edge or occlusion comparison must catch it. A [null graph](rendering.md#presentation-modes)
can check the wiring. Only a rendered comparison can establish the visual
result. Qualify [adapter portability](../delivery/qualification-design.md#future-contract-tests)
separately.

## Evaluation and unresolved choices

Use a sprite and skinned-mesh trace, then the AA fixture sequence above, on each
candidate target. Record graph structure, shader diagnostics, GPU/CPU timings,
memory/residency, capture metadata, and artifact diffs. Compare within a
device-class tolerance; pixel equality across GPUs is not a safe default.

Primary evidence: [Khronos SPIRV-Cross](https://github.com/KhronosGroup/SPIRV-Cross)
documents cross-compilation/reflection; [Slang](https://github.com/shader-slang/slang)
documents a multi-target shader language/toolchain; [AMD FSR 2 integration
manual](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/)
documents temporal inputs; [Intel XeSS](https://github.com/intel/xess) publishes
an SDK and runtime integration surface; [NVIDIA DLSS](https://developer.nvidia.com/rtx/dlss)
documents a vendor temporal/neural family. These sources establish interfaces
and tradeoffs, not Ichor compatibility or benchmark rankings. The external
vendor pages were not reproducibly fetched in this environment (HTTP access
returned no status), so re-check version, license, platform support, and exact
requirements before implementation.

Still unresolved: target/API and minimum feature levels; Blood ABI, callback,
threading, and packaging support; shader source/IR and cache format; graph
extension and queue model; default pipeline families; color-management and
depth conventions; capture tolerance/performance budgets; and whether temporal
upscalers are core optional capabilities or plugins. Resolve these only after
the target matrix and Blood experiments exist.

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
