# What would close a coverage gap?

The [matrix](matrix.md) distinguishes **scope review** from **missing profile
evidence**. These are review questions for its existing gap IDs. They add no
contracts, deadlines, approved features or results. Each ID points to its
design source in the matrix. Use it to choose a representative case.
Agree the expected observations, adverse
case, tolerances and profile first. Reuse an owner check where it already
tests that behavior. Otherwise review a new assertion in the domain document
before changing [routing](README.md#one-source-of-truth-per-concern).

## Scope review

### Control, persistence and extension points

| Registry reference | Small comparison to consider |
| --- | --- |
| GAP-SESSION-PREVIEW | If tuned JSON misses a [required budget](../docs/research/engine-protocol/README.md#when-to-enable-a-binary-stream) for dense transient transform previews, compare [typed CBOR and batched JSON](../docs/research/engine-protocol/transforms/retest.md). Stall a viewer during edits and undo/redo. Require exact [history and recovery](../docs/research/engine-protocol/conformance.md), readable inspection and real viewer gains. |
| GAP-AGENT-SURFACE | With a plugin present, absent and unauthorized, compare [discovery and reads](../docs/architecture/tooling/agent-discovery.md) for a camera, frame and pose. Check omissions, stale references and typed rejection. Discovery alone cannot prove the renderer or animation ran. |
| GAP-SCRIPT-MODULE | Load a [game module](../docs/architecture/runtime/code-workflow.md) against matching and incompatible dependency versions. Compare activated catalogs and unchanged last-good state after rejection. |
| GAP-SCRIPT-MOD | If untrusted extensions are in scope, test a denied operation and unload with pending work. Check that the [host](../docs/architecture/runtime/execution-design.md#plugin-lifecycle-and-ownership) revokes access and leaves no registered command or callback. |
| GAP-SAVE-SCHEMA | Pick two schema versions and a declared compatibility window. Compare a dry run, a lossy case and interrupted migration against the [save recovery case](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces). |
| GAP-ASSET-CUSTODY | Trace an adopted digest and its attribution from [quarantine to package](../docs/architecture/delivery/asset-workflow.md#added-end-to-end-assertions). Test denied adoption and later regeneration without mutating the original. |
| GAP-ASSET-VARIANTS | Rebuild after changing one target setting. Compare cache invalidation, quality loss, memory, load time and fallback identity using the [variant experiment](../docs/architecture/delivery/asset-workflow.md#asset-provenance-and-optimization-experiments). |

### Simulation and devices

| Registry reference | Small comparison to consider |
| --- | --- |
| GAP-PHYS-BODIES | Run the [stack and fast-body cases](../docs/research/physics/evaluation/fixtures.md) in each supported dimension. Count missed impacts, layer errors, unwanted wakes and compound-shape drift. |
| GAP-PHYS-JOINTS | Sweep mass ratio on the [joint fixtures](../docs/research/physics/evaluation/fixtures.md). Compare maximum stretch, constraint failures and tick cost separately for 2D and 3D. |
| GAP-PHYS-QUERY | Extend the [filtered-ray case](../docs/architecture/simulation/physics.md#fixture-profile-contracts) with shape casts, a sensor and a moving platform. Compare expected hit IDs, overlap boundaries and grounding ticks. |
| GAP-PHYS-LOCOMOTION | Compare [clips and IK, powered rules, learned corrections and direct learned control](../docs/research/physics/locomotion/fixtures.md). Vary [balance and step decisions](../docs/research/physics/locomotion/balance.md) separately. [Response, slip, falls and recovery](../docs/research/physics/locomotion/scoring.md), [per-character fallback, replay and Apple Silicon CPU cost](../docs/research/physics/locomotion/checks.md) await Blood, runtime and device tests. |
| GAP-PHYS-HAIR | Run the [turn and shoulder cases](../docs/research/physics/hair/fixtures.md) on guide chains and framed rods. Test rest curl, braid order, body and self-contact, reset and gameplay isolation. |
| GAP-PHYS-DEBUG | Enable debug drawing for the same recorded commands. Compare body IDs and visible contacts with the published tick. Check the declared replay tolerance with drawing on and off. |
| GAP-PHYS-FRACTURE | Compare the [2D wall](../docs/research/rendering-simulation/destruction-scenes.md#a-the-2d-wall) with a live cut, then [cut again in both dimensions](destruction.md#m5-simulation-sequence). Check collision, parent retirement and rejected edits. |
| GAP-PHYS-SUPPORT | In the [3D gallery](../docs/research/rendering-simulation/destruction-scenes.md#b-the-3d-gallery) overload a still-connected column. Compare the lighter control and restore between failure waves. |
| GAP-RUN-RUBBLE | In the [blocked district](../docs/research/rendering-simulation/destruction-scenes.md#c-the-blocked-district) delay navigation, compact a pile and clear one blocker. Compare passage after eviction, reload and wake, then [repeat at capacity](../docs/research/rendering-simulation/destruction-scenes.md#can-the-world-keep-accumulating-rubble). |
| GAP-RUN-WEATHER | Replay [two observers](../docs/research/atmosphere/fixtures.md#concealment-control) across a fog threshold and a restore. Compare 2D and 3D targeting, permitted views and optional replication with visual fog disabled. |
| GAP-RUN-WATER | Cross a [streaming shoreline](../docs/research/surfaces/shoreline.md) without a renderer. Compare swim thresholds, buoyancy and delayed activation across replay and restore. |
| GAP-INPUT-LAYERS | Trace one press across [device, normalized and assigned events](../docs/architecture/simulation/input.md). Recover its source and order even when a modal consumes the action. |
| GAP-INPUT-MAPS | Remap a chord across contexts and sweep values either side of a dead zone. Compare the mapped action sequence before and after reloading settings. |
| GAP-INPUT-DEVICES | Compare a recorded device trace with controlled injection. Disconnect while held, then reconnect and check the first eligible input frame. |
| GAP-ANIM-CLIPS | Sample pinned [sprite and skeletal clips](../docs/architecture/presentation/animation.md) before and after retargeting. Compare frame or pose, clip events and unsupported rig diagnostics. |
| GAP-ANIM-GRAPH | Drive a transition through a loop and additive layer. Check weights, pose, event count and reproducibility at the boundary. Declare which procedural inputs were recorded. |
| GAP-ANIM-TOOLS | Scrub through a root-motion transition twice. Compare the sampled pose to playback and check that inspection emits no gameplay events. |
| GAP-AUDIO-GRAPH | Exceed a declared voice limit on two buses. Compare admitted, stolen and virtualized voices and the [offline output](../docs/architecture/service-contracts.md). |
| GAP-AUDIO-SPATIAL | Move one emitter past a listener with a pinned listener pose. Compare channel gains and attenuation against the selected model. A dry [cue comparison](../docs/architecture/tooling/sound-design/checks.md) covers a different signal. |
| GAP-AUDIO-STREAM | Delay and exhaust a stream, refill it, then stop. Compare the declared underrun policy, bounded memory and release of leases. Check [device behavior](../docs/architecture/simulation/audio.md) separately. |
| GAP-NET-SESSION | For a supported [network profile](../docs/architecture/simulation/networking.md), join, disconnect, reconnect and shut down. Check channel guarantees and stale peer identities. |
| GAP-NET-SCHEMA | Change interest and ownership between peers, then issue a stale write and incompatible replication update. Compare the authorized visible set and authoritative state. |
| GAP-NET-PREDICT | Replay a delayed packet trace. Measure correction error, event duplication and divergence from the reference authority under the [declared correction policy](../docs/architecture/simulation/integration-workflow.md). |

### Presentation and player controls

| Registry reference | Small comparison to consider |
| --- | --- |
| GAP-UI-LAYOUT | Reopen the [inventory](../docs/architecture/presentation/ui.md) from its source or layout asset. Compare logical control IDs within the new instance, enabled states and bindings. Reject a stale activation from the old instance. |
| GAP-UI-TEXT | Combine missing glyphs, bidirectional text, scaling and composition. Inspect shaping and fallback in [rendered captures](../docs/architecture/presentation/ui.md#evidence-by-profile), and check caret and committed input separately. |
| GAP-UI-DEVICE | Repeat the [same interaction](../docs/architecture/presentation/ui.md#evidence-by-profile) at two display scales on a real device. Compare touch, controller and spoken navigation, action count and restored focus. |
| GAP-RENDER-2D | Pan a camera past layered sprites, tiles and vector edges. Compare order, seams and pixel stability using the [2D room](../docs/research/subsystems/presentation/lighting.md#native-2d-first). Check the [sealed wall and pan](../docs/research/surfaces/light-room.md) in native layers. |
| GAP-RENDER-3D | Move a light and occluder through a material test scene. Compare shadow stability, leaks, reflections and [whole-frame costs](../docs/research/subsystems/presentation/lighting.md#optional-3d-gameplay-paths) under matched settings. Apply the [moving lamp and door limits](../docs/research/surfaces/light-checks.md). Compare [face, hair and armor together](../docs/research/character-shading/checks.md#dialogue-under-one-light). |
| GAP-RENDER-HAIR-MOTION | Compare [visible follower contact and motion](../docs/research/physics/hair/checks.md) across camera cuts and crowd switches with an uninterrupted control. Measure worst-frame cost and overlapping buffers. |
| GAP-RENDER-HAIR-SHADING | Compare [hair lighting and visibility](character-shading.md#m6-review-checklist) on cards and strands at fixed poses. Check highlights, transmission, self-shadowing, edge flicker and overflow. |
| GAP-RENDER-SKIN | Compare [skin responses](../docs/research/character-shading/checks.md) per tone and patch. Test a lit and blocked ear, a moving hair shadow, frame edges and occlusion. |
| GAP-RENDER-SKY | In the [same valley](../docs/research/atmosphere/valley.md) compare the sun, sky fill, terrain color and contrast at noon and sunset with an independent reference. |
| GAP-RENDER-FOG | Test a [moving lamp](../docs/research/atmosphere/doorway.md), blocker, glass, particles and cut. Check history, depth, single application and HUD isolation. |
| GAP-RENDER-CLOUDS | Move a [weather front](../docs/research/atmosphere/front.md) over two receiver heights and terrain. Compare projection, transitions, traversal and worst-frame cost. |
| GAP-RENDER-VISIBILITY | Compare [street views](../docs/research/geometry/street.md) and [native layers](../docs/research/geometry/variants.md) against exhaustive drawing. Check mirror pixels, off-camera shadows and first-frame reveals. |
| GAP-RENDER-LOD | Compare [matched vegetation](../docs/research/geometry/ridge.md), mesh levels, instancing and impostors against fine coverage. Vary mesh, hair, shading and simulation independently. |
| GAP-RENDER-VIRTUAL | Fly the [same gallery](../docs/research/geometry/flight.md) with conventional and clustered detail. Delay pages at a cut. Check seams, recovery, memory and worst-frame cost. |
| GAP-RENDER-WATER | Cross the [waterline](../docs/research/surfaces/shore-checks.md) during refinement. Check reflection misses, refraction, foam, light paths and native layers. |
| GAP-RENDER-DECALS | [Paint a seam and gate](../docs/research/surfaces/marks.md). Check channel order, moving bindings, saved and temporary marks, required cues and overload across reload. |
| GAP-RENDER-PARTICLES | [Edit and reload an emitter](../docs/research/rendering-simulation/particles.md#proposed-checks). Compare CPU/GPU execution, visible and hidden contacts and [transparent overdraw](../docs/research/rendering-simulation/particles.md#m7-overdraw-and-execution-cost) in 2D and 3D. Require unchanged headless outcomes. |
| GAP-RENDER-CUES | [Exhaust the particle pool](../docs/research/surfaces/cues.md). Check the warning, first response and [safe-side choice](../docs/research/surfaces/readability.md) across execution changes. |
| GAP-RENDER-RUBBLE | [Simplify a blocked route](../docs/research/surfaces/openings.md). Compare [destruction captures](destruction.md#m6-visible-rubble) with sweeps, movement and navigation through partial clearance and reload. |
| GAP-RENDER-PRESETS | Compare [per-view plans](../docs/architecture/presentation/presets/resolution.md) under conflicting demands. Inspect effective fields, refusal reasons and [switch costs](../docs/research/presets/switches.md). Reuse the [persistence and gameplay checks](presets.md) for every option. |
| GAP-RENDER-CAM | Give two cameras disjoint masks and debug overlays. Resize one and check routing, viewport bounds and history isolation in both. |
| GAP-RENDER-STREAM | Evict a product while a custom pass still uses it. Inspect [leases and fences](../docs/architecture/presentation/rendering-design.md#testable-contracts), memory recovery and unavailable-resource diagnostics. |
| GAP-RENDER-POST | Put a bright scene behind a translucent HUD. Compare the declared order of post-processing, color conversion and UI blending against a reference. |
| GAP-AA-METHODS | Compare moving silhouettes and pixel art at fixed internal and output sizes. Record edge stability, blur and cost per [supported method](../docs/architecture/presentation/anti-aliasing.md). |
| GAP-AA-PROFILES | Switch one camera's reconstruction mode during transparency and UI motion. Compare ghosting, overlay isolation, mask behavior and per-view history invalidation. |

### Workload and release policy

| Registry reference | Small comparison to consider |
| --- | --- |
| GAP-PERF-WORKLOAD | Repeat cold and warm traversal across a streaming boundary. Record shader compilation, stalls, frame or tick tails and peak residency under the [same workload](../docs/architecture/performance-design.md). Measure [ordinary traces](../docs/research/surfaces/devices.md) and [concurrent demand](../docs/research/surfaces/combined.md) separately. Compare [time to playable](../docs/research/presets/measurement.md) across tiers. |
| GAP-EXPORT-TRUST | Change one signed file and one required notice separately. Compare [package validation](../docs/architecture/delivery/distribution.md) and publication behavior under the platform's trust policy. |
| GAP-EXPORT-UPDATE | Extend [QUAL-09](../docs/architecture/delivery/qualification-design.md#future-contract-tests) with an interrupted delta and an untrusted update. Check last-good launch, saved data and redacted diagnostics. |
| GAP-NAV | If [navigation](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces) becomes an engine service, block and reopen a route. Compare reachability, replanning and unreachable diagnostics against a small known map. |
| GAP-WORLD | For an engine-owned generator, replay the [room seed](../docs/architecture/game-development-workflows.md#representative-profile-fixtures-proposed-registrations) after an edit. Compare stable IDs, topology and persisted changes. Distinguish game-owned generation. |
| GAP-STREAM | Run the [streaming checklist](streaming.md#lifecycle-checklist) for native chunks and 3D cells. Cross at speed, redirect a teleport and unload with a pending edit. Check first playable tick, visual readiness, peak memory, identity and effects on return. |
| GAP-RELEASE | Exercise opt-out, opt-in and retention expiry with synthetic diagnostics under the proposed [game release policy](../docs/architecture/game-development-workflows.md#product-capabilities-surfaced-by-the-traces). Inspect outgoing data, retained symbols and deletion. [Local app reports](../docs/architecture/tooling/copy-diagnostics.md) do not qualify a game's crash reporting. |

## Missing profile evidence

Use the [qualification ladder](../docs/architecture/delivery/qualification-design.md#qualification-ladder)
and [decision queue](../docs/architecture/decision-queue.md). These examples
do not select a target. Missing access leaves the affected claim incomplete.

| Registry reference | Evidence needed if selected |
| --- | --- |
| GAP-PROFILE-DESKTOP | Pin OS, devices, driver and adapters. Replay the required window, device-loss, install and update cases on that combination. |
| GAP-PROFILE-HEADLESS | Cold-load the selected server package without a display or audio device. Run the pinned tick trace and inspect its declared diagnostic surface. |
| GAP-PROFILE-WEB | Pin browser, host and supported capabilities. Exercise load, storage failure and context loss under actual host restrictions. |
| GAP-PROFILE-MOBILE | Pin OS and device class. Exercise touch, interruptions, suspension, resource recovery and budget measurements on hardware. |
| GAP-PROFILE-CONSOLE | Obtain authorized SDK and hardware access. Exercise package and lifecycle requirements for the selected target. Record only evidence allowed by its terms. |
| GAP-PERF-BUDGET | Complete the [budget worksheet](../docs/architecture/performance-design.md#reference-budget-worksheet) and review [trial limits](../docs/research/surfaces/measurement.md) before the run. Retain comparable samples and evidence for P1.4b signoff. |
