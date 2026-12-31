# Gatehouse: open and cross

Create two ordinary editable projects: one from the 2D template and one from
the 3D template. Each project contains the `gatehouse` Blood system and a
small original three-note cue linked to its `gate.opened` event. The 2D player
also has an original three-pose pixel harbor courier, with a sea-glass coat,
coral scarf and brass brow lamp. Its transparent atlas and published idle and walk clips
are bound to the Courier. The game requests a step on movement input
and holds the idle pose while opening the gate.

Use Python 3 and a built CLI from this checkout. Choose a new output folder
under an existing directory:

```sh
python3 tools/desktop/gatehouse.py "$HOME/Gatehouse Examples"
```

The builder writes both projects there, packages their scenes and linked assets,
plays and records the seven-tick sequence `jeedddd`, replays each recording, and saves local frame
captures as `gatehouse-2d-frames.json` and `gatehouse-3d-frames.json`.
It checks that using the gate too early produces no sound and the crossing
plays the chime once. Listen to `gatehouse-2d-open.wav` or
`gatehouse-3d-open.wav` alongside the frame files.

Open either project in the editor to inspect and edit `src/game.blood`,
`module.json`, and the `gatehouse-open` cue. The event cue is authored through
the public audio API and linked into each project. The 3D scene also has an
editable `IchorSun@1` direction on the Enamel Beacon. In the 2D project, edit
`art/gatehouse-hero.png` to redraw the resting pose and two strides, or
change their timing in `art/gatehouse-hero.animation.json`. Both assets are
imported through the CLI with Apache-2.0 attribution and distribution rights,
then the animation is published and bound to the existing player visual.

The 3D project has a persistent `Enamel Beacon` mesh on the left pier edge;
it has no game Actor or collision. Select it in Scene and choose **Edit model**
to inspect its source. The builder's `add_beacon` method in
[`tools/desktop/gatehouse.py`](../../tools/desktop/gatehouse.py) creates asset
`gatehouse-beacon` with eight `mesh.profile` samples, 16 radial segments, and
the published off-white `beacon-enamel` material. To reshape it in a regenerated demo,
edit the `[height_m, radius_m]` pairs in that method, then run the builder in a
new output folder. Keep the 180-degree X rotation: `mesh.profile` grows along
local +Y, and this game's view projects world +Y downward, so the rotation
maps the beacon's height toward world -Y. The builder reviews and applies
the mesh through `author.source.plan` and `author.source.apply`, publishes
the material, then packages the scene.

For a visual playthrough, open a project with `build/ichor open` and choose
**Build and play**. Select **Courier** (the declared start), then **Review
private run** and **Start playing**. Focus the game. On macOS, open
**Controls** to enable sound for new turns. Repeat the seven default inputs:
**J**, **E**, **E**, **D**, **D**, **D**, **D**. J dashes diagonally toward
the gate, the first E opens it and plays the linked chime, and the D inputs
cross the opening. The second E confirms the gate remains open.

An agent can play the same inputs without relying on shortcut assignments.

```sh
build/ichor play "$HOME/Gatehouse Examples/Gatehouse 3D" \
  --action-names diagonal_dash,interact,interact,right,right,right,right
```

The project and installed player use the scene's declared start when no
player is supplied. In the editor the recommendation still needs an explicit
choice. Search by object ID or name to try another eligible object. Selecting
the beacon edits scenery. It does not turn the mesh into the Courier.

The same [game source](gatehouse.blood) lays out a pier in the XY plane
for 2D and XZ for 3D. Railings and end stops use [physical sweeps](motion.md).
The planks, lights and arrow are landmarks. The gate becomes passable
only after contact and an explicit interaction. Try pressing E too early,
walking into the gate again, then using it. Each frame check requires the
player in view and each of the last four steps to look different. The 2D
capture checks the player's normalized object mask as well, requiring multiple
distinct hero silhouettes after removing position changes.

The generated project is ordinary editable source and can be
rebuilt with `build/ichor build "$HOME/Gatehouse Examples/Gatehouse 2D"` or
the matching `Gatehouse 3D` path.

## Hear the game mix from the CLI

```sh
build/ichor play "$HOME/Gatehouse Examples/Gatehouse 3D" --actions jeedddd --audio "$HOME/first-crossing.wav"
```

Choose a new file. The CLI verifies the owner-only `run.audio` result for
the just-played batch before writing a private mono 48 kHz PCM16 WAV.
It prints a game cue count and SHA-256. The mix starts at the first sound
or cinematic bed. A silent batch leaves no file. Use a separate play for
`--capture`, which advances one turn per image. The service retains only
the latest batch for audio.

After changing a cue, cook, activate and link it again, then republish
the content. A code-only build reuses the previously published assets.
See [footstep bindings](footsteps.md) for the publication workflow.
