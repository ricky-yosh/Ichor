# Change footsteps by surface

Try a short walk in a new [2D game](new-game.md). From the Ichor checkout,
create a project and replace the template's movement system with
[footsteps.blood](footsteps.blood).

```sh
game="$HOME/Ichor Games/Footsteps"
build/ichor new "$game" --template 2d --headless
cp docs/examples/footsteps.blood "$game/src/game.blood"
build/ichor build "$game"
build/ichor play "$game" --actions ddddd
build/ichor open "$game" --trust-code
```

The last step lands on grass. The game emits `walk.step` with the player's
ID and the current surface. It works silently until you bind a cue. The
trust flag lets this local project run native code. Use it only for code
you trust.

## Make a cue in Music

1. Choose **New cue**, enter `walk.step` and fill in the source rights.
   Leave the score empty. Confirm modification and distribution rights,
   then choose **Review saving source** and submit.
2. Under **Original takes**, choose **Make a sweep** or **Import a WAV**.
   A short, low sound works well for stone. Give the take a unique ID,
   for example `stone-a`, and check its rights. Choose **Prepare local
   preview**. On macOS you can **Listen to take** before sharing it with
   the project. Review and submit **private preparation**, then **adoption**.
3. Adopt three more takes named `stone-b`, `wood-a` and `wood-b`. Try a
   higher pitch for wood. Add each saved take as a layer. Under **Edit
   layer**, set **Surface** to `stone` or `wood` for the matching pair.
   Keep the weights equal. Choose **Use for unknown surfaces** on the
   `stone-a` layer. A mapped cue needs a surface on every layer, one
   fallback and no score notes.
4. Review and submit the cue edit and **Review publication**. Enter
   `walk.step` as the **Event name**. Review the binding, activate it,
   choose **Read project content** and review the link to that revision.
   Build and publish the linked content in **Assets**.

## Play the walk

In **Build and play**, build against the new content and start a fresh
run. On macOS choose **Enable sound for new turns**. In manual mode press
**D** five times. Steps one and two use different stone takes. Three and
four use different wood takes. Grass has no entry, so step five uses
`stone-a`. **Listen to latest turn** is available with automatic sound
off. Stop listening before auditioning another cue.

The service chooses takes using the run seed and tracks previous choices
per emitter and surface. The same binding and actions give the same
choices when [installed](../../player/README.md). The installed terminal
player reports the selected layers in `intents` and makes no sound. Each
saved player keeps its own variation history.

For automation use `run.audio` with the same world, revision, observation
and content generation as the last successful `run.play`. It requires
the original writer, profile and build permission. An empty turn returns
no audio. Use shorter batches if the mix exceeds 32 voices or 60 seconds.
The [end-to-end test](../../integration/footsteps_tests.blood) compares the actual
samples with an audition, revokes the source rights and checks that a
previously installed copy keeps its own sequence.
