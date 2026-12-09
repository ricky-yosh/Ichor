# Animation

**Recommendation for review.** Separate clip import, pose evaluation, and gameplay events. Compare a reusable skeletal runtime with engine-owned property animation and test how each handles pause and seek.

## Capability map

Animation should cover transform/property keyframes; skeletal rigs and skinning; blend trees/state machines; layered/additive animation; retargeting; morph targets; 2D sprite sheets and cutout rigs; procedural animation and constraints; event markers; root motion; and editor preview/scrubbing. Animation is a scheduled world system that writes poses/properties into an animation result stage consumed by physics, gameplay, and rendering according to explicit ordering rules.

Keep authored source data and runtime playback state separate. An animation clip is reusable asset data; an animator component references clips/graphs and owns playback parameters. Allow deterministic fixed-step evaluation for replay/network-sensitive uses and variable-rate presentation sampling where appropriate, with interpolation policy explicit.

## Libraries and formats

| Candidate | Role | Tradeoffs |
| --- | --- | --- |
| glTF 2.0 | Interchange for 3D mesh, skin, and keyframe data; Khronos describes glTF as runtime 3D asset delivery ([overview](https://www.khronos.org/gltf/)) | Format does not define runtime playback behavior such as looping or auto-start ([specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)); Ichor still needs animation graphs, events, constraints, retargeting and authoring workflow |
| ozz-animation | Optimized runtime skeletal animation, blending and sampling; runtime is designed to avoid OS-specific code ([features](https://guillaumeblanc.github.io/ozz-animation/documentation/features/)) | Focused skeletal runtime, not a complete engine animator or authoring tool; native integration, toolchain and license must be checked against Blood and distribution |
| Engine-owned runtime + interchange adapters | Full control over semantics and ECS integration; can combine custom procedural and authored tracks | Requires substantial implementation and optimization; should use established file formats/libraries rather than inventing all interchange and compression |

## Prior art and design implications

- [Bevy's animation graph API](https://docs.rs/bevy/latest/bevy/animation/graph/index.html) treats a blend graph as an asset attached to an entity's animation player. This is a useful code-first/ECS precedent, but graph authoring and runtime evaluation should remain separate concerns.
- [Godot AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) demonstrates composable blend trees, 1D/2D blend spaces, nested state machines, transition controls, and synchronized cycle modes. It also illustrates how an editor graph maps to runtime parameters that scripts can drive.
- [ozz-animation](https://guillaumeblanc.github.io/ozz-animation/documentation/features/) offers optimized sampling/blending, offline conversion, and a runtime with no OS-specific code. Its own [scope description](https://guillaumeblanc.github.io/ozz-animation/documentation/) makes clear it is not a complete asset/rendering pipeline. Consider as a subsystem candidate only after checking Blood ABI, allocation/lifetime, license, target availability, and build pipeline.
- [glTF 2.0 animation](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#animations) carries sampled transform and morph-weight keys, but deliberately leaves playback, looping, state transitions, and general property tracks to the client. Treat it as interchange input, not Ichor's semantic model.

Performance choices belong behind an animation evaluation boundary: sample/compress tracks offline; skip unchanged or invisible rigs when semantics permit; batch pose work; and choose CPU or GPU skinning based on target, rig size, and renderer capabilities. GPU skinning can reduce CPU work but couples pose layout and skinning to graphics APIs and complicates headless evaluation. Define explicit fallbacks and benchmark representative workloads before fixing a strategy. Determinism is a property to test per operation and target, not a promise implied by fixed-step evaluation alone (floating point, job order, and compressed data can still vary).

Spine, Rive, and similar commercial/format-specific 2D systems can be evaluated for optional import adapters, licensing and runtime terms. Do not make a proprietary authoring format the only route to animated 2D content.

## Proposed boundaries

- ECS components express animator state and parameters; animation graph assets describe states, transitions, blend logic and clip references.
- Animation evaluation is separate from render submission. Publish local and world poses with clear ownership and interpolation policy.
- Provide animation events as scheduled outputs, not arbitrary callbacks during pose evaluation, so events can be ordered, recorded, and inspected.
- Physics-driven ragdolls and constraints exchange state through explicit pre/post-physics phases.
- Expose pose inspection, graph state, current clip/time, event history, and scrubbing through the shared tool protocol. GUI timeline editing is a client feature; agents must be able to query and modify the same state via typed operations.
- Make graph topology, parameters, active transitions, clip time, and evaluated pose observable as structured data. Headless tools should be able to evaluate a graph at a chosen time/step, assert outputs and events, and capture a replayable trace without opening a GUI.

## Dependencies

Asset pipeline and skeleton/rig IDs; ECS hierarchy and transform propagation; scheduler phases; physics constraints/root motion; deterministic clocks and rollback/replay; renderer skin/morph support; UI timeline and graph editors; serialization/version migration; agent-readable graph and pose diagnostics.

## Open questions

- Does Ichor standardize on glTF as the 3D interchange baseline and which extensions are supported?
- What is the 2D authoring baseline: spritesheets, engine-authored rigs, optional third-party runtimes, or all three?
- Which animation behavior must be deterministic across platforms, and which can be presentation-only?
- Where do animation graphs live and how are they authored, tested, versioned and diffed?
- Is a native library such as ozz feasible under Blood's ABI/toolchain and target constraints?
- Which parts of pose evaluation may be skipped for off-screen entities, and how will that interact with gameplay events, root motion, networking, and editor inspection?
- Should graph definitions be a serializable declarative asset, Blood-authored code, or both through a stable runtime graph API?

## Blood gates

Native library selection waits on FFI, callback and memory lifetime rules, compiler targets, and build/distribution support. The engine can decide now to separate clip assets from playback state, model animation as scheduled ECS work, support interchange adapters, and expose graph/pose state to tools. Blood's reflection and code-generation story also determines how naturally graph parameters, rig schemas, and custom animation nodes can be authored and discovered.
