# Two sounds from source to play

[Sound design](README.md) → **Workflows** → [Acceptance checks](checks.md)

These examples describe the full product. Values are fixture inputs.
The [first milestone](README.md) uses two prepared door stems.

## A sci-fi door

1. In a standalone workspace request three short procedural motor sweeps,
   changing envelope and pitch with recorded settings. Generate a latch click.
   Optionally request a pneumatic hiss from an approved text-to-audio provider.
   Cancel or deny that job without losing the procedural alternatives.
2. Compare validated candidates on the preview bus at matched monitor level.
   Pick sweep B and the click. Adopt their exact bytes and rights records.
   For a generated hiss require separate approval before adding it.
3. Create cue `door.open`. Place the latch at 0 ms and motor at 40 ms. Solo the
   motor, lower it by 3 dB and shorten its fade from 100 to 60 ms. Loop the pair, switch between
   revisions at the same seed, then save. Solo and loop stay local.
4. Bind the door's transition into opening to the cue ID and door emitter.
   Request a cook for the game profile, publish and audition that exact
   product. Adopt it in the world. Run a closed → opening → open fixture. One
   transition produces one logical play intent even if the door stays open.
   Compare cue ID, generation, product hash, layer timing and dry offline
   capture with the pinned audition. Spatial distance and room effects may
   change the final mix.

## Footsteps while the panel is open

1. Import two stone and two wood recordings, preserving each original,
   recordist, license and digest. Trim leading silence non-destructively.
   In cue `walk.step`, map a typed surface parameter to each pair. Set equal
   weights, exclude the last choice per emitter and surface while alternatives
   exist, and use the first stone take as an explicit unknown-surface fallback.
2. With the panel showing revision 12, the agent reads that cue via CLI,
   lowers wood take B by 2 dB and applies at 12. The accepted event at 13
   updates the committed layer and marks the old audition historical. Apply
   the [normal Follow rules](../canvas-events.md#showing-an-accepted-edit)
   for visual emphasis. The designer
   hears revision 13 on request. A pending drag based on 12 conflicts. Reread,
   trim 20 ms from B's tail at 13 and see revision 14 through the CLI.
3. Preview stone, stone, wood, wood, unknown with a recorded seed and empty
   history. Save the selection trace and dry renders. Publish revision 14's
   product, repeat the audition on that product and wait for the world to
   adopt that generation.
4. On each animation foot contact, gameplay supplies the ground material's
   mapped surface and emitter. Run that sequence in-game with identical
   selection inputs. Require matching take IDs, gains, product hashes and
   fallback reason. Check that wood B uses the new trim. A version mismatch
   invalidates the comparison. Listen in context separately.

For both, follow [simulation intent rules](../../simulation/integration-workflow.md).
Record causal ID, tick and phase. Deduplicate committed effects within the
declared correction window. Physical playback cannot be rewound.
