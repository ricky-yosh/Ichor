# Music composition and authoring

[Approved capability](../../decisions-made/music-authoring.md) · Proposed design · Unverified

Write a short credits theme, hear it at the end of a level, then change
only the last phrase. Reopen the work and recover the melody, arrangement
and performance choices needed to revise it again. A rendered track can
play in a game but cannot by itself satisfy the authoring check.

## Keep the piece editable

- **Work.** Save the composition's identity and revision, retrievable
  editable source, dependencies, tool versions and [rights](sound-design/assets.md).
  The source may live in another tool. Pin its actual version and expose
  a missing or changed dependency before replacing a known-good result.
- **Revision.** A person or agent can inspect the piece, propose a musical
  change, audition it and submit a revision through the [shared backend](agent-interface.md).
  A connected tool can supply the edited source and render. Use an explicit
  handoff with base revision and digests. The CLI must be able to drive a
  real revision without automating editor clicks. An external save alone
  cannot rewrite the adopted project version.
- **Game.** Link the chosen revision to its playable product, cook inputs,
  notices and game event. Verify the same phrase in a private audition
  and in context under a pinned [audio profile](../simulation/audio.md).
  Keep the authoring session, tools and private takes out of the package.
  Support a cold game launch without an authoring application.

## What changed?

Report the saved source and level choice, cook attempt, published catalog
and live generation separately in the CLI and editor. A successful Save
or [Accept](playable-previews.md#finish-the-trial) can leave the old song
playing. Show what is pending or failed and how to retry it. Run the
[one-level ending test](song-and-level.md) through failure, Undo, Redo
and adoption. Check the game against a fresh audition of the published
product whenever the inputs or target encode change.

[Sound design](sound-design/README.md) can share audition, asset custody
and event binding. Layering a door cue or streaming a recording cannot
demonstrate composition. A linear theme is the first comparison. Adaptive
scoring and the authoring surface remain [open](../../research/creator-workflows.md#composing-for-play).

[M4–M7 checks](../../../PROGRESS/creator-workflows.md#music-authoring)
