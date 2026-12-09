# How an object survives edit, play, and export

**Proposed model.** A developer places a door in a scene. Four identities serve different lifetimes.

| Identity | Owner | What it means for the door |
| --- | --- | --- |
| Persistent object ID | Authored scene | Renaming the door preserves references to it. Duplicating it creates a new ID. |
| Asset ID | Asset catalog | Two doors can refer to the same mesh. Reimporting the mesh can change its content version while preserving the reference. |
| Live entity handle | Runtime world | Two instances of the scene create distinct doors. Destroying one invalidates its handle. |
| Edit revision | Authoritative session | A write can identify the state it observed so concurrent edits yield an explicit result. |

**Trace one edit.** The GUI renames a door while an agent edits its material. With object-level revisions, the second writer rereads and retries even though the fields differ. Field-level merging reduces these conflicts at the cost of defining merge behavior for nested data. Try both with a delete racing an edit.

**Trace one export.** Save the object's persistent ID and asset references. The build resolves them to packaged content. A running instance owns its current angle and animation progress. Persisting those values in a saved game needs a gameplay schema. Promoting a play-session change back into the authored scene needs an explicit edit.

**Open before implementation.** How should nested scene instances remap references? Which plugin owns migration when its serialized component changes? Which identifier should a remote tool use after a session restarts?
