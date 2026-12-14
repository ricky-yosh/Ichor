# How marks reach a material

[Proposal](../../architecture/presentation/surfaces/decals.md) · [Painted gate](marks.md) · [Budgets](costs.md)

## Evidence and limits

- **Shipped games.** Quake III [filters faces and avoids duplicate receivers](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/renderer/tr_marks.c#L152-L183)
  and [recycles old marks](https://github.com/id-Software/Quake-III-Arena/blob/dbe4ddb10315479fc00086f08e25d968b4b43c49/code/cgame/cg_marks.c#L88-L100). That is useful for
  temporary paint. It supplies no save policy. Doom 3 stores
  [surface and vertex references](https://github.com/id-Software/DOOM-3/blob/a9c49da5afb18201d31e3f0a429a037e56ce2b9a/neo/renderer/ModelOverlay.cpp#L178-L202) and
  [copies current positions](https://github.com/id-Software/DOOM-3/blob/a9c49da5afb18201d31e3f0a429a037e56ce2b9a/neo/renderer/ModelOverlay.cpp#L307-L343), discarding bad
  references. Changed topology still needs a mapping.
- **Released engine.** Godot 4.5 uses [clustered decals and an atlas](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/Decal.xml#L7-L12).
  Mobile displays up to eight per mesh and Compatibility lacks decals.
  [Default ordering](https://github.com/godotengine/godot-docs/blob/33e08e14c517541fac3d9069e82fb3ee2fc99a10/tutorials/3d/using_decals.rst#L195-L202) can change with the view.
  In 2D its [child masks](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/doc/classes/CanvasItem.xml#L623-L625) restrict nesting.
  Test a flipped masked sprite under a second clip before assuming
  that a toolkit can compose both.
- **Engine documentation.** Unity HDRP describes [projector and mesh restrictions](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/understand-decals.md#L20-L36),
  [layer and angle controls](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/decal-projector-reference.md#L38-L41), [channel masks](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/decal-material-inspector-reference.md#L17-L22)
  and [draw order and bias](https://github.com/Unity-Technologies/Graphics/blob/52dcb5726277b769559de8bf0155f7b021bea913/Packages/com.unity.render-pipelines.high-definition/Documentation~/decal-material-inspector-reference.md#L55-L58). Matching names across
  methods do not guarantee matching receiver support.

## Smallest useful comparisons

| Surface | Try first | Change course if |
| --- | --- | --- |
| Uneven terrain | Clip a bounded projector against opaque receivers. Compare geometry clipping with reading visible depth and receiver IDs into a material buffer. | Rebuilding triangles stalls on edits or projected volumes waste bandwidth. Measure both at equal covered pixels, including MSAA edges and grazing angles. |
| Moving gate | A local mesh patch avoids projecting onto passers-by. Check bias at oblique views. | A local projector wins on rigid curves without bleed. Deforming paint needs verified chart or skin attachment when rigid anchors slide. |
| Dense graffiti | Bin visible projectors into tiles for material evaluation. Compare an atlas of precomposed static layers. | Use baking only if it saves more than invalidation, padding and upload cost. Reproduce exact order with interleaved dynamic marks or split the bake. |
| Native 2D | Masked sprites preserve authored draw order. | Cache static tile paint if redraw cost dominates and scrolling, edits and layer changes remain exact. |

[Next · Bound lifetime and cost](../../architecture/presentation/surfaces/marks.md)
