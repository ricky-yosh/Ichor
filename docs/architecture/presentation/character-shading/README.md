# Character shading

[Rendering](../rendering.md) · [Evidence and alternatives](../../../research/character-shading/README.md) · [Milestones](../../../../PROGRESS/character-shading.md)

**Proposed 3D target.** In a dialogue close-up, turn a head from soft
light into a hard rim. Keep the part, curls and fine silhouette legible.
Highlights follow the locks, light passes through the fringe and locks
cast moving shadows on each other and the face. Preserve skin tone,
freckles, pore highlights and the change from a softly lit cheek to a
translucent ear. No glow through a blocked head, waxy blur or trails.

Pull back into a moving crowd. Keep each character recognizable through
detail changes and cuts. On smaller devices allow fewer flyaways, simpler
highlights and less diffusion. Still require stable coverage, depth order,
plausible shadowing and the same authored complexion. Test that path
without temporal history, ray tracing or a per-pixel fragment pool.
Neither device class is qualified.

**Recommendation.** Start with relightable cards and local skin shading.
For close-ups compare strands, richer fiber lighting and diffuse-only
screen filtering with thin-area transmission as independent upgrades.
Keep each upgrade replaceable so a silhouette problem can be solved
without changing the skin model or hair simulation.

## One asset, independent choices

- **Ichor owns** versioned material meaning, units, color spaces, texture
  channels, stable surface and groom group IDs, binding and fallback
  relationships. Cook [hair](hair.md) and [skin](skin.md) products from
  the same sources across targets. Record source hashes, recipe, scale,
  generator version and product dependencies. Keep the last good generation
  on invalid maps, broken bindings or failed reload.
- **Artists and agents** use the same [typed reads and revision-checked
  edits](../../tooling/agent-authoring.md). Adjust one lock's roughness or one ear's thickness,
  rebuild, undo and compare the same camera frame. Inspect requested and
  effective variants per view, missing inputs, fallback reason and pass
  captures. Preview overrides leave source values and gameplay unchanged.
- **The renderer owns** shader fits, pass order within declared dependencies,
  private tables, buffers, sampling, history and device-specific budgets.
  Require a declared cheaper product or report unsupported. Never silently
  recolor an asset to hide missing lighting.

The later **Fast Preview / Balanced / Final** comparison should vary
representation and density, coverage and reconstruction, fiber lobes,
inter-fiber scatter, shadow layers and resolution, diffusion scale and
tap count, transmission and history. Preserve authored distances in
millimetres when changing pixel density. Measure combinations before
assigning any preset or backend.

**2D transfer.** Reuse color metadata, coverage-preserving sprite mips,
painted flow or thickness masks and moving-edge tests. Layered sprites
alone supply neither a 3D fiber volume nor physical light paths through
a head. A rendered 3D portrait can use the full path.

[Next · Compare hair paths](hair.md) · [Separate skin transport](skin.md)
