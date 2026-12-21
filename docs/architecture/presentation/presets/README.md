# Fast Preview, Balanced and Final

[Presentation](../README.md) · [Production references](../../../research/presets/README.md) · [Progress](../../../../PROGRESS/presets.md)

**Accepted direction.** Fast Preview, Balanced and Final are
[personal workspace choices](inspection.md#workspace-selection) shared
by the editor and CLI across restarts. [One-run requests](resolution.md#choose-the-preset-first)
expire. Neither changes the project's shipping configuration. Final must
match the named target or report why it cannot.

Reduce appearance work only. Keep input, simulation clock, controller
and physics authority, collision, navigation, water rules, gameplay
visibility and outcomes invariant. [Required cues](../../../research/presets/warnings.md)
must still warn eligible players without revealing hidden hazards.

**Proposed implementations and trial devices**

| Request | What the developer gets |
| --- | --- |
| **Fast Preview** | Reach controllable play quickly on the 8 GB M1 Air trial. Load prepared coarse assets and a small pipeline set first. Refine optional detail in the background. |
| **Balanced** | Start here for everyday editing. Keep material response, shadows, contacts and motion representative while leaving room for an edit and a second view. |
| **Final** | Rehearse the named shipping configuration, including its omissions, adaptive limits and platform-specific assets. The shipped Mac build might use cheaper hair than Balanced. |

## Proposed resolver

The backend [resolves](resolution.md) a request into typed settings for
the participating systems. The preset name belongs in the request and
evidence. Each consumer receives only its settings and dependencies.
Record the headless [gameplay reference](../../../research/presets/replay.md)
at M5. At M6 compare the views against it and run the editor
[restart and one-off case](inspection.md#workspace-restart-and-one-off-final).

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
