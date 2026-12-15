# Fast Preview, Balanced and Final

[Presentation](../README.md) · [Production references](../../../research/presets/README.md) · [Progress](../../../../PROGRESS/presets.md)

**Proposed design.** Choose what the developer needs to see. Keep
one game, one simulation clock and the same authored inputs.

| Request | What the developer gets |
| --- | --- |
| **Fast Preview** | Reach controllable play quickly on the 8 GB M1 Air trial. Load prepared coarse assets and a small pipeline set first. Refine optional detail in the background. |
| **Balanced** | Start here for everyday editing. Keep material response, shadows, contacts and motion representative while leaving room for an edit and a second view. |
| **Final** | Rehearse the named shipping configuration, including its omissions, adaptive limits and platform-specific assets. The shipped Mac build might use cheaper hair than Balanced. |

## One decision at the boundary

The backend [resolves](resolution.md) a request into typed settings for
the participating systems. The preset name belongs in the request and
evidence. Each consumer receives only its settings and dependencies.
Changing a view never authorizes a gameplay change. A [one-run selection](resolution.md#choose-the-preset-first)
takes precedence over the [saved workspace choice](inspection.md#workspace-selection).

Use the [3D matrix](matrix.md) and [native 2D matrix](native-2d.md) as
starting hypotheses. No combination, minimum device or performance
claim has qualified. The [four audit checks](../../../research/surfaces/audit.md)
still apply.

## Two common questions

- **Why does the water look different?** [Inspect the active view](inspection.md)
  and compare the requested reflection, effective path and first frame.
- **Can I change this during play?** [Check the activation plan](changes.md)
  before editing. The old view stays identifiable until a complete
  replacement can take over.

[Next · Compare settings](matrix.md) · [Test all three](../../../research/presets/replay.md)
