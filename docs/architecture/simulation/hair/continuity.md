# Keep locks continuous through cuts and crowds

[Hair motion](README.md) · [Playback and authority](motion.md) · [Transition tests](../../../research/physics/hair/fixtures.md)

**Proposed, unverified.** Keep stable guide identities across budgets.
Record each change, trigger, effective tick and history policy so a
developer can distinguish a genuine reset from a dropped frame.

## What should reset?

| Event | Simulation | Presentation |
| --- | --- | --- |
| Fast turn or ordinary pose blend | Follow sampled intermediate roots and swept contacts. Preserve inertia. | Interpolate continuous samples. |
| Camera cut only | Continue the same world motion. Schedule any requested detail change separately. | Invalidate the affected view's screen history. Other views continue. |
| Teleport or discontinuous animation jump | Never integrate across the gap. Rebase a compatible lock by the rigid delta, rotate relative velocities and retest contact. Otherwise reseed from the new posed groom, clear incompatible velocities and caches, and project out of collision. | Publish a fresh history pair at the destination. Suppress streaks and stale bounds. |
| Seek, restore, incompatible rebind or long absence | Restore a compatible checkpoint and resimulate, or warm a posed fallback against current proxies for a bounded interval. | Report fallback and source tick. Drop old interpolation history. |

## One close-up among many characters

1. Rank cosmetic groups by projected size across active views, motion,
   upcoming contact and authored importance. Reserve close-up capacity.
   Use separate promotion and demotion thresholds, minimum dwell time
   and a per-frame transition allowance. Include both old and new buffers
   in the reservation.
2. Spend first on the fringe, silhouette, tied locks and contact regions.
   Farther away, retain representative guides, reduce update cadence and
   reconstruct followers between samples. Use an authored animated shape
   where motion is subpixel. Preserve swept coverage across skipped ticks.
3. On demotion, restrict displacement and velocity relative to the rest
   groom into the coarser set. On promotion, reconstruct missing samples
   and velocities from their parent guides. Align rotations along the
   shortest arc. Preserve the sides of parts, braid order and current
   contact normals. Rebuild incompatible solver history.
4. Project new samples against current colliders. Blend the residual
   deformation over a bounded overlap, checking contact again during the
   blend. Retire the old state after its final consumer. If promotion
   cannot fit, hold the valid cheaper state and report delay. Stagger a
   crowd's work instead of initializing every character in one frame.

[Next · Compare solver choices](../../../research/physics/hair/README.md)
