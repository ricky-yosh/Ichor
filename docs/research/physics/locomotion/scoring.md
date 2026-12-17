# What would change the recommendation?

**Proposed thresholds, unmeasured.** Register timing, stability, slip,
impact and roster limits before [running the scripts](fixtures.md).
Publish each case, including misses. Randomize arm order. Compute paired
differences and 95% intervals resampling whole scenarios, never frames.

## Measure the player's command

- From the assigned tick, time the first 0.1 m/s change sustained for
  three ticks along the command (deceleration for a stop). Also time 90%
  target speed, reversal through zero and heading within 15° of target.
  Record overshoot, extra steps, missed commands and repeat braking after
  the correct response. Measure stopping distance until speed stays below
  0.1 m/s for six ticks. A turn through zero does not pass a stop test.
- Score the final visible pose after any IK. Mark heel and toe separately
  as planted within 2 cm of a surface and 0.1 m/s relative normal speed
  for ≥3 ticks. Measure tangential travel in that surface's frame per
  plant. Flag p95 above 3 cm. Review worst slip, missed plants, float
  and penetration duration on blind fixed-camera clips. Missing plants
  cannot earn zero slip. Report B/C/D's physical contacts separately.

## Separate staying up, landing and recovering

- On small shoves count needless braces, steps against intent, falls and
  time back on course. A clean slope crossing advances ≥12 m in ten
  seconds inside a 3 m lane without falling. Standing still cannot win.
- For powered bodies score a fall on torso/head support or pelvis below
  half standing height for six ticks. On severe hits separate saves,
  falls and failures. Measure head and torso impact speeds, impulse,
  clipping, joint-limit hits and repeated impacts. Track motor saturation,
  joint error, idle jitter and contact chatter. Review bracing and rolling.
  A successful rise cannot erase a violent landing.
- From impact or release of the obstruction, time upright support and
  then **30 consecutive ticks** of stable response to the latest command.
  Require upright walking with foot support, speed within 20% of target
  and heading error ≤15°, or a stable stop below 0.1 m/s for zero input.
  Report recovery among actual falls and the common down-start score.
  For the severe-hit comparison count every attempt. A save or a rise
  succeeds only after stable response under the same deadline.
  Fail timeout, rescue, reset, uncommanded warp, nonfinite state, missed
  collision or dual authority. Keep failed traces.

## Promotion questions

Require [replay, package and device checks](checks.md) at the target roster.
For C compare clean crossings against B on the original slope set. For D
compare clean crossings or successful return to command after severe hits
against the strongest qualifying B/C from development. Declare the
comparator and primary endpoint before testing. Both comparisons require
≥10 percentage points of improvement with the paired 95% interval above
zero.

Against that comparator, require the lower 95% paired bound on the change
in stair and down-start success to be ≥−5 percentage points for each.
For p95 slip require the upper bound on added travel ≤1 cm and the absolute
3 cm limit. Preregister hard limits for missing plants, clipping, impact
speed and impulse per body region. Missing limits or insufficient paired
cases leave the profile unqualified.

For the **player**, additionally allow at most one extra p95 gameplay tick
to respond and 10 cm extra p95 stopping distance versus A and B. Require the
game's absolute turn and visible-response limits even if A misses them.
For an **NPC**, use its declared path, reaction and recovery deadlines and
the cost of its whole group. A win for one companion cannot qualify a crowd.
Prefer the simpler passing option on a tie.
