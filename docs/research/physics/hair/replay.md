# What must agree after restore?

[State ownership](../../../architecture/simulation/hair/motion.md) · [Fixtures](fixtures.md) · [Replay protocol](../evaluation/benchmark.md)

**Proposed checks, unverified.** Fork at tick 69 of the moving turn and
at a pinned shoulder-contact tick in B. Save at a declared post-step
boundary. Continue to tick 600. In a fresh process, restore the checkpoint
and replay exactly the remaining pose, wind, proxy, detail and command
tracks. Compare with the uninterrupted branch starting at the next tick.

## Portable game save

Run 100 same-build replays per setting with full, reduced and hidden
cosmetic hair, then with cosmetic simulation disabled. Keep the same
gameplay inputs. Compare canonical gameplay hashes, queries, animation
events and saved style IDs and overrides. Permit a declared restart of
secondary motion. Recheck attachment, clipping and recovery on visible
runs. A preview override or past camera choice cannot rewrite the save.

Repeat with a gameplay grip engaged. Restore the authoritative interaction
proxy and release it once after reload. Require identical grip transitions,
body response and ordered gameplay effects even with the groom hidden.
Include an asset upgrade with a valid binding remap and a failed migration
that preserves the previous save.

## Exact simulation continuation

For a provider claiming exact continuation, pin the build, device, solver,
worker order, numeric policy, groom generation and model weights. Include
substep clocks, history, caches and pending inputs in the checkpoint as
required by the provider. Restore without resetting the solve. Screen
history can restart independently.

Compare raw-bit state hashes in stable guide order **at every tick**,
including positions, velocities, rotations and angular velocities where
present. Compare contact pairs, reset decisions, detail changes and ordered
effects. Save the first divergent sample and surrounding inputs. Playback
of recorded positions cannot pass this resimulation test.

Change the solver version, required model or topology to an incompatible
one. Require a typed rejection before stepping or replacing live state.
Tolerance-based cross-device similarity is a separate claim. Record
unsupported continuation explicitly.

[Next · Measure the complete path](costs.md)
