# Character Control · who makes the next step?

**Research candidate [GAP-PHYS-LOCOMOTION](../../../../PROGRESS/scope-review.md).**
Published [robot trials](evidence.md) report learned walking and recovery
without runtime walk clips. A responsive stop, convincing landing and
reliable restart on Ichor's rigs remain open. No approval, dependency or runtime result.

## Two learned methods to test first

These are the first two research priorities after establishing A and B.
The order favors testing the full capability over the cheapest prototype.

1. **ReLoco-style direct control (D).** Test the harder question first.
   One policy reads intent and body state and drives joints through walking,
   falling, getting up and resuming the latest command. The authors report
   this on a robot. Try the training method on a game humanoid with explicit
   stop and turn examples. Budget for new training and simulator calibration.
   Assume no reusable weights or released trainer.
2. **DReCon-style learned balance and motion corrections (C).** Keep a motion-matched performance,
   learn only the changes to joint targets and keep authored get-up.
   This tests what learning adds when artists still control the gait.
   Compare with the same powered body following rules (B).

These span different runtime choices. [AMP and MimicKit](evidence.md)
inform the direct trial, but their available examples leave gaps in
stopping or self-initiated recovery. DeepWoc remains a Unity reference.

## Which character?

- **Player.** Start with conventional movement, clips and foot IK (A).
  Try C when physical reactions matter and the gait must stay authored.
  Prefer D only if it also meets the player's stop, turn, foot-plant and
  replay limits and improves recovery over the simpler options.
- **NPC.** Keep A for crowds. For a companion jostled on steps, start with B
  if body contact matters. D is the most interesting challenger when a
  stumble, fall and return to a changed destination should flow together.
  Qualify the actual roster. Keep B if the policy adds no measurable benefit.

[Methods and evidence](evidence.md) · [Controller boundary](control.md) ·
[Balance and stepping](balance.md) · [Training and transfer](transfer.md) ·
[Four-way trials](fixtures.md) · [Scoring](scoring.md) · [Qualification](checks.md)

If qualified, [Character Control](../../../architecture/simulation/physics.md#character-control)
would expose per-character choice for the [3D action game](../../../architecture/game-development-workflows.md#3d-third-person-action-game).
[Jolt is a comparison baseline](../../../decisions-made/physics-backends.md).
Native 2D movement and one-way platforms keep their [own trials](../evaluation/stages.md).
