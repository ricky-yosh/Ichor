# Play an Ichor game

Get **Ichor Player**, the exported game folder and the release’s 64-character
SHA-256 hash from a builder you trust. Confirm the hash
independently of the downloaded folder. Games run native code with your
Mac account's permissions. A matching hash checks the files. It cannot
confirm the publisher's identity.

This local build runs on Apple silicon Macs. You can play offline without
the editor, project source, developer account or compiler.

## Install with Finder

1. Open **Ichor Player** and select **Install a new game**.
2. Click **Choose export…** and select the folder containing `manifest.json`.
3. Click **Choose parent folder…** and select a folder you own on the
   startup disk, such as Documents. Edit the suggested `My Game` name
   in **New installation folder**. Leave that final folder for Ichor to
   create. Choose an unused name outside the export and avoid symbolic links.
4. Paste the independently supplied hash into **Trusted SHA-256**. Choose
   **Review installation** and check both paths and both lines of the hash.
   **Back** lets you correct a mistake.
5. Choose **Verify and install**. Ichor creates a new installation and
   returns to the launch form with your destination and hash. The game
   stays closed until you review and run it.

If the destination already exists, use a fresh name or choose **Open an
installed game** to play an earlier installation. To update an existing
installation, follow the Terminal steps under **Save and recover**.
You can type or paste full paths into either field. In Finder,
Option-Command-C copies a selected folder's path.

## Open an installed game

Open **Ichor Player** or launch `ichor-player` with no arguments. Click
**Choose installation…** and select the folder containing `installed.json`,
or paste its path into **Installation folder**. Enter the
64-character lowercase SHA-256 hash you received independently from the
builder. Leave the scene and player IDs blank for the defaults.

Select **Review game**. Check both lines of the hash, the folder and any
IDs. Select **Back** to make changes or close the window to cancel.
Choose **Verify and run game** only if you trust the builder. The player
checks the installed release before starting it. The setup form starts
blank each time.

## Install and start in Terminal

Open Terminal in the folder containing `ichor-install` and `ichor-player`.
Replace the example package location and hash below with yours. Pick a
separate installation folder for each game. Keep it outside the downloaded
game folder.

```sh
game="$HOME/Library/Application Support/Ichor/My Game"
package="$HOME/Downloads/My Game"
release="paste-the-trusted-hash-here"
./ichor-install verify "$package" "$release"
./ichor-install install "$game" "$package" "$release"
./ichor-player "$game" "$release"
```

Verification checks the package without running it. Installation checks
host requirements and makes a private copy of the game. Keep the release
hash for future launches. Use only the last command to resume.

The first playable scene opens by default. If the author gives you a scene and
character ID, append `--scene scene-main --player root` with those IDs.
Each pair has its own progress.

## Controls and sound

| Action | Control |
| --- | --- |
| Move | Arrow keys, WASD or the direction buttons |
| Wait one turn | Period, Space or **Wait** |
| Save | Command-S, Control-S or **Save** |
| Leave | Escape, Q, **Quit** or close the window |

In the starter, move up twice and right six times to reach the green exit.
At tick zero, a scene can show just the starting scenery. Click an action
below the picture or press its shortcut to start. If available, **Wait**
advances one tick. The panel above the picture shows the game's instructions
and progress. Scroll for longer text.

Scene games start in manual mode. If the game defines an idle action,
**Run continuously** uses its fixed tick rate. Each tick takes the next
button or key press, or idles if none is waiting. The player processes up
to four ticks at once. The dropped count shows missed time slots when it
cannot keep up. Your game’s tick counter still advances one turn at a time.

Choose **Pause** to return to manual mode. Changing keys, saving, closing
the window, losing focus and interruptions of five seconds or more also
pause play. A batch already running can finish. Pending timed presses
clear. Select **Run continuously** to resume.

| Scene game action | Default keys |
| --- | --- |
| Turn left or right | Z or C |
| Aim or fire | T or F |
| Interact | E |
| Dash or jump | X or J |
| Restart the current game | R |

Scene games can replace the default actions and add their own. The buttons
below the picture show the active game's labels. Scroll to see more. Use Tab
to move focus and Enter to activate an action. A number in parentheses
identifies an action with no shortcut.

Select **Change keys**, choose an action, then press a letter other than Q,
a digit or period. Reassigning a key leaves the previous action available as
a button. Use **Remove shortcut** to clear the binding or Escape to cancel.
Select **Back to game** to resume. The arrows follow WASD and Space follows
period. Focused action buttons use Space to activate. Changes last for this
window and never modify the game or its save.

In Lantern Vault, walk right twice to
reach the key and wait a turn to take it. Stand on the green gate and
press E to open it. The arena uses a following camera. Turn with Z and C
and press F to fire.

Sound starts muted. Select **Sound on** to play linked music once. Movement,
pickup and other linked effects can play over it. **Mute** stops all clips
and clears queued sounds. Losing focus also mutes the player. Returning
to the window or opening a save never replays old sounds.
If the game has no linked sounds, the button
stays hidden. **Silent mode** means the system playback helper is unavailable.
You can keep playing. If playback fails, check the Mac's selected output
and try **Mute** followed by **Sound on**.

The starter plays its victory cue at the exit. In Lantern Vault and the
arena, a linked `level.one.complete` or `level.two.complete` takes priority
over `victory` for the corresponding game. The vault can also play
`gate.opened`. Direct `move` and `fire` bindings take priority, with
`player.step` or `footstep` and `shot` as fallbacks. Custom scene games
use their exact event names. The `music` binding plays only on enabling sound.

When the game names a surface, the linked cue selects a matching variation
or its declared fallback. Each saved player keeps a separate no-repeat
history for each emitter and surface, even while muted.

The player mixes up to 32 linked effects per input batch in event order.
Each batch’s mix and the music each use one of four playback slots. If all four
are busy, the player skips the incoming clip. Existing clips finish on
their original audio, with a 65-second safety timeout for the helper.
Open the updated release to hear revised bindings. A running window
stays on its selected release.

For text controls, run `./ichor-install play "$game" "$release"`. Type
`w`, `a`, `s`, `d` or `.` and press Enter. You can combine moves.
The same scene game letter keys work here. Enter `q` to quit. The terminal
plays silently and saves each successful line. With `--actions`, scene games
can return `intents` for the current batch or `audio_error` such as
`mixer.full` above 32 effects. These observations omit samples and private
history. Shorter batches retain sound timing. The terminal uses the same progress as
the window. For a scene game, enter one command per line to assign a
shortcut, clear it or play a numeric action. Replace 42 with a listed code.

```text
:bind 42 k
:clear 42
:action 42
```

Terminal shortcuts last for the current play session.

## Save and recover

The window keeps moves in memory until you save. When leaving with unsaved
moves, choose **Save and quit**, **Keep playing** or **Quit without saving**.
After an unexpected shutdown, reopen the same release to resume the last
successful save. Closing without saving loses later moves.

Close all running copies before updating. Back up the entire installation
folder, including `installed.json` and `saves`. Keep the previous trusted
hash. To update, run the install command again using the new package folder
and its trusted hash. If the builder supplies a save mapping, append the
path to their `mapping.json`. A failed update leaves the previous release
selected. Use its hash to play again.

A scene game saves the actors, inventory or other game data, current turn,
and pending collision results together. An update must understand that
world. An unlock mapping cannot convert a starter save to a scene game,
change the simulation settings or translate a different game data format.
If the installer reports `save.incompatible`, keep the old folder and
install the new game in a separate folder. The new game starts fresh.

To inspect the active release or go back after a successful update, use
the trusted hash of the currently installed update for `new_release`.

```sh
new_release="paste-the-trusted-update-hash-here"
./ichor-install status "$game"
./ichor-install rollback "$game" "$new_release"
./ichor-player "$game" "$release"
```

Rollback opens the previous release's own saved progress. Reinstalling the
update resumes its separate progress. To remove installed releases and keep
saved games, run `./ichor-install uninstall "$game" "$release"` with the
active release's trusted hash.

| Message | What to do |
| --- | --- |
| `export.hash` or `export.closure` | Stop and obtain an intact copy and the trusted hash for that exact release. |
| `install.capability` | Read the missing names in `input`. Ask the builder for a compatible package or newer player. |
| `code.unsupported` | Older single-frame releases can install, but both play commands need an interactive build. Ask the builder to rebuild and export the game. |
| `install.stale` | Check which release is active. Close other windows and reopen it. A stale window cannot overwrite a newer save. |
| `save.migration` or `save.reference` | Keep the previous version. Ask the builder for the matching save mapping. |
| `code.timeout` | Retry with fewer inputs at a time. A failed sequence leaves the last save intact. |
| `save.corrupt` or `install.corrupt` | Keep a copy of the damaged folder and restore the complete installation from backup. |

The `negotiation` section of status lists required and selected software
capabilities, missing requirements and any fallback. The system playback
helper can be present even if no working audio device is connected.
