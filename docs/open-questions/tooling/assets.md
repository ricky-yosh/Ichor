# How does an authored asset reach a running game?

Start with the [local import and refresh workflow](../../examples/import.md).
Follow a mesh with material and texture dependencies through import,
reimport and export. Compare a proposed streamed audio path. Which parts
of identity, invalidation and loading can both paths share?

**Validation case.** Rename an input texture, rebuild, and inspect the material from a headless session. Decide which identity should survive the rename and which diagnostic should appear if a dependency is missing.

[Music composition](../../decisions-made/music-authoring.md) is agreed.
Which [authoring and exchange path](../../research/creator-workflows.md#composing-for-play)
preserves a second edit and links its exact revision to the game?

[Asset basics](../../engine-concepts/assets.md) · [M4 package and reimport cases](../../architecture/delivery/asset-workflow.md#added-end-to-end-assertions)
