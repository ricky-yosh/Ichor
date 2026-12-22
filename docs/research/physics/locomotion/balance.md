# When should the character try another step?

**Proposed experiment inside B.** Does “weight outside the feet” predict
a fall early enough to help? Separately log when this simple threshold
would abandon the stride. A prediction may change targets. Only backend
contacts and motion establish whether the character actually fell.

## Three versions of one rule

**Common response.** On stationary, level ground take the convex hull of
confirmed load-bearing foot contacts in the support plane. Exclude swinging
feet. Pin the contact threshold, stance phase, margin and dwell time. All
versions have the same nominal stride, candidate one- and two-step placements,
[torso and swing-foot feedback](https://people.cs.ubc.ca/~van/papers/2007-siggraph-simbicon.pdf#page=3),
motor limits and brace. Exclude learned torque prediction. Hold the stride
inside the margin. Outside it, choose the least disruptive eligible step
that restores the margin. Brace if none qualifies. Freeze this response
and change only the estimator.

1. **Position.** Compute the mass-weighted center of mass (COM) of the
   physical links and any attached load. Project along gravity to the
   support plane. Test this point against current and candidate support.
2. **Add momentum.** Substitute [Hof's extrapolated position](https://doi.org/10.1016/j.jbiomech.2004.03.025)
   `x + v × sqrt(h/g)` in each horizontal direction. Here `x` is COM
   position, `v` its velocity relative to support, `h` effective pendulum
   height and `g` gravity.
3. **Check the step.** Also veto landings that cannot catch the predicted
   motion by touchdown. Check time left to swing, reach under available
   torque, toe clearance, grip and patch size. Test the second step before
   giving up. [Capture regions](https://ambarish.com/paper/Pratt_Goswami_Humanoids2006.pdf#page=2),
   [multiple steps](https://journals.sagepub.com/doi/10.1177/0278364912452673)
   and [step duration](https://pubmed.ncbi.nlm.nih.gov/22999377/) motivate this filter.

## Where the predictions differ

Illustrative lateral slice, `h = 1 m`, `g = 9.81 m/s²`, support from
−10 to +10 cm. These are calculations for the example only.

| Same situation except for… | Expected distinction to test |
| --- | --- |
| COM at +8 cm, moving at ±0.45 m/s | Both positions look safe. Outward momentum gives about +22 cm and may need a step now. Inward gives −6 cm and may settle without one. |
| COM at +12 cm, returning at −0.35 m/s | A threshold can give up early. The extrapolated point is around +1 cm. Check whether an unnecessary step or brace spoils the stop. |
| Same outward motion, clear tread vs blocked or too late | Momentum alone asks for the same step. A reachable patch permits recovery. A wall, sliding foot or missed deadline may call for a different step or protective posture. |
| Intentional start, turn or stop | A rule chasing a stationary point can brake every stride or step through a stop. Assess the intended landing, limit extra travel and release corrections once stable. |

Report slopes, steps and moving platforms separately from this flat test.
Check distinct tread patches in their own frames, surface velocity,
normal, predicted landing and edge clearance. Never bridge a gap with
a fictitious foothold. Variable height, sliding, rotation and hand support
weaken the model. In flight there is no support region. Use the common
airborne routine. Confirm touchdown only from backend contacts.

**When a richer rule can still fail.** [Safe-Stop §§5–6](https://arxiv.org/pdf/2609.02358#page=7)
tests emergency braking on a humanoid robot. A learned policy commands
velocities and separate estimators help select braking or damping.
The authors flag cases where continuing briefly could restore the ability
to stop. Compare a final braking step with immediate bracing, including
overshoot at a ledge. This result leaves ordinary stick release open.

Run all three on [paired scripts](fixtures.md), with equal tuning and
the same no-shove controls. Log prediction tick, contact patches, rejected
footholds, actual landing, false braces, late steps, input error and CPU.
Prefer the simpler rule unless the richer one saves crossings or reduces
false interventions without hurting [response or slip](scoring.md).
Use these signals only for analysis of D.
