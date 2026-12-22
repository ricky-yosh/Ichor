# Edit and audition without a game

[Sound design](README.md) → **Workspace** → [Two workflows](workflows.md)

Open the sound panel alone or dock it in the editor. Connect to the same named
project backend as the CLI. A standalone launch may start a headless project
session with content and audio services only. Show project, session, cue,
revision, build status and playing generation together. No separate sound
database, world tick or game startup is required.

## One edit path

The following are proposed actions discovered through the [typed catalog](../agent-interface.md).
The CLI takes structured inputs and returns structured results. Both clients
use the same authorization rules, validation and [session protocol](../session-design.md).

| Designer | Agent through normal CLI | Backend result |
| --- | --- | --- |
| Drop a take or request variations | Submit import/generate job, list candidates and explicitly adopt a selected digest | Authorized job ID, validation and rights diagnostics, then source ID on adoption |
| Select cue and drag a layer | Read cue, plan and apply a typed project edit by layer ID | Transaction ID, new project revision, changed paths and event cursor |
| Audition, compare or stop | Request preview with cue revision, input parameters, variation seed, profile and range, inspect job, retrieve render or stop its preview handle | Pinned render artifact and hash, chosen takes, timing and peak report, or a typed failure |
| Bind a game event | Validate event signature, cue revision and parameter map, then commit the [source choice](../agent-authoring.md#source-choices-and-product-references) | Saved change and, if requested, a separate cook job |

Send expected revision, pinned content generation and fresh idempotency key
with each mutation. Reuse the original key and payload on uncertain retry.
An accepted change updates both clients through ordered authorized events.
Keep an unfinished local drag separate and show a conflict on stale submission.
Reread and explicitly reapply or discard. Undo uses the same conflict checks.
On cursor expiry replace the projection from a snapshot and resume above its
watermarks. Purge revoked data and stop affected playback on permission loss.

## What the listener hears

Use the [audio service](../../simulation/audio.md) to render a pinned candidate
in an isolated preview bus with fresh voice and variation history. The same
cue compiler produces preview and release products. One evaluator plays both.
Solo, loop, seek, A/B and monitor level are personal controls. A draft render
carries a digest of pending edits and its base revision. Saving submits those
edits through the project transaction path. A committed CLI edit needs no
additional GUI save.
An agent edit refreshes the panel without taking focus or starting sound.
Device playback requires an authorized local listener. A headless agent can
request an offline render and inspect its report. Null output proves intent only.

Keep sample buffers local. Return authorized artifact references over RPC.
Label late renders with their actual revision and ignore them for current
playback. A failed render leaves a committed edit intact. Stop releases preview
leases after callback use ends. Never publish preview output into the game.

For game comparison, audition the published product with solo and monitor
processing bypassed. Compare at the cue output before bus and spatial effects.
A draft or different target encode requires a fresh comparison.

After a successful cook, [publish](../../delivery/content-design.md#invalidation-cooking-and-hot-reload)
only a complete, still authorized generation. The world adopts it at an
explicit safe point. New triggers resolve there, existing voices retain their
old products until drained. Show a mismatch until the playing world catches up.
Send bounded commands to the mixer, keeping decoding, RPC and file access
off the real-time callback.
