# What to save

[Sound design](README.md) → **Assets** → [Workspace](workspace.md)

Use the [content pipeline](../../delivery/content-design.md). A cue is a
versioned project asset with its own stable `AssetId`. Moving a recording keeps
its identity. Replacing its bytes changes the pinned source revision. The
event binding stores the cue ID and typed input mapping, never a preview path.

| Record | Keep for editing and rebuild |
| --- | --- |
| Source | Original bytes or retrievable immutable object, hash, source ID, origin URI, creator, acquisition date, format, channels, sample rate, duration and recording/take notes. |
| Rights | Per input and output, retain license text or immutable reference and digest, permissions for modification and distribution, attribution, consent where needed, restrictions, reviewer and decision. Carry obligations through layers into the package notice list. |
| Generation | Provider, tool/model revision, recipe or access-controlled prompt reference, input IDs/hashes, settings, seed if supported, applicable terms, returned bytes and digest, adopter and project revision. Record unknowns explicitly. |
| Cue | Schema version, stable layer/variant IDs, source references, trim in source frames, start offset on the cue clock, gain in dB, fades, pitch, ordered effects and versions, bus, surface map, fallback, weights and selection policy. Save defaults explicitly. |
| Cook | Snapshot and dependency hashes, importer/decoder and DSP versions, channel mapping, resampling, codec settings, output profile, selected fallback, product hashes and generation manifest. |

## From inbox to package

1. Quarantine recordings, synthesis renders and provider outputs. Inspect actual
   format and bounded decoded size, duration, channels, finite samples and
   dependencies before audition. Reject unsafe paths and corrupt data. Require
   explicit permission before sending source material or prompts off-device.
2. Review usage rights. Keep unclear or incompatible candidates outside the
   distributable project until resolved. Adopt an approved take through an
   atomic [project edit](../../delivery/asset-workflow.md). Regeneration creates
   a candidate. Never overwrite adopted audio or silently replace a missing take.
3. Preserve originals. Apply edits non-destructively. Pin the project snapshot,
   resolve the full dependency closure and cook short static layers to a mix
   per variant. Keep parameter routing and selection in a compact cue product.
   Bake unsupported effects only with declared approval, otherwise fail the cook.
4. Rebuild from retained bytes with the generator disconnected. A seed alone
   cannot reconstruct a remote result. Compare normalized manifests and hashes
   within the pinned profile. Missing inputs block publication. Keep last-good
   playable as historical while showing the failed current job.

[Export](../../delivery/distribution.md) includes reachable cue products, media,
event bindings and required notices. Exclude work sessions, unused takes,
originals unless explicitly designated runtime media, prompts, credentials,
authoring plugins, generation services and model weights.
