# B · Account for every reservation

[Redirect timeline](teleport.md) · [Eviction policy](../../architecture/runtime/streaming/residency.md)

**Synthetic test input.** Cap this fixture's streaming pool at 256 MiB.
Use distinct countable allocations or pads. Include staging, metadata and
retirement within the listed reservations. Trace reserved high water and
actual use independently. This ledger tests admission arithmetic. It is
separate from whole-process budgets and the [geometry experiment](../geometry/costs.md).

| Tick | Live or reserved after the event | MiB |
| --- | --- | ---: |
| 0 | Shared 32 + source 80 + trimmable cache 32 | 144 |
| 1 | Hold north read and destination storage 64 | 208 |
| 4 | Trim cache 32. Reserve east proxy 16 + gameplay 48 + scratch 16 | 256 |
| 14 | East commits. Return scratch 16. Source readers still hold 80 | 240 |
| 16 | Release last source lease | 160 |
| 20 | Discard north and retire its 64. Reserve detail 112 + upload 16 | 224 |
| 24 | Release upload scratch after completion | 208 |

Without eviction, east would require 288 MiB at tick 4. Before north
retires, even after the source is released, refinement would also
reach 288 MiB. Do not borrow bytes against cancellation. Count a
shared allocation once even across two destinations.

Fail any instantaneous excess, early reuse, lost lease or unreported
queue. Force a second run at 224 MiB. While north retains its 64,
east's 80 cannot fit even after trimming. Require an explicit memory
wait and a safe source. Release north at 20 and shift the east delivery
schedule by 16 ticks. Require gameplay at 30, before timeout at 34,
and detail at 40. Real GPU completions may retire later. Never
fabricate a completed fence to satisfy the scripted clock.

## Competing trial

At tick 1 request a private [doorway trial](../../architecture/tooling/playable-previews.md#admission-and-isolation)
needing another 32 MiB through tick 24. Count the announced east demand
against the active run's reservation. Although 208 + 32 fits now, at
tick 4 the same run needs 256 + 32 = 288 MiB. Admitting the trial would
force travel onto the 224 MiB schedule above, moving east from tick 14
to 30 and missing a fixture gate that closes at 20. Defer or refuse the
trial. Keep east at 14. Repeat with spare capacity and require play.

Compare the live outcome with and without the trial under the same
scripted completions. On hardware also let I/O and rendering compete
normally and record input deadlines, stalls and peak resident memory.
Replaying activation ticks cannot prove timely admission on a device.

[Next · Recover a changed world](return.md)
