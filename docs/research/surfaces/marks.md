# B · Paint a seam and a moving gate

[Decals](../../architecture/presentation/surfaces/decals.md) · [Checks](mark-checks.md) · [Controls](controls.md)

**Proposed, unverified.** Use the [same cells](shoreline.md) on dry,
black, opaque ground. Use a fixed overhead view around (0, 0, 16)
and front and oblique views of gate G at z = 21. Pin view transforms,
masks and landmarks. Give the 2 m wide gate an authored local checker
C, saved direction arrow A and an independent route fact.

## Controlled trace

| Tick | Action |
| --- | --- |
| 0 | Centre west-owned authored stripe R, 4 × 2 m, across x = 0 at z = 16. Put a forbidden parallel receiver 5 cm below. |
| 20 | Add east-owned saved stamp B, 2 × 1 m, concentric above R. Add saved dot D at (−3, 0, 16) and temporary dirt on west ground and G. |
| 60–140 | Translate G from x = −4 to +4 linearly, rotating 0° to 45° about Y. Transfer G, A and C together at 100. Switch mesh level there. Expire dirt at 120. At 140 add temporary scuffs to west ground and G expiring at 700. |
| 150–180 | Delete D at 150. Commit the checkpoint including G at 160. Retire west at 180. |
| 240–359 | Withdraw east. Require retirement and reuse of both cells’ slots by unrelated content. Deliver a stale pre-delete job at 300. |
| 360–599 | Restore east at 360, west at 420. Repeat in reverse load order and from a fresh process at the same checkpoint. |

At 180 and 360 require east halves of R and B plus G with C and A.
With both absent draw none. At 420 require both halves and one gate.
In the west-first restore show west halves alone at 360. Compare stable
IDs on the first restored frame, including after process restart.

[Next · Check lifetimes and overload](mark-checks.md)
