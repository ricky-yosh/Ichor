# Which scene should we prototype first?

Sketch one room for each of [the two reference games](../../decisions-made/game-targets.md). Start with movement. Choose the first evidence fixture for [M0](../../../PROGRESS/milestones.md#dependency-dag). Both dimensions and other genres remain in scope.

- **3D third-person shooter.** Imagine moving around a pillar while keeping a target in view. What controls the character's direction? What happens to the camera as the pillar passes between it and the character?
- **2D roguelike.** Imagine entering a room with one enemy. If the player stops giving input, does the enemy keep moving? The answer helps define how game time advances.

**Proposed first game fixture.** After the [two-client edit](../../architecture/tooling/agent-contract-map.md#first-headless-edit)
and first build, try the [2D room](../../architecture/game-development-workflows.md#representative-profile-fixtures-proposed-registrations).
Use one door, a pickup and a saved return to test movement and persistence
headlessly. Add the 3D arena for camera, contact and pose authority.
Reverse the game order if those risks matter more.

**Pick a first prototype** once you can describe one action and its visible result for both games. Prefer the scene that answers your most important open question with the least work. Then choose the [first target device](target-device.md).
