# Should authored objects and live instances have separate identities?

**Pending Ricky’s decision.** The shared backend is already agreed. This choice determines what an agent, a scene file, or a saved reference means by “this object.”

| Option | Benefit | Cost |
| --- | --- | --- |
| Path or name as identity | Readable commands and scene files | Renaming or reparenting requires repairing references. Two instances need distinct paths. |
| One universal ID namespace | One lookup convention for authored and runtime objects | Every spawned object needs an ID. Creating instances still requires a way to link each copy back to its source. |
| Persistent authored ID plus a world-scoped live handle | An authored edit survives rename and reload. A live edit targets exactly one instance. Transient objects can stay local. | Instantiation, saving, and tool discovery must maintain an explicit mapping. |

**Recommendation.** Choose separate identities. Keep paths as convenient lookup keys. When an agent edits an authored light, it can resolve the persistent ID after reopening the project. When it edits one live instance, a stale handle must produce an error after that instance is destroyed. A session revision can detect concurrent edits separately.

**Prior art.** Bevy scopes live entity identifiers to a world and cautions against relying on their bit representation. Godot resource UIDs preserve asset references across file moves. These illustrate different lifetime requirements. [Bevy Entity](https://docs.rs/bevy/latest/bevy/ecs/entity/struct.Entity.html) · [Godot ResourceUID](https://docs.godotengine.org/en/stable/classes/class_resourceuid.html)

**Can decide now:** lifetime and lookup semantics. Blood’s representation, ID encoding, ECS storage, and scene file format remain open. [Worked example](../../architecture/identity-and-ownership.md)
