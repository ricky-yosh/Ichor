# What to borrow

[Sound design](README.md) → **Research** → [Sources and cue format](assets.md)

These primary sources describe existing tools. Ichor still needs its own
[Blood experiments](../../../research/blood-experiment-plan.md).

| Precedent | Observed workflow | Recommendation for Ichor |
| --- | --- | --- |
| Godot [synchronized streams](https://github.com/godotengine/godot/blob/4.4-stable/modules/interactive_music/doc_classes/AudioStreamSynchronized.xml) and [randomizer](https://github.com/godotengine/godot/blob/4.4-stable/doc/classes/AudioStreamRandomizer.xml) | Start substreams together with per-stream levels, or choose weighted takes with pitch and volume variation. | Give a cue separate layer and choice controls. Layer a door, choose a footstep. Expose the actual choice and seed for comparison. |
| Godot [audio import](https://github.com/godotengine/godot-docs/blob/a272665d44635ec24da0d73835198b3273c58053/tutorials/assets_pipeline/importing_audio_samples.rst) | Preview import settings and trade compression against memory and decode cost. | Let a designer compare source and cooked audio. Pin the chosen profile for game comparison. |
| Audiokinetic [Wwise Gyms setup](https://github.com/audiokinetic/Gyms/blob/3f541e388143cd205a33b501bc8cae5ed9e5e039/README.md) | Generate project WAVs, open Wwise Authoring and generate SoundBanks for engine integrations. | Keep the explicit build boundary. A standalone Ichor panel shares the project catalog so an edit needs no manual round trip through a separate bank project. External workstations may supply rendered stems through import. |
| [jsfxr](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/README.md) | Presets produce effects with serializable parameters and WAV output. | Prefer a procedural recipe for tunable motor sweeps and clicks. Preserve both parameters and rendered takes so a tool upgrade cannot change the game silently. |
| [AudioGen guide](https://github.com/facebookresearch/audiocraft/blob/896ec7c47f5e5d1e5aa1e4b260c4405328bf009d/docs/AUDIOGEN.md) and [model card](https://github.com/facebookresearch/audiocraft/blob/896ec7c47f5e5d1e5aa1e4b260c4405328bf009d/model_cards/AUDIOGEN_MODEL_CARD.md) | Text prompts produce audio candidates. The card lists research use, MIT code and CC-BY-NC 4.0 weights. | Offer optional provider jobs for exploratory textures. Review model terms, output rights, privacy and cost independently. No commercial clearance follows from a code license. |
| [REUSE 3.3](https://github.com/fsfe/reuse-website/blob/c4d3981969a1dd9e4669eaba916aadef525b0c2e/site/content/en/spec-3.3.md) | Associate license information with files and retain license texts. | Use per-take rights records alongside binary audio. Check recording, underlying composition and performer permissions separately from codec licenses. |

Ichor should own cue semantics, event bindings, identity, validation, selection
and the shared preview contract. Replaceable providers supply generation,
decoding, effects, mixing and device output behind declared capabilities.
A provider advertises formats, version, offline support and required secrets.
Reject unavailable required capabilities before work. A designer can always
start from a cleared recording. No vendor, API binding or plugin ABI is selected.
