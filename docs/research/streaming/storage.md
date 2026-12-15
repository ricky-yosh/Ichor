# What crosses an unload?

[Choices](README.md) · [Change ownership](../../architecture/runtime/streaming/persistence.md)

## Released evidence

- **Game.** Cataclysm: Dark Days Ahead 0.H [checks a submap buffer
  before reading storage](https://github.com/CleverRaven/Cataclysm-DDA/blob/08f04fd07f028219a65f2f1fc8e73719dc9c954e/src/mapbuffer.cpp#L107-L123).
  Its save path [groups submaps and schedules removal outside the active map](https://github.com/CleverRaven/Cataclysm-DDA/blob/08f04fd07f028219a65f2f1fc8e73719dc9c954e/src/mapbuffer.cpp#L158-L179).
  [Records include coordinates and version](https://github.com/CleverRaven/Cataclysm-DDA/blob/08f04fd07f028219a65f2f1fc8e73719dc9c954e/src/mapbuffer.cpp#L228-L259).
  This is a working example of tiled persistence. It establishes no
  asynchronous loading or frame-time guarantee.
- **Engine.** OpenMW 0.49 [skips unchanged content-file references](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwworld/cellstore.cpp#L164-L191)
  for supported record types and [writes move destinations](https://github.com/OpenMW/openmw/blob/675146bd8bce6245d78889f543b5c02a1e3936fe/apps/openmw/mwworld/cellstore.cpp#L1059-L1074).
  Luanti 5.12 documents [persistent mobile objects](https://github.com/luanti-org/luanti/blob/8f0838506a83c108ff85f18050ced4f00a51950b/doc/world_format.md#L578-L595).
  Its server [creates active objects from stored data](https://github.com/luanti-org/luanti/blob/8f0838506a83c108ff85f18050ced4f00a51950b/src/serverenvironment.cpp#L1570-L1598)
  and [handles movement between blocks and pending removal](https://github.com/luanti-org/luanti/blob/8f0838506a83c108ff85f18050ced4f00a51950b/src/serverenvironment.cpp#L1656-L1687).
  Neither example proves Ichor's proposed atomic move under interrupted
  storage or a stale teleport callback.

## Alternatives for Ichor

| Representation | Where it helps | Failure to stress |
| --- | --- | --- |
| Rebuild from a pinned generator | Untouched procedural areas, small saves | A seed cannot recover later edits. Changing the generator can move object IDs. |
| Whole semantic cell snapshot | Dense edits and simple independent restore | Rewrites unchanged data. Two snapshots can disagree about a moving actor. |
| Base plus keyed changes | Sparse persistent worlds with many untouched cells | Needs removals, migration, a coherent commit across owners and bounded reconstruction. |

Compare the last two on the same sparse and dense edits. Price bytes
written, flush stalls, restoration and checkpoint compaction. Retain the
prior checkpoint until its replacement and references are recoverable.
Test recovery at the declared durability boundary on each filesystem
before selecting a format.

[Next · Exercise the three failures](fixtures.md)
