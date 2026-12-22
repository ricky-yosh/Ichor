# Which build does Final represent?

[Resolver](../../architecture/presentation/presets/resolution.md) · [Candidate devices](../surfaces/devices.md) · [Comparison](replay.md)

**Illustrative project choices.** Run all three requests on each
matching machine. Hold 1920 × 1080, scale 1, fixed common AA, 60 Hz
and 60 simulation ticks/s. Test variable scaling separately. Device
support, these recipes and the budgets remain unverified.

| Trial host | Example shipping intent to test |
| --- | --- |
| M1 MacBook Air, 7 GPU cores, 8 GB, native arm64 | Use the Mac columns for [3D](../../architecture/presentation/presets/matrix.md) and [native 2D](../../architecture/presentation/presets/native-2d.md). Keep cards and local skin even at close range. |
| M2 Mac mini, 16 GB, native arm64 | Start with that art set. Try close skin diffusion, shadowed local fog and longer visual prefetch. Retain the half-size quay mirror. |
| Ryzen 5 5600, 16 GB, RTX 4060 8 GB, Windows x64 | Try full-size quay reflection, finer near meshes and bound followers on leads. Keep crowd cards, conventional shadows and native 2D layer ordering. |

## A comparable target

Expand each example into a complete, versioned project recipe before
testing. Pin the shipping variant, OS and architecture, allowed adapter
and driver range, renderer, output, budgets, field values, adaptive
rules, shader and asset manifests, texture encodings and build IDs.
Test Metal on Mac and D3D12 on Windows only if supported. Missing
evidence leaves a candidate. Cross-host planning can list requirements
but cannot show a matching Final frame.

Godot's [custom export tags](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/export/feature_tags.rst#L156-L166) may
apply only in the exported game. Test this risk directly. Give the
shipping variant a texture format different from the editor default.
Require both Ichor preview and package to select the shipping product.
On that target compare effective field digests, product keys, graph
features and captures at matching views and inputs. Check transition
thresholds and reasons under identical pressure inputs. Log actual
adaptations too. A policy range alone cannot justify a different
selection algorithm.
Exclude editor overlays from image comparison and price editor overhead
separately. A matching configuration still needs independent
[device qualification](../../architecture/decision-queue.md).

[Next · Try to break the match](negotiation.md)
