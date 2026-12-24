# Which scene should we use for the first qualification fixture?

The [reference genres](../../decisions-made/game-targets.md) are a 3D
third-person shooter and a 2D roguelike. Both have editable examples.
The [M0 review](../../../PROGRESS/milestones.md#dependency-dag) still
needs a scene, target and expected observations.

- **3D shooter.** In [Signal Ridge](../../examples/editable-games.md#signal-ridge), a pillar blocks the first shot. Trace how movement and aim change the next shot. What should the camera show when the pillar hides the target?
- **2D roguelike.** In [Lantern Vault](../../examples/editable-games.md#lantern-vault), compare collecting the key and opening the gate with waiting a tick. Which actors should move when the player waits?

**Proposed first game fixture.** After the [two-client edit](../../architecture/tooling/agent-contract-map.md#first-headless-edit)
and first build, try the [2D room](../../architecture/game-development-workflows.md#representative-profile-fixtures-proposed-registrations).
Use one door, a pickup and a saved return to test movement and persistence
headlessly. Add the 3D arena for camera, contact and pose authority.
Reverse the game order if those risks matter more.

Record one action and its visible result for both games. Choose the
scene that best isolates the risk and name the [target device](target-device.md).
