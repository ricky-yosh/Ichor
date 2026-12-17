# Proposed 3D settings

[Intent](README.md) · [Native 2D](native-2d.md) · [Resolution](resolution.md)

Read across by feature. **Final here illustrates one project's Mac
shipping target** for the M1 Air trial. The column comes from that
target's recipe. Another target can differ in either direction.
All choices await [comparison](../../../research/presets/replay.md).

| Subsystem | Fast Preview | Balanced | Final · example Mac target |
| --- | --- | --- | --- |
| [Hair motion](../../simulation/hair/continuity.md) | Posed distant shapes and sparse cosmetic guides near contacts | Adaptive guides with close-up locks and swept proxies | Bounded guide groups on leads, authored crowd motion |
| [Hair shading](../character-shading/hair.md) | Cards, directional highlight and coverage mips | Denser cards or bound followers, transmission and self-shadow | Cards with a fitted scatter term and a fixed shadow budget |
| [Skin](../character-shading/skin.md) | Local curvature approximation | Screen diffusion on close faces and local shading at distance | Local diffuse approximation with authored thin-region transmission |
| [Atmosphere](../atmosphere/README.md) | Analytic haze, height fog and moving layers | Small shadowed fog grid and cloud shadows | Height fog, selected local volumes and moving layers |
| [Water](../surfaces/water.md) | Coarse shore, analytic absorption and sky probe | Local flow, shallow foam, planar reflection near the player | Flow, depth foam and half-resolution planar reflection on the quay |
| [Geometry](../geometry/lod.md) | Conventional coarse levels with protected silhouettes | Tighter projected error near the view, staged transitions | Cooked mesh chain and authored distant proxies |
| [Visual streaming](../geometry/streaming.md) | Base products first, short refinement queue | Prefetch adjacent detail and reserve overlap for edits | Target texture variants, bounded cache and shipping prefetch policy |
| [Particles](../../../research/surfaces/cues.md) | Batched sprites, shed optional spray first | Denser bursts and cosmetic plane contacts | Bounded sprites and reserved hazard fallback |
| [Lighting](../../../research/subsystems/presentation/lighting.md) | Direct shadows and baked fill | Filtered shadows, local probes and selective screen reflections | Filtered key shadows, baked fill and probe misses resolved to sky |
| [Destruction](../../../research/surfaces/openings.md) | Coarse rubble, omit decorative shards | More shards, dust and close rubble detail | Bounded debris with baked distant rubble meshes |
| [Marks](../surfaces/marks.md) | Masked patches and protected cues | More material channels and overlap | Capped projectors and local gate attachments |

Tune cosmetic guide motion, mesh error and shading independently.
Keep [authoritative motion](README.md) outside every preset. Preserve physical units, skin tones and authored shape. Apply
[gameplay and visibility constraints](../../../research/surfaces/quality.md)
before spending anything on decoration. A required mirror on the
[floodgate](../../../research/presets/replay.md) supersedes a probe preference.

[Next · Bind the target](../../../research/presets/targets.md)
