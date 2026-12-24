# Post-merge audit of b1139c0

**Regression history.** These local results and replay witnesses apply
to the revisions below. For current checks use the [implementation ledger](implementation.md)
and [replay instructions](../verification/README.md#replay). Read the
[first-open warning](../docs/getting-started.md#reopen-a-project) before
trying a legacy project.

## What changed

| Risk | Regression and boundary |
| --- | --- |
| Undo invalidated an installed save | `eb8fed3`, `4fab5b2`. [Reversals](../engine/scene/undo_tests.blood) retain object order across reload. An ambiguous legacy deletion returns `conflict.undo`. Check the next installed tick after Undo, Redo, Undo. |
| Same-name games shared progress and settings | `157faaa`, `3ef24d5`, `726ff70`. [Lineage](../engine/delivery/README.md#project-lineage) survives moves. A database copy remains the same game. Test unrelated games, rollout, rollback and separate profiles. |
| Slow build or lost reply | `10507df`, `d4c87ae`. [Receipt checks](../cmd/launcher/build_tests.blood) confirm only the original request. A delayed real build activated. The timeout kept the active release. Two requests launched two compiles. |
| A bad prop blanked the scene | `3721dc9`. Reject the entire batch and keep the previous frame. Report invalid restored data as a [projection failure](../engine/render/objects_tests.blood). |
| First frame ignored Fast Preview | `08fc441`, `ccaa5a4`. [Restart](../docs/architecture/presentation/presets/inspection.md#workspace-restart-and-one-off-final) between editor processes. Check the CLI, both normal frames, one-off Final and unchanged CPU recipe. |
| Child drag or marker used the wrong transform | `1792105`. Check [nested transforms](../editor/viewport_tests.blood), before and after ancestor poses, reviewed drafts and stale frames. |
| Paused Step cast an action | `e73b1aa`. Check the [actual control](../editor/authored_clock_tests.blood) with nonzero idle and missing idle. |
| A fast body tunneled through a wall | `44ec930`. [Static sweeps](../tests/physics/README.md) are opt-in on the reference adapter. Check replay, installed contacts and explicit refusal on unsupported adapters. Moving pairs and sensors are outside this mode. |

## Local evidence

The release binaries at `44ec930` used Blood 0.0.19, Clang and LLD 19.1.7
on Debian 13 x86-64. The [full CI command](../tools/ci/README.md) selected
541 fresh native tests, all passing. The 23 integration suites ran 86
cases, with 85 passes and one LLDB skip. A separate delayed compiler check
used a 35-second delay and then exercised the 120-second timeout.

A real `b1139c0` database retained its edit and new lineage across reopen.
The old writer refused the upgraded file without changing it. The new
installer resumed a real legacy save, accepted reinstallation of the exact
release and refused an unknown lineage. The old save reached tick 4 and
the separate installation started at tick 1.

With the fixture fixes through `ccaa5a4`, 84 native editor and player tests
passed uncached. The graphics smoke used two editor processes and the
release server. The Linux compiler used a private copy of the system
headers with symlinks resolved. Native windows, physical displays, macOS
dialogs, debugger launch and power loss remain unqualified. All eight
[Blood probes](blood-runs.md) passed locally. Artifact retention is unverified.

### Edit pilot at 44ec930

`sh verification/qualify.sh` passed seven native tests and both fresh
replays with Blood 0.0.19 (`5e13f0cd`) and the pinned `pkg/verify`.
The [bounded model](../verification/README.md) explored 1,781 states and
23,148 edges at depth six. Seed 41 accepted 256 histories. Two clients
checked 13 fixed actions plus 61 generated actions at seeds 8, 15, 22 and 30.
Dropped evidence was detected as incomplete.

The deliberate partial commit failed `author.batch.apply` at
`root.values_or_versions` with seed 0. Both histories passed on the clean
server. Reduction took 87 attempts of 128. The original and minimized
replays reproduced the same failure on the modified server.

| History | Replay token |
| --- | --- |
| WrongType, InvalidPair, PlanPair, UnknownField, Apply | `bt1_18_ichor.scene.cli.v1_0_5_2_1_0_0_4_0_1_0_5_0_1_1_3_1_0_0_6_0_0_0` |
| PlanPair, Apply | `bt1_18_ichor.scene.cli.v1_0_2_5_0_1_1_6_0_0_0` |

Use the generated `original.sh` and `minimized.sh` with witness
`3cc6cd130a24637d391e5d1865cfbc5fc598d7881b34acab6419f2a3a11bab1c`.

For subsequent runs, see [continuous builds](work.md#continuous-builds).
Device and release claims still need [evidence](evidence.md) on the intended hosts.
