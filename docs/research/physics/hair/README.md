# How to choose a hair solver

[Production target](../../../architecture/simulation/hair/README.md) · [Released code and demos](practice.md) · [Learned updates](learned.md) · [Tests](fixtures.md)

**Recommendation for review.** Simulate selected guides and reconstruct
the rest. Begin with compliant position constraints. Preserve the option
of orientation and twist at every guide level. This gives short styles a
cheap path and lets a braid demand stronger mechanics without a new asset
format. Nothing here selects a library.

A guide describes **which curves move**. A chain or rod describes **what
can deform**. XPBD describes **how constraints are solved**. A rod can
use XPBD. A neural optimizer changes a different part of the computation.

| Candidate | Where it earns its cost | Why it falls short alone |
| --- | --- | --- |
| Skinning, baked motion or spring bones | Crops, a tied clump, distant animation and overload fallback | Limited independent motion and adaptation to moving contacts. |
| Root-to-tip chain projection | An inexpensive control for long, nearly inextensible tails | Directional corrections and artificial damping affect the rebound. No independent axial twist. |
| Extended position-based dynamics (XPBD) on guide points | Tunable stretch, bend, attachments and collision in a small iterative loop | Finite iterations leave residual error. A centerline cannot distinguish rotations about a straight segment. |
| Framed rods | Intrinsic curvature, torsion and directional stiffness for curls and braids | More state, rotational integration and contact work. A rod alone cannot enforce a weave. |
| [NeDO-style update](learned.md) | Candidate accelerator for an explicit energy minimization step | Needs matching energies, contact safety, model history and target evidence. No production hair win established. |

## Primary research and what to test

- [Müller, Kim and Chentanez, §§3.2–3.6](https://github.com/matthias-research/pages/blob/bfc4b63667c7/publications/FTLHairFur.pdf)
  combine dynamic follow-the-leader with velocity correction and grid
  friction/repulsion. Their visual curl treatment motivates a separate
  recovery test for actual rest curvature.
- [XPBD, §§4 and 7](https://github.com/matthias-research/pages/blob/bfc4b63667c7/publications/XPBD.pdf)
  and its [distance solve](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146/PositionBasedDynamics/XPBD.cpp#L14-L60)
  scale compliance by inverse squared step size and accumulate a multiplier.
  Compare convergence under equal work. [Small Steps, §4.2](https://github.com/matthias-research/pages/blob/bfc4b63667c7/publications/smallsteps.pdf)
  reuses contact candidates. Test fast moving collars with refreshed pairs
  and count their cost.
- [Kugelstadt and Schömer's Cosserat model](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146/README.md#L62-L67)
  has [position and orientation constraints](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146/PositionBasedDynamics/PositionBasedElasticRods.cpp#L20-L91)
  for stretch/shear and bend/twist. Test an end rotation on a straight
  lock before paying for frames throughout a groom.

[Next · Compare released implementations](practice.md) · [What would change the ranking](costs.md)
