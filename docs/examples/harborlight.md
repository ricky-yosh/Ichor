# Harborlight in the Sea Glass editor

Follow a sailboat past a striped lighthouse across three camera shots.
The [builder](../../tools/desktop/harborlight.py) generates the meshes,
palette, material, animation and Foley click locally under the repository's
[Apache-2.0 license](../../LICENSE).

Use Python 3 and a [desktop build](../../README.md#try-the-beta-on-apple-silicon)
from this checkout. Choose a new folder under an existing directory without
symlinks. With Linux headless tools in `build/`, run only the first command
to verify the scene. The walkthrough needs the desktop editor.

```sh
python3 tools/desktop/harborlight.py "$HOME/Harborlight Demo"
build/ichor open "$HOME/Harborlight Demo/Harborlight"
```

The first command creates a private folder, authors the project through
the headless CLI, publishes it locally, checks the frames and audio, then
closes the service. It refuses existing folders, even empty ones. Keep the
project private. To regenerate it, choose another folder.

1. Choose **Check this session**. Confirm the project and choose **Open this
   scene**. To keep the original view beside the camera, choose **Split
   across** from the Scene pane menu. Press Command-K or Control-K and
   search for **Cinematics**. Enter `harborlight` in **Source ID** and choose
   **Inspect**, then **Sample published**.
2. Enable **Follow scrubbing**. Drag the **Time** ruler above **Shots** and
   release to see the published camera. Dragging **Shots** can move the
   selected cut and create a private draft. For exact cuts, open **Timing**,
   enter a value in **Go to tick** and choose **Set playhead**.
   Compare 95 with 96 (A to B, Deck) and 239 with 240 (B to C, Beacon).
   The shot labels show camera IDs. Look for the sail in B and the lighthouse in C.
   Return to 144 and look for the same sail position in shot B. The CLI
   checks the repeated frame hash and the click at sample 115337, 137 samples
   into that tick.
3. With the saved source loaded and **Follow scrubbing** on, choose
   **Play silently**. The camera shows occasional published stills with
   their capture ticks. Watch the moving ruler for the current playhead.
   A cut or slow reply can leave a gap. Pause for an exact frame.
   Making a private edit stops those automatic stills.
4. With another pane visible, focus **Cinematics**, search **Maximize**,
   then **Restore layout**. Check that the playhead and pane arrangement
   survive. In **Scene**, select the boat and check the **Point & Tell**
   target against **Sail** without sending a task.

Close the editor and run `build/ichor close "$HOME/Harborlight Demo/Harborlight"`
to stop the service. Reopen the same project with the second command.
