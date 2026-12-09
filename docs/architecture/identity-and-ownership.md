# How an object survives edit, play, and export

**Proposed model.** A developer places a door in a scene. Four identity/version concepts serve different lifetimes.

| Identity | Owner | What it means for the door |
| --- | --- | --- |
| Persistent object ID | Authored scene | Renaming the door preserves references to it. Duplicating it creates a new ID. |
| Asset ID | Asset catalog | Two doors can refer to the same mesh. Reimporting the mesh can change its content version while preserving the reference. |
| Live entity handle | Runtime world incarnation | Two instances of the scene create distinct doors. Destroying one, or recreating the world with a new epoch, invalidates its handle. |
| Target revision + observation precondition | Authoritative session/world safe point | A write identifies the target revision it observed; a state-dependent live-world write also pins world epoch, observation sequence, simulation tick, safe-point ID and scheduler phase so concurrent edits yield an explicit result. |

**Trace one edit.** The GUI renames a door while an agent edits its material. With target-level revisions (proposed baseline), the second writer rereads and retries even though the fields differ. Field-level merging reduces these conflicts at the cost of defining merge behavior for nested data. Try both with a delete racing an edit.

**Trace one export.** Save the object's persistent ID and asset references. The build resolves them to packaged content. A running instance owns its current angle and animation progress. Persisting those values in a saved game needs a gameplay schema. Promoting a play-session change back into the authored scene needs an explicit edit.

**Proposed mapping.** Nested scene instances preserve the source persistent ID but add an explicit placement/override ID, so a tool can address exactly one placement. Runtime handles are scoped to a non-reused world incarnation/epoch; a remote tool must rediscover handles after a session restart. The target-level revision remains distinct from simulation observation sequence.

**Open before implementation.** Which plugin owns migration when its serialized component changes? What signature/provenance and approval policy should authorize a plugin's declared trust class and capabilities? What exact event-order domains and relationship deletion policies should each built-in relationship use?
