# Integration ledger

Record meaningful runs here by contract ID, surface, revision and fixture.
Link the [required evidence](evidence.md#evidence-record) and state what
was exercised, what failed and what remains. For editor work include the
[UI comparison](evidence.md#ui-acceptance). Use [implementation.md](implementation.md)
for code and test declarations even when no run is recorded.

[Game creation](#playable-projects-and-authoring) · [Creator tools](#creator-tools-and-live-scenes) · [Linux integration](#linux-integration-after-the-native-ci-change) · [Harborlight](#harborlight-in-the-editor) · [Inspector](#compact-inspector-and-native-return) · [Return, score and retry](#native-return-score-and-retry) ·
[Blood 0.0.26 on Linux](#blood-0026-on-linux) · [Sea Glass](#sea-glass-reconciliation) · [Editor audit](#editor-audit) · [Blood 0.0.23](#blood-0023-migration) · [Continuous builds](#continuous-builds) · [Beta handoff](#coverage-at-the-beta-handoff) ·
[Scene edit pilot](#scene-edit-pilot) · [Open qualification](#open-qualification)

## Playable projects and authoring

31 December 2026 · Linux x86-64 · Blood 0.0.26 (`f6f1c44da629`), Clang/LLD 19.
Private run names below are relative to `work-20261231/runs`. Reproduce with
`blood test <linked file> --dev --engine native --timeout 600 --json` after
check and lint. Build [dev tools](../tools/ci/README.md#reproduce-locally)
and set `ICHOR_BIN_DIR` to their absolute directory for process tests.
These are scoped Linux checks. No physical GPU, audio device, Mac, screen
reader, performance or release qualification is inferred.

### Create and play

- **E2E-CODE-005 · PHYS-TRANSFORM-001 · PHYS-EVENT-001**.
  [Gatehouse](../docs/examples/gatehouse.md) on `516b749b` (integration tree
  shared with `5f6f974d`, dev CLI `94abf3673ece`, service `7fc24495abe9`).
  Run the builder on a new directory. Both 2D and 3D created, packaged,
  crossed in seven ticks and replayed. All 14 exported PNGs matched their
  captured pixels. Missing tick and overwrite failed with status 5.
  The courier animated, a diagonal sweep slid along the shut gate, the
  first interaction opened it and the player crossed. See `ci/yard1` and
  [collision cases](../engine/gamecode/slide_tests.blood) at `b351e7b6`
  (10 focused checks including dynamics, `waves/slide3`).
- **SOUND-006 · E2E-RUN-005**. In the same fixture a premature E produced
  no file. Named actions with two uses yielded one cue per game and matching
  WAV hashes (`69e848b044bc` prefix). This verifies exported PCM, not speakers.
- **E2E-CODE-005**. [Child start](../integration/playable_start_tests.blood)
  at `d925d60c`, same dev binaries, `waves/turn5` (2/2 including Gatehouse).
  Default child reached x=13 at tick 2 in project and installed play.
  An explicit root overrode the start. Invalid key, action and installed
  batch reported the expected problems. Next valid play reached tick 3,
  x=14. Packaging a missing declared player failed with `export.root`.
- **E2E-CODE-002 · E2E-ASSET-001**. At `96d9be11` the trusted
  [asset build](../integration/build_assets_tests.blood) published edits
  before activation. Bad code preserved the active build and reported
  the already published content. `glass/fire1` passed both process cases.

### Author and inspect

| Assertion and slice | Observed result and repeatable check |
| --- | --- |
| MESH-001 · MESH-002 · `c72f8852` | The [turned profile](../integration/mesh_profile_tests.blood) produced 62 vertices, 72 faces and 120 triangles. Editable cap, seam UVs, undo, redo and MSH2 publication exercised in `waves/profileflow7` (6 process checks). |
| RENDER-CAPTURE-001 · MESH-002 · `2771db53` | The [visible pixel](../integration/mesh_runtime_tests.blood) returned object, source, winning face, UV and depth after rail edits and reopen. `ci/pickcli1` passed 4 process cases. |
| RENDER-SNAP-002 · RENDER-SHADER-002 · `ec608519`, `be7bbc04` | Restoring the [sun](../integration/workflow_sun_tests.blood) restored the played frame (`ci/sunreal1`). At 64 × 48 [post gain](../integration/grade_tests.blood) 128, 512, 256, 128 matched expected RGB, alpha and masks across repeat captures (`waves/gradeflow2`). CPU path only. |
| RENDER-GRAPH-002 · `1a87eb81` | Neutral shadow composition previously gave 34 instead of 33 (`cut/shadow1`). Single rounding restored the expected channel in `cut/shadow2` (16/16). |
| TEXTURE-003 · `7d228070`, `2e7343e2` | [Published hull](../integration/texture_material_tests.blood) changed from #BCBCBC to #5E2F18 with tint alone. Hidden material was unpickable. Undo, redo and reopen passed in `cut/matflow3`. |
| SPRITE-001 · SPRITE-002 · SVC-ANIM-001 · `479fd35c`, `668530ef` | [Room](../integration/room_sprite_tests.blood) checked independent sprite animation, changed texel, publication, victory, replay and reopen. Combined run `glass/together2` passed 7 checks. |
| TERRAIN-003 · MESH-002 · TEXTURE-003 · CINEMA-003 · `f6191239` | [Landing at dawn](../integration/landing_journey_tests.blood) crossed four tiles, distinguished shared and forked rails, sampled five painted texels and checked the 191/192 cut and return at 600 (`cut/landing3`, 4 checks). This is a process witness. |

### Editor observations

Actual X11 windows at 1×, 96 DPI, Mesa software Vulkan. The file groups
below live outside Git in `work-20261231`. Use the linked fixtures to
recreate them. Keep [design scope](matrix.md#design-references) distinct
from behavior.

- **MESH-WORKSPACE-001 · MESH-003**. `game-view/screens/haven31/pier7`,
  editor `1cddd335afeb` (combined preview `3c6bc77c`), 1672 × 941.
  Select Enamel Beacon, open Inspector → Edit model, set extrusion to
  0.16 m, Maximize, return to Scene and reopen the model. The distance,
  16 faces and 256 → 288 triangle preview survived. Discard left r4 and
  scene hash prefix `1ac692ae4f90` unchanged. This exercises 18 and part
  of S05. A simultaneous second unfinished Scene draft remains separate.
- **MESH-003 · TEXTURE-003**. `screens/haven31/hullv2`, same editor.
  A tapered post preview moved from stacked to side-by-side on Maximize.
  In Paint the 20 brush view led to Material. Missing # produced a format
  hint. Correcting to #80A0C0FF darkened the preview. Project and source
  stayed at r3. The compact split required scrolling. The launcher stopped
  the editor after a dirty draft at shutdown, so this is no recovery pass.
  Integrated in `9bb21a8e` and `3a572a54`. `ci/havenchecks1` passed 49
  focused checks before the later Play changes.

- **E2E-RUN-001 · GUI-UX-006 · GUI-FOUND-001**. Same Gatehouse 3D
  service and input. The initial Play view dropped letters in two of five
  player searches. In `game-view/screens/deck31/pier8` (editor
  `959826733f48`, preview `b8a81558`) the sequence beacon, courier, ladder,
  gate, beacon succeeded five times. A clipped review led to a taller card.
  At `004ef86d`, editor `a56931ac743a` in `game-view/screens/landingplay31/pier9`,
  click Play, choose Courier and confirm once. J stopped at the gate,
  E opened it, E then D four times finished at tick 7. With Controls open,
  1672 × 941 kept a side column, 960 × 720 stacked with scrolling. Compared
  with 49 the editor still frames the game, preserving its aspect ratio.
  First Exit during a read did not submit. The second click exited with r4
  and the original scene hash. `waves/deckeight` passed 86 native tests
  (picker, consent, transport, theme, authoring and related memory views)
  but did not establish one-click exit.
  With `d962dc5d`, retry after the matching read only while the same
  private run, owner and authority still apply. At `54b26d6d` (same tree
  as `f2f4b664`), `game-view/screens/bay31/pier10`, editor `901b79209c08`
  at 1672 × 941, choose Courier, start, stop and confirm Exit once. Repeat.
  Both `first-run.mp4` and `second.mp4` returned to Scene at r4 with
  unchanged hash. Editor and service closed normally. This covers two
  successful round trips. The in-flight read and stale cases are covered
  separately in the focused tests (`waves/deckten`, 24 passed).

### Combined checks

At the same code tree, `waves/bayone` passed 163 focused native checks.
The standard Linux `sh tools/ci/check.sh` run initially stopped at 24
lint findings. After `4cacdd32`, `ci/normal3` passed check, lint, 23
headless cases, 37 tooling cases and 3 process smoke cases. The package
lock stayed unchanged. These selections overlap. They do not qualify
the complete suite, native Mac presentation or release hardware.

### Release tools and editor rerun

Linux x86-64 on 31 December 2026 with the same compiler and native libraries.
Use [full CI](../tools/ci/README.md#reproduce-locally) with
`BLOOD_NO_VERDICT_CACHE=1`. Keep the two targets separate.

- **CONTENT-019 · PHYS-CAP-001**. At `e2c76446`, `waves/trialfull1`
  stopped at 761/764. Publishing material fields changed the importer
  bytes. Authoring player controls changed the generated SDK. The old
  fingerprint also rejected a valid swept save. Recomputing the two pins
  and checking both SDK generations in [the bridge tests](../engine/gamecode/bridge_tests.blood)
  restored the [2D and 3D replay](../engine/gamecode/dynamics_tests.blood).
  A controls-bearing descriptor still refuses every earlier scene SDK.
- **SES-ATOMIC-019 · E2E-CODE-004**. At `b1b9116f`, `waves/trialfull2`
  passed the full Linux wrapper. All 765 headless, 37 tooling, 187 process,
  one LLDB and two agent checks passed. The [two-client pilot](../verification/README.md)
  passed seven native cases and replayed both original and minimized
  witnesses. Release files and the lock remained unchanged. The separate
  `waves/debugfinal` run of `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 -B tests/source_debug/check.py -v`
  passed on the same binaries.
- **E2E-CODE-005 · SOUND-006**. `waves/gatefinal`, CLI `b3ca45761a98`,
  service `ab588760fedd`. Repeated [both games](../docs/examples/gatehouse.md)
  from creation through packaging, seven ticks and replay. All 14 PNGs
  and both WAVs matched `ci/yard1` byte for byte. Invalid frame and
  overwrite still returned 5.
- **GUI-UX-005 · GUI-UX-009 · GUI-UX-010 · CINEMA-003 · GUI-EVENT-010 · GUI-LAYOUT-003**.
  Run `blood test editor/ player/ --dev --engine native --timeout 600 --json`.
  At `e2c76446`, `cut/studioall2` passed 620/624. Compact spacing hid
  keyboard destinations in the docked Inspector, short review and returning
  Cinema view, and clipped [Point actions](../editor/point_shape_tests.blood).
  The first correction passed 623/624 in `cut/studioall3` but obscured
  the Follow label. Widening the folded disclosure from 220 to 224 pt
  restored it. At `fa622105` the integrated editor and player passed
  624/624 in `cut/studioall4` (identical source tree `ffc79925`).
  This includes a 384 pt high memory review. The desktop minimum is 560.
- In `game-view/screens/compacts31/compactedit` (editor `3b97d4700a42`,
  before the folded width correction), Tab from Position X at 960 × 560,
  Enter to review and Escape returned to X with 2 still unsaved. Cancel
  and discard preserved r4. The earlier build clipped both Point actions
  at 1120 × 900 with larger text in `bay31/compactbase`.
- On the integrated editor `fa622105` (`5cac95107d58`) use those
  release tools and the rebuilt 3D project. In
  `game-view/screens/viewready31/finalpoint`, split Scene, select Enamel
  Beacon, expand Point, enable Larger text and pick the beacon again.
  At 1120 × 900 the [41 study](matrix.md#design-41) target, both actions
  and both cues fit. Entering the instruction and writer left the buttons
  in place. Escape retained the draft and sent no task. The review still
  exposes the exact request. At 960 × 560 the Inspector keyboard round
  trip and discard again preserved r4 (hash prefix `ad45974d1b62`).
- **SES-PREVIEW-023 · GUI-UX-008**. `cut/graphtarget1` passed both
  [graphics tests](../integration/graphics_tests.blood) on the same tree,
  including restart, one-off Final and shared preference review. These
  are memory Rune and process checks.
- **PERF-04**. With the editor closed at `fa622105`, the
  [Linux software fixture](../tools/platform/README.md#linux-headless-regression)
  passed 16 measured cycles per game plus two warmups and all six Python
  controls (`waves/steadyend31`). Maximum unloaded resident memory was
  2,781,184 bytes for the room and 2,772,992 for the arena. Target
  qualification remains incomplete.

Matching the ledger's primary test by file and name to the preceding Linux
runs yields 256 of 260 IDs. Count a shared test once per mapped ID. Exclude
the three [Mac collector](../tools/platform/README.md) controls (PERF-01,
PERF-02, PERF-03) and the conditional remote editor profile (E2E-UI-002).
This measures exercised references only. Keep the remaining-work column
and [manual qualification](#deferred-qualification) open.

## Creator tools and live scenes

31 December 2026 • Linux x86-64, Blood 0.0.26 (`f6f1c44da629`), Clang/LLD 19.
Base `6e38c99c`. The private `work-20261231/runs` folders below retain
commands, versions, timings and native results. Use the [focused workflow](../docs/development.md)
and [build both tool sets](../tools/ci/README.md#reproduce-locally) for
process checks. Historical runs and test routes do not count as fresh passes.

- **QUAL-01**. At `aac2e904`, declaring the copyable timed frame fixed
  the lint failure from run 52694153955. The normal local check passed,
  including 23 headless, 37 tooling and 3 smoke checks (`ci/normal`).
  Hosted CI and full qualification remain separate.
- **ECS-ID-002**. At `193510f9`, 16 live, ECS and catalog cases
  (`ci/instance3`) and 4 [CLI and socket cases](../integration/live_placement_tests.blood)
  (`ci/placerpc1`) passed. Opening two copies preserved the link inside
  each, moving one left the other alone, viewer access and stale handles
  were refused, and both project snapshots matched their starting state.

### Running editor comparisons

At `7a479522` the Linux X11 editor (`aa0df7ac91eb`) ran at 1672 × 941,
96 DPI, 1×, Mesa software Vulkan. CLI `2c908937fcf4`. Original PNGs,
silent recordings, input sequences and readbacks are in private
`screens/glass31` and `screens/tools31`. See the [design catalog](../docs/design/README.md).
The editor and observations are distinct from the focused tests.

| ID and reference | Native observations | Scope and gaps |
| --- | --- | --- |
| SPRITE-003 · 19 | `spritev1` · Shore Crab, frame 3 at tick 16, Shell. Fit and reveal followed the 960 × 560 window. Saved source stayed at r1. | Service `9f6509b18170`. The strip stayed visible. Lower layer controls required scrolling. 15 focused tests passed at `f0190ff3` (`glass/fit3`). |
| TEXTURE-003 · 20 | `hullv1` · Port, 42 px brush at 86%. The UV marker followed the model. Escape during a drag restored the exact discarded view. After release, the draft remained until Discard. Source stayed at r3. | Same service. Lower-detail hull than the study. Eight tests passed at `15ed6b91` (`glass/tex2`). No load benchmark. |
| TERRAIN-003 · 11 | `ridgev1` · Raise, 3 m to 3.5 m by keyboard. Three tiles and 111 samples became four and 153. Returning to 3 m restored the same pixels. Project stayed at r5. | Service `b6cbdc9ee985`. Height field only. At 960 × 570 the private storage warning was visible. Stopped at the dirty close prompt. 11 tests passed at `c5669517` (`cut/terrain7`). |
| CINEMA-003 · 29 | `tools31/camera1` · [Harborlight](../docs/examples/harborlight.md), three published shots. Tick 144 before play and after pause and seek matched exactly. Source stayed at r2. | Same service as Terrain. The camera was too small on the wide canvas. 23 tests passed at `ab78c030` (`cut/cut2`). No speaker-output claim. |

### Deferred qualification

Keep physical Mac Metal presentation, native detach across displays,
Keychain, VoiceOver, real audio devices, hardware budgets and release
signing open. Repeat [platform checks](evidence.md) on the matching hosts.
Defer uncommon display and recovery combinations to that pass. Everyday
keyboard use, readable focus, input cancellation, permissions, reproducible
gameplay and safe edits still apply to each change.

## Linux integration after the native CI change

30 December 2026 • Debian 13 x86-64, Blood 0.0.26 (`f6f1c44da629`),
Clang/LLD 19.1.7. Base `fb64ed65`. Private run set `next-20261230`
contains commands, timings and verdicts under `runs/` and X11 action
sequences, original frames, clips and CLI hashes under `screens/`.
Use [the native workflow](../tools/ci/README.md#reproduce-locally).
These are separate observations. Short hashes for intermediate trials
refer to retained local trees. Use the integrated revisions for reruns.

- **QUAL-01**. At the base, B-01 through B-08 passed locally (193 recorded
  hashes) and all 105 standalone native tests passed with verdict caching
  off. At `3c46999c`, the uncached full wrapper passed check, lint,
  720 headless and 37 tooling cases, then built the five Linux commands
  (`sails/firstfull`). These counts exclude process and desktop tests.
- **AG-UX-003, ECS-SCHED-001, EXE-DET-001**. Nine agent scoring tests
  passed. The CI runner selected both tagged benchmarks (24 runner
  checks and 2 real smoke cases, `base/bench-suite`). The 26 schedule
  cases at `d7bb1e2c` include combat replay across worker orders
  (`BLOOD_THREADS=2`, `bulk/orders-touch`). This compares event and
  state order, without a speed claim.

### Combined Linux run

At `f9b2bd9c` on a clean tree with no build output, run
`sh tools/ci/check.sh --full --out "$OUT/workspace"` with
`BLOOD_NO_VERDICT_CACHE=1`, `ICHOR_REQUIRE_SOURCE_DEBUG=1` and two
Blood threads. Check and lint passed. The package lock was unchanged.
The separate `blood test editor/ player/ --engine native --timeout 600 --json`
passed 573/573 (`north/desktop-combined`). That suite alone provides
no desktop observation.

- **SES-CATALOG-013, AG-EDIT-006, E2E-CODE-004, AG-UX-003.**
  `sails/combined-pass` passed 723 headless, 37 tooling, 176 process,
  1 LLDB and 2 benchmark smoke cases. The process list includes
  `point test_two_clients_race_at_the_same_revision` and debug grant
  separation. See [source binding](../integration/source_debug_tests.blood).
- **ECS-MUT-002, SES-CONFLICT-005.** The matched verification pilot
  passed seven cases, including 1,781 states and 23,148 edges to depth 6
  and 256 accepted samples at seed 41. The deliberate batch fault
  reproduced in four checked actions, then one after shrinking.
- **QUAL-09, E2E-PROD-001.** The delivery tool built the CLI archive
  (`71cc73f83e80` SHA-256 prefix). Local verification reported service
  reopen, roguelike and shooter, and starter build through install,
  play and resume. No desktop payload. The separate hosted scan policy
  refused Debian 13 on the earlier archive (`sails/first-verify`).
  Repeat on Ubuntu 24.04 x86-64 and qualify the Mac package on device.

### Project and runtime boundaries

Focused `blood test … --dev --engine native --timeout 600 --json`
runs below reported zero cached results. The CLI and service used
disposable projects. Retained production binaries matched the new
`3c46999c` build by SHA-256 (`2c908937fcf4` and `af933fd5c6e8`).

- **ECS-MUT-001, ECS-MUT-002, ECS-CHANGE-001**. At `6e4ad9df`,
  [two writers](../integration/change_barrier_tests.blood) passed
  1/1. Invalid suffixes left no event or history entry. Two committed
  transform paths, writers and receipts matched after restart.
- **EXE-BACKEND-001, EXE-BACKEND-002**. At `5a610b81`,
  [adapter negotiation](../integration/physics_negotiation_tests.blood)
  passed 2/2. Only an explicitly permitted optional feature fell back.
  Both adapters ran 2D and 3D drop fixtures. No equivalence claim for
  arbitrary content, dimensions or hardware.
- **ECS-OBS-001, EXE-BARRIER-001, SES-CONFLICT-005, CONTENT-017**.
  At `7a0b3215` nine cases passed (`bulk/gates-repeat`), including
  [competing updates](../integration/live_barrier_tests.blood),
  Point & Tell and [queued terrain input](../integration/command_generation_tests.blood).
  These exercise both maintenance orders and a dropped reply. The
  transport serializes requests. Keep simultaneous execution, nested
  placements and a distinct catalog notification separate.
- **MESH-001–003, TERRAIN-002, CINEMA-002, ECS-WORLD-001**. The first
  process selection passed 10/12. Corrected terrain target and stale
  cinema expectations, then passed 17/17 on `78e08123` (`bulk/sound-touch`).
  Separately, at `875790cc` the [paged rail](../integration/mesh_limit_editor_tests.blood)
  passed 1/1 with the memory editor, CLI and owner, including reopen,
  undo and redo. Run that graphics case with `--engine native --timeout 2100 --show-output --json`
  and the dev commands. Suite time of 178 s includes compilation.
- **ECS-ID-001, ECS-ID-003, ECS-OWN-001, ECS-REL-001**. At `0ec6dbf5`,
  45/45 native ECS and live checks passed (`ready/links-full`). The
  first process run lacked the dev service for one fixture (3/4).
  After building it, 4/4 passed (`cedar/links-all`). [Authored links](../integration/live_reference_tests.blood)
  resolved to fresh live rows through the owner after restart. This
  leaves nested placement and override discovery under ECS-ID-002 open.

### Follow and restore on Linux

- **GUI-LAYOUT-006, GUI-FOUND-001, GUI-UX-005, GUI-UX-006**.
  Focused editor and core tests initially passed 77/80 (`6a389d5d`).
  The Follow width and mesh pick fixes left compact Rotation failing
  (27/28 at `5cc653d7`). The [caret tests](../editor/inspector_travel_tests.blood)
  and three related files then passed 7/7 at `445551a9`, including a
  second simulated window. [Shared navigation](../editor/glass_controls.blood)
  passed 23/23 at `976e3774`. The standalone Music cue row fit and stacked as expected at three
  widths. These memory tests leave the running split editor, physical IME,
  screen reader and Mac failures below open.
- **GUI-EVENT-010, GUI-LAYOUT-014**. Xorg, Mesa software Vulkan, 96 DPI,
  1672 × 941 client at 1×. At `3c46999c`, restrict Follow to writer b
  in View 2, change the root from b, pause and repeat. Both Scenes
  updated. Only the chosen Scene had the Following cue. At revision 8
  both Ctrl+Shift+Enter and a personal Ctrl+Shift+R binding restored
  pixel-identical pairs with unchanged owner snapshots (`visual30/follow-first`).
  The marker fixture covers [UI-092](matrix.md#design-ui-092) scope only.
- **GUI-LAYOUT-005, GUI-UX-009**. At `fd52aedb` the published Harborlight
  scene also restored identical two-pane pixels at revision 2
  (`pierfront30/harbor-view`). The [UI-066](matrix.md#design-ui-066)
  comparison exposed an inconspicuous Restore glyph and a transient
  frame-size change. The [label test](../editor/toolbar_hint_tests.blood)
  and related tests passed 23/23 at `4592ae4a`. Selecting Sail and opening
  details clipped the Point & Tell actions. A heading click selected
  Coast through the card. No task was sent. Retain `title-passes.mp4` as
  a failure witness. A dirty close needed fixture teardown. No native
  exit or protected-storage credit for this session.
- **GUI-LAYOUT-006, GUI-EVENT-009**. At the same revision, open a
  floating Pier Inspector in a 960 × 606 split, enter Rotation Y of
  45°, Tab to Review and press Escape. The project stayed at revision
  4. The next key missed the field and Tab went to Search
  (`pierfront30/compact-turn`). Reopen native focus recovery despite
  the passing memory cases.

### Harborlight in the editor

**GUI-LAYOUT-014, GUI-UX-009, CINEMA-001, CINEMA-002, CINEMA-003.** Follow the
[Harborlight guide](../docs/examples/harborlight.md) on a disposable project.
At `f57e3361`, normal and optimized Python runs of the
[builder](../tools/desktop/harborlight.py) produced identical logs for
eight frame reads and the Foley check. Existing directories, including
empty ones, and a symlink parent were refused. Reopen and Close passed.
A simulated lost reply after real creation kept the error and closed
the service (`crab/harbor-guard`, `crab/harbor-interrupt`). This is a
launcher failure test, not a power-loss experiment.

With the tree of `f9b2bd9c`, run `build/ichor open` on that fixture.
Linux X11, 1672 × 941, 1×, 96 DPI, Mesa software Vulkan. Dev hashes
(editor, CLI, ordinary service) start `b51ae49898dc`, `2c908937fcf4`,
`9f6509b18170`. All 21 observations through exit matched project and
source revision 2, hashes `103d2a72e12c` and `7e8778f01d06`.
See `sundown30/lighthouse` in the private screen records.

- **Scene.** Split across. Maximize the right view and restore it. The
  [Restore](matrix.md#design-ui-066) action was labeled. Before and after
  PNGs matched (`80b098708ce8`). The fitted frame is passive while the new
  view loads. [Hold, hit and focus tests](../editor/pane_hold_tests.blood)
  passed with six related files (23/23, `ready/sundown-ui`).
- **Point & Tell.** The first enlarged height case exceeded the card by
  about one logical pixel (19/20, `bay/point-cover`). With the corrected
  spacing, select Sail and open details. Both actions fit. Clicking the
  heading no longer picked Coast through the card. `actions.png` and
  `protected.png` matched. A reframe required a fresh pick. Locate moved
  the requested companion view. [41](matrix.md#design-41) covers the
  targeting direction. No agent task was sent.
- **Camera.** Compare ticks 95/96 and 239/240. The running camera changed
  on each cut. The RGB camera region at tick 144 matched after seeking
  away and back (`4f05487f87e` prefix). The measured peak was 4096 at
  sample 115337. [29](matrix.md#design-29) guided the monitor and tracks.
  This six-second example uses animation and Foley. It leaves the
  [Dawn fixture](../docs/architecture/tooling/authoring/cinematics.md#acceptance-checks)
  with music and real device output open.
- **Draft.** Dragging Shots rolled B/C from 240 to 263. The private cut
  survived a Scene tab round trip. Discard restored 240. On the Time
  ruler, seeking 144 → 263 → 144 left the cut at 240. The distinction is
  now labeled where space allows (`506df382`, 24/24 focused native tests
  in `ready/time-cue`). The recording predates those labels. On this
  build silent playback advanced the clock with a blank monitor until
  it stopped.

### Compact Inspector and native return

**GUI-LAYOUT-005/006/008/013, GUI-EVENT-009, GUI-FOUND-001, GUI-UX-005.**
Same `f9b2bd9c` editor, X11, `sundown30/compact-live`. Open Split Lens on
a four-object scene. Pin Rowboat and Lighthouse, select Pier, then move
Pier and delete and recreate Rowboat from a second writer. The old pin
released and Lighthouse stayed pinned. Resize to 960 × 606. All 28 owner
observations from revision 4 through draft discard matched `d32e5c9e47b5`.

- The earlier 567/568 editor and player run at `9107ac5f` exposed the
  missing scroll cue. The follow-up at `18df47b2` still failed one of
  32 cases. Restore the cue and defer keyboard delivery until the draft
  remounts. The focused rerun passed 7/7 (`north/center-compact`).
- Float Pier, filter Rotation, enter 45 in Y and Tab to Review. Escape
  restored the caret. Typing 6 produced 456. After cancelling again by
  pointer, 7 produced 4567. See `continue-after-escape.mp4` and
  `continue-after-pointer.mp4`. The [compact study](matrix.md#design-ui-108)
  has one simple row. The actual card scrolls to reach the axes and
  review actions.
- Detach the draft into a distinct X11 window. Switch to Shore, then use
  Alt+F4 in the detached window. Scene stayed inactive. On returning,
  Pier still held 4567. Repeat with `14.` and Mesh open in Shore.
  The partial decimal and the scrolled card survived (`restore-decimal.mp4`).
  The [native return witness](../docs/architecture/tooling/workspace-witnesses.md#detach-and-recover)
  still requires independent display, missing-origin and permission cases.
- High contrast preserved Y and returned identical pixels. Switching to
  larger controls hid Y, and typing after switching back missed the field
  (`lost-focus.mp4`). The draft stayed in memory. No protected recovery,
  physical input, IME, VoiceOver or performance credit from this session.

### Camera and Inspector follow-up

**CINEMA-003, GUI-FOUND-001, GUI-UX-005, GUI-LAYOUT-013.** Local
integration tree `d3cf2f5f` combined the silent camera change
(`da72b87b`) with the first field-resize correction. Same X11 setup,
editor hash prefix `502b82389ced`. With the cache off, the native
editor/player suite passed 581/581 (`north/desktop-glass`).

- **Harborlight.** The five focused cinema files passed 32/32 on the
  camera change. In `tideglass30/harbor-glass` the running monitor
  showed labeled samples on the silent clock, cleared between shots
  and settled on Beacon. Pause at 198 and seek back to 144. The full
  1672 × 941 screenshots at 144 matched (`1617ac73b6ae`). No source or
  snapshot change. This is sampled playback. It leaves gaps during
  reads and provides no continuous video or speaker evidence.
- **Warning recovery.** A mistyped ID left a stale missing-asset
  warning after successful inspection. Eight focused tests including
  [retry ownership](../editor/source_inspect_tests.blood) passed on
  `1bd34971` (`ready/inspect-recovery`).
- **Compact Inspector.** In `tideglass30/scale-check`, type `14` in
  Rotation Y, enlarge, type the decimal point, restore and type `8`.
  The field showed `14.8`, still on revision 4. Enlarging again and
  pressing Tab skipped from Y's plus button to the toolbar. Returning a
  detached draft with the caret before the decimal into inactive Scene
  restored `14.` but lost the next keystroke on workspace return.
  Keep `wide-steps.mp4` and `caret-return.mp4` as failure witnesses.

At `f60ae8f5` the [Inspector tests](../editor/inspector_travel_tests.blood)
passed 4/4 (`ready/axes-routing`). Replay the same 960 × 606 case on
the built editor (`7cf2529f2c3c`, `scalecomplete30/axes-roundtrip`).
Y kept input on both size changes. Tab reached Z, Review and Discard,
then Shift+Tab returned to Y. With `14.` the unavailable Y steppers
were omitted. Tab to Z and Shift+Tab back produced identical screenshots.
The heading scrolled away, the active fields stayed readable, and an
edge of the next row remained visible. The owner snapshot stayed at
`d32e5c9e47b5` through discard. Compare [UX-061](matrix.md#design-ux-061)
and [UX-064](matrix.md#design-ux-064). This tests focus traversal, not
stepper activation.

### Native return, score and retry

At `5d7768ba` (tree `73aa7dbd`), the same editor/player command as the
[combined run](#combined-linux-run) with verdict caching off passed
587/587, zero refusals, skips or cached cases (`north/winter-uncached`).
Check and lint passed on the eight final Inspector and Music files.
The two focused test files passed 8/8 (`north/return-preflight`).
These runs and the captures used separate workspaces with identical
trees. Dev editor `1e1098f38ec2`, same CLI and service as Harborlight.
Linux X11 at 1× with synthetic keyboard and pointer events.

- **GUI-LAYOUT-008, GUI-LAYOUT-013.** Repeat the Pier case with Y set
  to `14.` and the caret immediately before the point. Close the
  detached Inspector while Shore shows Mesh. Mesh stayed active.
  Select Scene and type 9 without clicking the field. The card showed
  `149.` with the caret after 9. The companion pin still named
  Lighthouse. The owner hash remained `d32e5c9e47b5` at revision 4
  through discard (`calm30/origin-field/caret-return.mp4`).
  [Stale return and newer focus](../editor/inspector_return_tests.blood)
  are memory cases. Keep monitor loss and Mac input open.
- **GUI-UX-005, GUI-UX-006, GUI-UX-011.** Split Scene across, search
  Music and open `credits` in the three-note test project. The old
  roll lacked most guides. In `calm30/score-checked` use only the
  successful split (`split-and-search`, then `fresh-*`). An earlier
  click missed the menu and left Scene open. At 1672 × 941 the
  [roll](../editor/music_roll.blood) displayed all twelve pitch rows,
  pulses, playhead and velocity stems. Select E4, press Right and Left
  (48 → 49 → 48 pulses). Maximize and restore. Before and after PNGs
  matched (`a367a1557a68`). Drag the selected block in the maximized
  pane to 73. At 960 × 606 scroll down to C4 and velocity
  (`scroll-grid.mp4`). Maximize again and use Undo to return to 48
  (`note-reverse.mp4`). Project revision stayed 0, hash `4dafd008a322`.
  The action area changes height for a draft. Locate controls again
  after editing. Compare [34](matrix.md#design-34) for the interaction.
  This fixture shows one octave over four beats, with no audible output
  or claim of full arrangement coverage.
- **CINEMA-003.** In the [Harborlight project](../docs/examples/harborlight.md)
  inspect `no-light`, then enter `harborlight` and press Inspect again.
  The global warning was still present at the end of `retry.mp4`.
  In `calm30/camera-check/correct-source.mp4` the click on Inspect
  opened the sequence and cleared the header warning. The creation
  form was no longer mounted. Silent Follow showed labeled stills
  with gaps, including three placeholder captures. Pause at tick
  209, seek back to 144 and compare the full PNG (`4a74e3256be0`
  both times). The camera RGB crop matched the earlier run, including
  after measuring the mix and returning from split. The peak again
  read 4096 at sample 115337. Looping from C at tick 337 returned
  to A at 31. This verifies those samples, not continuous video,
  audio output or clock precision.
  A roll past B with A selected reported `cinema.range` and kept
  the source. Select B, then move its end from 240 to 263. The private
  cut dropped automatic stills. Discard restored the 240 boundary.
  Project and source stayed at revision 2 throughout.

### Editor and CLI over the project service

**GUI-UX-002/005/006/009/011, GUI-CMD-002, GUI-EVENT-006/009,
GUI-LAYOUT-013, AG-EDIT-006, CINEMA-003, E2E-CODE-002.** Same Linux
tree and toolchain as [the window checks](#native-return-score-and-retry).
Set `ICHOR_BIN_DIR` to the [dev build](../integration/README.md)
and `BLOOD_NO_VERDICT_CACHE=1`. An initial request reused a retired
compiler cache and stopped with `DiskFault.Corrupt` before any case
ran (`north/last-owners`). Use an empty `BLOOD_CACHE_DIR`.

```sh
BLOOD_NO_VERDICT_CACHE=1 BLOOD_CACHE_DIR="$(mktemp -d)" \
blood test integration/music_editor_tests.blood integration/music_checkpoint_tests.blood \
  integration/cinema_editor_tests.blood integration/cut_checkpoint_tests.blood \
  integration/inspector_editor_tests.blood integration/navigation_editor_tests.blood \
  integration/point_input_tests.blood integration/paired_editor_tests.blood \
  --engine native --timeout 600 --json
```

The fresh run passed 8/8 (`north/fresh-owners`). These use memory
Rune with real processes. Compare score revisions and gameplay samples,
recover private music and cut drafts after process loss, and compare
Dawn across edits, restart and both cuts. The other cases exercise a
competing save, thirty keyboard cancellation paths, corrected targets
and Signal Ridge reimport with lost replies. Keep audible playback,
protected OS storage and native window evidence separate.

## Native CI on Apple Silicon

29 December 2026 • macOS 27.3.1 arm64, Blood 0.0.26, Apple clang 21.
Local cleanup over `549b3b4`, through `8d64a93`. Verdict cache disabled.
Private evidence under `ichor-cleanup-evidence/`. These are separate runs.

- **QUAL-01, B-01 through B-08**. Cold resolution and offline fetch verified
  15 locked dependencies. The native probe runner passed all eight gates.
  Checked 210 artifact hashes and compared 108 probe invocations and exits
  with the previous runner. See `native-probes-final/summary.json`.
- **CI controls**. 105 standalone Blood tests passed across runner (24),
  policy (10), delivery (23), probes (8), platform (5) and progress (35).
  Live GitHub and OSV queries returned no matching advisories for the
  pinned actions and compiler. Actionlint passed. The focused wrapper passed
  23 workspace, 37 tooling and 3 service smoke cases (`current-focused/`).
  Matrix and queue checks passed. Media validation decoded 24,921 frames
  across 257 files.
- **GUI-UX-005, GUI-UX-006, GUI-UX-009**. At `4dae3f7` lint was clean.
  Full workspace tests passed 1,272/1,274. The wrapper stopped on Music
  split panes and Point Check width (429.846 against 400). Both failed
  on untouched `549b3b4` too (`baseline-ui.json`). Keep both failures open.
- **SES-ATOMIC-019, E2E-CODE-004**. Against the `e5d7cd7` release build,
  seven pilot cases and both original and minimized witness replays passed
  (`pilot.log`). Source LLDB and the agent benchmark each passed 1/1.
  Rune offscreen scenarios passed 12/12. The separate process selection
  passed 164/166 (`process.json`). Storage restart inherited a conflicting
  workspace-specific BLOOD_DB. Game-code restart hit a child-process
  assertion under load. Both passed with BLOOD_DB unset and BLOOD_JOBS=2
  (`process-recheck.json`). The second cause remains unconfirmed.
- **Distribution**. The sparse native verifier built independently and
  checked all three ad hoc arm64 archives outside the checkout. Signatures,
  dependencies, hashes, create/reopen, both examples, starter tick 8 and
  install/play/resume after moving the project passed. Editor and installed
  player windows appeared (`mac-verify.log`). Platform collection recorded
  eight passes and seven incomplete outcomes. Interactive QA, hardware,
  Developer ID signing and notarization remain open.
- **Linux**. On the base revision the [Rune build](https://github.com/ricky-yosh/Ichor/actions/runs/52661181611)
  linked both apps and exercised help. The [archive job](https://github.com/ricky-yosh/Ichor/actions/runs/52661360332)
  built packages but sparse verification lacked `qualification.run`.
  The replacement uses the standalone Blood delivery package. Hosted Linux
  builds, Ubuntu package policy and extracted Linux verification are pending
  for this branch.

## Blood 0.0.26 on Linux

29 December 2026 • Debian 13 x86-64, Clang/LLD 19.1.7,
[official 0.0.26](../docs/research/blood-setup.md) at `5e39bf1d`,
binary SHA-256 prefix `f6f1c44da629d35f`, native report `e4c47676`,
lock `3fd56d4a1a7c7774`. All Blood test selections below used
`BLOOD_NO_VERDICT_CACHE=1`. Private run names in this section refer to
the local archive `continuation-20261229/runs/` (commands, stderr and
outcomes). Paths starting with `screens/` are in the sibling capture
archive `continuation-20261229/screens/`. Neither is a repository path.
[Development probes](blood-runs.md#blood-0026-on-linux) remain local.

- **Migration, CONTENT-019, SES-DEBUG-015, SES-CATALOG-013.**
  Starting from `f3f8312e`, updated dependencies first. The 0.0.26 CLI
  rejected a 0.0.24 target below its minimum pin. Previewed and applied the
  combined 0.0.23→0.0.26 rules once. Fifteen dependencies verified.
  The first [headless selection](../tools/ci/native/main.blood) passed 696/698.
  Recomputed the importer digest from the ordered sources and image pin,
  and encoded the same clock and CLI replay draws using canonical zero runs.
  On `ea91aec8` the native rerun passed 698/698 (733 cases, no cache,
  skips or refusals, `up26/current-headless` digest `858561d5ef16bab6`).
  Workspace lint and all 37 native tooling checks passed.
- **E2E-CODE-004, SES-RETRY-006, SES-CONFLICT-005.** On the pre-digest
  migration tree `e43985a9`, `sh tools/build.sh dev` built five tools.
  With `ICHOR_REQUIRE_SOURCE_DEBUG=1`, LLDB 19.1.7 passed
  `python3 -B tests/source_debug/check.py -v` and the seven native
  [controls](../dev/source_debug/control_tests.blood),
  [project](../engine/gamecode/project_tests.blood) and
  [child checks](../integration/source_debug_tests.blood). IPC plus
  Point & Tell passed 12/12 including the two-client race. VM transaction
  checks passed 6/6. This does not establish hosted or Mac parity.
- **GUI-LAYOUT-010, GUI-EVENT-008, SES-PREVIEW-023.** On 0.0.23,
  `blood test editor/ --engine native --timeout 900` passed 330/333.
  The pre-digest migration's editor and player run passed 339/342.
  Both failed Copy release, template import and obsolete preview replies.
  `53cad492` keeps the exact submitted grant and exercises repair after
  removing the Assets read separately from revoking the session stream.
- **RENDER-SNAP-002, SES-REDACT-022.** On the combined sources at
  `3b866d23`, `authB/editor-blood` passed 49/49 native cases across
  lifecycle, profiles, release, preferences, session, catalog and project
  rendering. Rebuilt all five tools. `blood test integration/project_scene_tests.blood
  integration/ipc_tests.blood integration/point_tests.blood --engine native
  --timeout 600 --json` passed 13/13 (`authB/wire`, digest `3be6d18d1ddc3e01`).
  Two authorized profiles agreed at the same revision. Restricted profiles
  saw indistinguishable denials. A revoked grant could no longer read.
  1600×900 passed, 1600×901 was refused. This is a preview, with no
  VER-VIS-001 credit. The default CLI replay passed. VM ran the strict
  tape case and refused two host-effectful model cases. The matching
  [three native cases](../verification/README.md) passed.

### Clean headless run

**SES-ATOMIC-019, E2E-CODE-004, SES-CATALOG-013, AG-UX-004.**
On `3b866d23`, a fresh checkout and output directory ran
`python3 -B tools/ci/check.py --full --out "$OUT"` with a writable
private mirror after a read-only cache prevented initial setup.
The [CI recipe](../tools/ci/README.md) completed in 1,381 s with all five
dev-build binaries. The native selections passed 707 headless, 37 tools,
163 process, one strict LLDB and one agent smoke test. The Python child
debugger check passed. These 909 uncached Blood selections include the
two-client Point & Tell race. The [CLI pilot](../verification/README.md)
compared the release server, detected the planted mismatch in
`author.batch.apply` and replayed both witnesses (four checked actions
reduced to one). See `fullhost/verify2` including `pilot.log`, test JSON,
discovery lists and `ichor-qualify.RcTqeBPb`. This run excludes desktop
and tagged device lanes. Hosted parity is open.

**QUAL-08, CONTENT-022, PERF-04, QUAL-07.** On the same checkout the
[Linux release fixture](../tools/platform/README.md#linux-release-reproducibility)
produced identical packages twice (`a5989d1c295888fe`), distinct reduced
and updated packages, and passed installation, rollback, recheck and
17 Python controls. The [quiet regression](../tools/platform/README.md#linux-headless-regression)
ran both release bench games through 90 interruption transitions each.
Peak unloaded bytes were 2,785,280 for the room and 2,719,744 for the arena,
below fixture limits 4,882,432 and 4,808,704. Six checker tests passed.
Private summaries in `fullhost/{repro,steady}` record local observations.
No device or publication qualification.

### Linux window probes

**GUI-FOUND-001, GUI-LAYOUT-006/014, MESH-WORKSPACE-001, TERRAIN-003,
TEXTURE-003.** The first 0.0.26 editor capture used integration snapshot
`3b940f86` and `blood build --release ichoreditor.main` (binary
`e97e3bc2a30dd4ca`) with the above release service and CLI. Linux Xorg,
96 DPI, xfwm4, Mesa lavapipe Vulkan, XTest input, disposable owner.
See private `screens/sea-e/{skiff,headland}`, with window PNGs, silent
interaction clips, action timestamps and independent CLI snapshot hashes.

- **18 / S05, UI-060.** At 1672×941 the floating Inspector cleared the
  skiff. Extruding face 49 by 0.08 m previewed 212 → 220 triangles.
  Pointer Maximize and Restore showed the split again. The name draft
  survived, but typing needed another click and one repeat open stayed
  in Scene. Super triggered the advertised Ctrl chords. The saved scene
  and source stayed at revision 1. Retest after the
  [primary modifier fix](../editor/shortcuts_tests.blood), including
  held keys, field selection, delayed reads and exact divider positions.
- **11 / 20.** A ridge drag proposed 160 samples across four tiles.
  The Texture view showed the sunset-panel model, UV image, channels
  and local stroke, including at 960×660. Browse took retries, the
  proposal stayed waiting and split controls overlapped the toolbar.
  The project remained at revision 5. Repeat with authorized plan
  completion, a hull seam, explicit Apply, Undo and restart. These
  captures do not establish the 3D hull or Mac appearance.

**MESH-003.** On `de809f67`, `blood test editor/mesh_limit_tests.blood
--release --engine native --timeout 600 --show-output --json` passed 2/2
on a quiet host. For 20 drags on 1,364 boxes, p95 pick, CPU preview
and cancel were 0.004, 42.51 and 0.85 ms. Peak RSS was 264,081,408 bytes.
The 1,365-box case refused without consuming IDs. See `perf26/limit-native`.
These provisional controls exclude upload and presentation.

**TEXTURE-003.** On the same quiet machine at `de809f67`,
`ICHOR_TEXTURE_LOAD=1 blood test editor/texture_load_tests.blood
--release --engine native --timeout 2100 --show-output --json`
failed the 16.67 ms press limit at 22.23 ms p95. Motion alone was
0.46 ms p95. Release with views, queue and preparation took 41.98,
40.48 and 658.21 ms p95 respectively. See `perf26/hull-load`.
The combined p95 of 0.48 ms hid the press failure. Keep the same
fixture and separate thresholds for the rerun.

### Linux input and authoring

Same [Linux graphics host](#linux-window-probes), 1672×941 at 96 DPI
unless noted. Release editor snapshots with the `3b866d23` service and
CLI (SHA-256 prefixes `20b8805ef36b`, `1f222caa612f`). Capture folders
include PNGs, clips, timestamped actions and ordinary CLI reads on
disposable projects. Repeat on the final tree and macOS.

- **GUI-LAYOUT-005/008/014, MESH-WORKSPACE-001.** `7e323477`, editor
  `c00008701b7f`, `screens/sea-o/s05`. The displayed extrusion in
  `proposal.png` is face 49 (0.08 m, 212 → 220 triangles). The fixture
  also dry-runs other faces. `scene-to-mesh.mp4`, `s05-caret.mp4` and
  `s05-resume.png` show both drafts. End then A and End then T appended
  on successive returns without a caret click. Ctrl+K opened search,
  Super+K did not. On the asymmetric split, Ctrl+Shift+Return twice
  gave identical before and restored PNGs (`d7c8e40db57e`).
  `detach-native.mp4`, `native-switch.mp4` and `native-return.mp4` show
  a separate 1120×780 window, reclaimed space, workspace switching and
  Alt+F4 returning the draft. Snapshot `8dd7a25060fa` and skiff
  `2f4c7c67fd6f` stayed at r1. The harness terminated the dirty main
  window. No crash or protected-storage credit. Retest the navigation
  hint, split view and 960×640 large-text reachability.
- **TEXTURE-003, TERRAIN-003, VER-RUN-001.** `2e782b72`, editor
  `eb3d5107fe89`, `screens/sea-r/tide`. On a flat sunset panel Discard
  kept r5, Apply produced r6, Undo and Redo reached r7 and r8. Reopening
  the editor on the running service showed the paint. Undo and inspection
  needed retries. Windward ridge proposals at 35% and 63% crossed four
  tiles. Only explicit approvals reached r9 and r10. The review displaced
  the canvas. Repeat after the [brush card change](../editor/terrain_panel.blood).
  Playing the 2D room and 3D arena and returning via command search left
  r10 unchanged (`e2461f03180f`). Play showed two Wait buttons and dungeon
  labels in the arena. Reference 49 remains proposed.
- **TEXTURE-003.** `57d9a344`, editor `c3c3af1ad062`,
  `screens/sea-w/hull`. On a separate skiff with 117 UV islands,
  the rotated brush crossed 965 texels. Review kept the r3 source
  `5143f0a28f`. Explicit Apply advanced once. After cleanly closing the
  editor and service, reopening the project and reselecting the source
  gave the same r4 snapshot `1491b43a384f` and source `eecd02b99d07`.
  The stroke reappeared on repeating the orbit. Apply had reset the
  camera, and the flat silhouette obscured depth. Inspect apparent gaps
  against per-texel visibility and seams on the specified hull before
  claiming design 20.

**CINEMA-003, SPRITE-003, SES-PREVIEW-023.** The editor, player and
focused engine selection on `d366724b` passed 421/423. The wide Cinema
shot and short Sprite timeline failed. After corrections,
`stage26/w/target` on `57d9a344` passed 435/435 uncached with no skips
or refusals. Run `blood test editor/ player/ engine/mesh/viewport_wide_tests.blood
engine/render/terrain_surface_tests.blood engine/texture/dab_tests.blood
engine/texture/drag_tests.blood --engine native --timeout 900 --json`.
These include the [preview refusal](../editor/graphics_feedback_tests.blood)
that drops stale pixels. The separate `wire26/graphics` preset process
selection passed 2/2 on `d366724b`. Memory Rune and real IPC do not
establish native window fidelity.

**TEXTURE-003 performance.** Repeating the earlier load command on
`66832e00` after the typed dab change still missed the first-press
limit (20.99 ms p95, `perf26/b/hull-load`). Movement was 0.41 ms.
Retain the limit and check host scheduling separately from paint work.

**GUI-EVENT-001, GUI-EVENT-004, VER-RUN-001.** The first five
`wire26/rune` process checks passed the shared Scene and Music paths.
Creator trials, capture and monitoring failed. After correcting focused
commands and visible pane expectations, `wire26/three2` passed Creator,
capture and two reporting guards on `230ae2a1`. Monitoring still failed.
On `fc84de54`, `stage26/watch` passed the monitor and both guards.
Changing pane focus advances the local revision. Maximize hides a sibling
without altering that layout. The monitor still checks job identity,
staleness, world pixels and tick. These runs used a memory editor, real
worker, service and CLI. Private `commands.tsv` files identify selections.

**MESH-WORKSPACE-001, GUI-FOUND-001, GUI-UX-005/006, TERRAIN-003,
TEXTURE-003, SPRITE-003, CINEMA-003.** On `230ae2a1`, run `blood test`
on [appearance](../integration/appearance_tests.blood), Mesh
[editor](../integration/mesh_editor_tests.blood) and
[reopen](../integration/mesh_reopen_tests.blood), plus each of
`integration/{terrain,texture,sprite,cinema}_editor_tests.blood` with
`--engine native --timeout 2100 --show-output --json`.
`wire26/sources` took 872 s. Four of ten passed, covering hull paint,
both Sprite cases and Cinema. The three Mesh paths, two Terrain paths
and live appearance check failed in the editor child. Its sanitized
summary did not identify the failing lines. With reporting change
`dd9b5afe`, the `wire26/sites` rerun passed three privacy guards and
located the appearance, shared Mesh and terrain-seam failures at
`mesh_input_tests.blood:38` (keyboard focus). See the
[service follow-up](#linux-service-and-window-follow-up).

### Linux service and window follow-up

Use the [same Xorg host](#linux-window-probes) and
[CLI pair](#linux-input-and-authoring) for captures. The integration
suites use a memory frontend and real processes with the dev tools
from `wire26/build`. Keep [native qualification](native-parity.md#pairs-still-required)
separate.

- **GUI-FOUND-001, GUI-UX-005/006, MESH-WORKSPACE-001, MESH-003,
  TERRAIN-003, TEXTURE-003, SPRITE-003, CINEMA-003.** Repeat the ten
  cases above. After revealing clipped controls, `wire26/ready` still
  failed appearance. The enlarged Mesh row lost reachable controls.
  The [composition regression](../editor/theme_tests.blood) failed in
  `wire26/combined-body` (76/77), then passed with related cases in
  `wire26/combined-body3` (79/79). On `787b4bc5`, `wire26/body787`
  passed **10/10** in 727 s including both draft owners, token changes,
  picking and play output. All six failed memory-host cases passed
  in this rerun. Repeat in physical windows.
- **E2E-UI-004, GUI-UX-002, GUI-CMD-002, GUI-EVENT-006/009.** Select
  `integration/{inspector_editor,review_editor,surface_editor}_tests.blood`
  in Bash with the same native flags. `wire26/lens-check` and
  `stage26/reach-lens` each passed only the surface case. The other two
  reached a clipped item, then failed on pending text and an unavailable
  control. Restore a displaced draft explicitly, pump keyboard frames
  before reading selection and finish private cleanup. On editor snapshot
  `104beb92` (same editor as `1d88dc60`), `stage26/lens-all` passed
  117/117 and `stage26/lens-104b` passed **3/3** in 448 s. Includes
  lost reply, 30 competing edits and layout round trip. No skips,
  refusals or cached results.
- **GUI-LAYOUT-013, GUI-UX-011, TERRAIN-003, TEXTURE-003, SPRITE-003, CINEMA-003.**
  At `1d88dc60`, select the five `integration/*_checkpoint_tests.blood`
  fixtures for Terrain, Music, Cut, Texture and Sprite with the same
  flags. `wire26/restore108` passed 5/5 in 552 s with unchanged Linux
  OOM-kill count. These deliberately kill the editor and exercise the
  private fixture store and authorized reopen. No macOS Keychain claim.
- **GUI-EVENT-001/004, VER-RUN-001, SVC-INPUT-001.** At `f80be9d8`,
  `blood test integration/ --tag rune --engine native --timeout 2100
  --show-output --json` passed 12/12 in 957 s (`wire26/rune104`).
  Five template projects, five editor scenarios and two installed
  players are separate from the graphics tag. `gui26/new-caption`
  passed ten player tests and `python3 -B tests/player/smoke.py`
  for both `starter` and `shooter`. In `screens/player26/games-caption`,
  release player `4089527603fa` showed the initial action and a changed
  binding. Compare `lantern-button.mp4` and `ridge-binding.mp4`.
  Two fresh projects in `gui26/both-clean` differed in lineage.
  That comparison failed and cannot establish reproducibility for
  the same project.

#### Inspector and Activity in Linux windows

**GUI-UX-002, GUI-LAYOUT-006/008/013, GUI-EVENT-006/011, GUI-CMD-002.**
In `p-demo`, select Root with the skiff in `scene-main`. Keep Position X
draft 14 against 12. Have CLI writer b save 16. Require explicit
resolution and preserve unfinished input across windows.

- **UI-105, UX-073/091.** Editor `ca348e92` (`f196a30cc07e`),
  `screens/sea-next/axes`. Compare `actual-sixteen.png`, a further
  edit in `superseded-edit.mp4` and `retain-saved.mp4`. It took three
  final Apply attempts to go from r7 to r8. Undo and Redo produced r9
  and r10. Taking saved on the pin retained r12, snapshot prefix
  `e31a5675dac7`. On `6a058560` (`ee42d5036758`),
  `screens/sea-apply/single/one-approval.mp4` shows one final Apply
  committing r3 → r4. Opening that review still needed a second
  **Apply mine** request during polling. The full review obscured the
  Scene. Repeat both transitions, cancellation and revocation.
- **S01, UI-065/067, UX-046/065.** In the first run, filter the pinned
  properties, clear, dock, hide and reveal. Type 32.5 in Rotation Y.
  Detach to a distinct 1120×780 window. Switch to Coast, remove the 5,
  press Alt+F4, then choose Scene. The field retained `32.`. A second
  detach and explicit **Dock** placed the tab on the left.
  See `switch-focus-with-draft.mp4`, `return-to-hidden-origin.mp4`,
  `scene-again.png` and `dock-by-command.mp4`. All kept r15 and
  `6e6b055ee930`. The obsolete hidden message remained after return.
  The owner-scoped correction in `28263061` passed 55/55 on
  `5398b481` (`wire26/show-hint`). Repeat the rendered check and
  [missing-display cases](../docs/architecture/tooling/workspace-witnesses.md).
- **47, S07, UI-092, UX-071/074.** In the first run, explicitly enable
  Follow for b, pause, resume and stop. Compare `paused-edited.png`
  with `after-follow.png`. Inspecting a row replaced the whole canvas.
  In the second run, `open-event.mp4`, `no-pass-through.mp4`,
  `detail-enlarged.mp4` and `review-only.mp4` show the working view,
  keyboard focus, enlarged controls and Escape back to the event.
  A click on the shielded workspace and cancelling Undo retained r4,
  `a11b63c9e6`. Independent visual review found the actions legible.
  Recheck simultaneous cameras and native assistive input.

#### Large source measurements

**MESH-003, TEXTURE-002/003.** CPU wall times without a concurrent
build. Run `blood test` on [mesh limits](../editor/mesh_limit_tests.blood)
or [hull load](../editor/texture_load_tests.blood) with
`--release --engine native --show-output --json`. Set
`ICHOR_TEXTURE_LOAD=1` for the latter.

- `787b4bc5`, `perf26/quiet787/limit-native`, 2/2. On 20 samples with
  1,364 boxes the p95 values were 0.005 ms pick, 63.44 ms proposal
  and 1.55 ms Cancel. Separate this from
  [service persistence](../integration/mesh_limit_tests.blood) and
  real input-to-display delay.
- `perf26/quiet787/hull-load` and `perf26/quietborrow/hull-load`, 2/2
  each on `787b4bc5` and `31bd4154`. The second editor change landed
  in `56ddf9c3`. On the same 100 strokes (25,500 moves), both passed
  the provisional 16.67 ms p95 press and move thresholds. The new
  borrowing probe reads two pixels without uploading. The timed
  input path still takes an owned copy. These runs cannot attribute
  a speedup to the borrow or qualify GPU uploads.

| ms | Prepare p95 | Press p95 | Move p95 | Queue p95 | Release views p95 | Worst press |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 716.43 | 15.91 | 0.57 | 76.83 | 89.92 | 378.83 |
| Second | 1,474.94 | 11.40 | 0.77 | 23.02 | 23.12 | 116.63 |

Check stalls separately from stroke feedback. In the earlier
`screens/sea-surface/hull` window run (`84a9c9ca`, `55d43c71e9ad`),
`keep-angle.mp4` and `reopen-painted.mp4` show the shaded view,
Apply and re-open. The r4 project hash prefix remained `1491b43a384f`.
Repeat with the current upload path.

## Linux dev continuation

26–27 December 2026 · Debian 13 x86-64, Blood 0.0.23 (`304e45c1`, source
`f3fc22cb`), Clang and LLD 19.1.7. All Blood tests below used
`BLOOD_NO_VERDICT_CACHE=1`. Private test receipts and command logs stay
outside Git. The [checkpoint commands](#26-december-local-checkpoint)
use the native test engine. An editor suite on this host exercises
model and memory paths. It cannot qualify Mac windows, Keychain, audible
output or assistive technology.

- **Incoming `6f03759d`**. On a clean copy, the [qualification probes](../tools/ci/README.md#reproduce-locally)
  passed setup and B-01 through B-08. The full wrapper passed lock,
  SDK, template and Blood checks, then stopped on 22 lint findings.
  Separately, the five authoring directories passed 40/40. Cinema had
  no matching tests. Neither result covers service or installed play.
- **GUI-EVENT-010, GUI-EVENT-011, SES-CONVERGE-012, GUI-LAYOUT-014**.
  The checkpoint editor run passed 169/172. On change `wmmlznmkozpt`,
  `blood test editor/ --engine native --timeout 900` passed 172/172
  twice, isolated and integrated. [Activity](../editor/activity_tests.blood)
  now checks the maximized pane ID and the active and focused editor
  through 100 commits, 1,000 previews and five outcomes. [Search](../editor/main_tests.blood)
  exercises the native-platform shortcut and verifies no text leaks to the
  filter. [Scene audio](../editor/run_sound_tests.blood) uses a cursor key
  for authenticated catalog pagination. These were fixture corrections.
  Native input, placement, focus and sound observations remain open.
- **MESH-001, AUTHOR-001**. On `6f03759d` only 25/26 combined process
  cases passed. The authorized second author received a scoped conflict,
  while the rowboat test expected null details. On `lstmtzrp` with the
  same service and CLI, 27/27 passed. [The mesh checks](../integration/mesh_tests.blood)
  compare all changed paths and both revisions on stdin and socket,
  require no details for the delegated caller, race shared against forked
  extrusion with two live clients and force each order separately. One
  event, one owner receipt, no loser receipt and an unchanged revision
  after retry. The original shared and fork tests include a lost reply,
  restart and reversal. These binaries came from the five build steps
  in the [development wrapper](../tools/build.sh) after restarting the
  Debug pair in fresh compiler storage on a disk-full error.
  S05 visual, pointer, cold game and platform checks remain separate.
- **CONTENT-019, MESH-002, TEXTURE-001**. Change `orpsvtkr` on `b65a2e8b`
  passed 92/92 native tests in `engine/{mesh,render,texture,content}/`
  (`--timeout 600`). The updated importer accepts prior MSH2 data and
  still rejects it under an OBJ-only pin. A round trip preserves hull color
  and tangent normals at a UV seam. The brush and topology test files also
  passed 4/4 with `--engine vm`. These checks exclude live painting,
  installed gameplay and native display comparisons.
- **SES-CATALOG-013, E2E-CODE-004**. The clean `6f03759d` Linux full
  headless targets passed 591/591 native tests including catalog and
  template checks. The dev wrapper built all five tools. The strict
  `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 -B tests/source_debug/check.py -v`
  failed with `debug.unavailable` (missing `/usr/bin/lldb`). No
  breakpoint or hosted parity credit. The separate tooling run passed
  28/37 with copy and I/O failures, then 37/37 on repeat. Cause open.
- **GUI-LAYOUT-002, GUI-LAYOUT-013, GUI-EVENT-006**. On change
  `uxyqwszl` over `1bcd2b54`, `blood test editor/ --engine native --timeout 900`
  passed 174/174. [Score cases](../editor/draft_music_tests.blood)
  keep a private take and score with their editor across suspension,
  workspace moves and secondary Close. Only the owning editor can
  reconcile an in-flight edit when an old layout also has a Music tab.
  These are model receipts. Test real audio, Keychain recovery, service
  interruption and native detach separately.
- **GUI-LAYOUT-006, GUI-EVENT-006, GUI-FOUND-001**. After the editor
  ownership and receipt lint fixes (`ysvnpslx` over `4fa62b41`), the same
  editor suite passed 174/174. `blood check` and `blood lint --json`
  over all [CI scopes](../tools/ci/native/main.blood) passed with zero findings.
  This clears the 22 checkpoint lint findings on this tree. Run the
  complete wrapper again after merging authoring changes.
- **GUI-LAYOUT-001–009, GUI-LAYOUT-013/014, GUI-CMD-001–003**.
  Repeating the layout, profile, workspace view, shortcut, draft and Zoom
  test files on `33df62b9` passed 61/61 with the same native flags as above.
  These cases include [four-pane restore and input](../editor/workspace_view_tests.blood),
  [two-group migration](../editor/layout_migration_tests.blood),
  [session and named layouts](../editor/profile_tests.blood),
  [private checkpoint guards](../editor/draft_tests.blood) and
  [shortcut editing](../editor/shortcuts_tests.blood). Follow the
  [schema 2 guide](../editor/README.md#workspace-layouts) instead of
  assuming the old two-group limit. Physical monitor changes,
  platform delivery and crash recovery remain open.
- **SES-PREVIEW-024, SES-RETRY-006**. The clean `6f03759d` process lane
  passed 100/103. One obsolete mesh assertion and two preview tests
  assumed the old error or replay behavior. On change `lpkulyww` over
  `5a6e9506`, `blood test integration/preview_tests.blood engine/preview/
  --engine native --timeout 600` passed 30/30 against the clean dev binaries.
  [Accept vs revoke](../integration/preview_tests.blood) now requires
  one attributed commit and a redacted refusal on both transports after
  withdrawal, before and after restart. With no withdrawal the exact
  receipt survives restart, while a changed payload is rejected.
- **Scene edit pilot**. On clean `6f03759d` the production-server
  [qualification run](../verification/qualify.sh) passed 7/7 with the
  pinned test-only package, including 1,781 states and 23,148 edges
  through depth six. The original and minimized injected-failure
  replays each reproduced the same witness. Private pilot log, executable
  checksums and replay files retained. This run predates the importer
  and authoring changes.
- **AG-EDIT-006, SES-RETRY-006**. On `rrpltkoo` over `e345586f`,
  against the clean `6f03759d` development binaries, the Point, preview
  and IPC files passed 24/24. The [checkpoint author, mesh, point and
  IPC command](#26-december-local-checkpoint) passed 27/27. Repeating
  `ichorchecks.point test_two_clients_race_at_the_same_revision` five
  times passed 5/5. Each run started two waiting clients, checked the
  correction or edit winner and loser, sole binding and event count,
  and stopped the owner. The reported 11/12 failure did not recur here.
  The [real-time expiry test](../integration/README.md#grant-expiry-across-restart)
  ran independently on snapshot `7edb1b48` over `6f03759d` against its
  local dev service and CLI. Passed 1/1 after a full hour. New work
  expired, restart removed the live grant and exact retries still
  recovered the one prior edit. No clock or deadline changes to the
  ordinary process suite. Inspect the private expiry JSON and binary
  hashes separately from the integrated process receipts.
- **SPRITE-001/002**. Change `suwzqlvm` on `a8ddaa98` passed 11/11
  native tests in `engine/sprite/ engine/delivery/export_tests.blood`.
  The [service](../integration/sprite_tests.blood) and [installed game](../integration/sprite_export_tests.blood)
  files passed 6/6 (`--engine native --timeout 600`) against the five
  dev tools built on combined authoring snapshot `dc062e3c`.
  `sprite-shore-crab-v1` kept two identical swatches separately editable
  through PNG and restart. Invalid imports, unauthorized reads, stale
  recolor and precommit loss gave no partial edit. Undo, Redo, G1/G2
  and revocation of either peer were checked separately. The installed
  player matched the expected claw and shell blocks on ticks 1–9 with
  source, project and export offline. At 400 × 240 the game camera fits
  40 pixels per metre, giving 5 × 5 blocks. The first test assumed 16.
  The [assembly witness](../engine/delivery/export_tests.blood) also
  removed the clip after resolution and verified that the prior release
  still launched. Opaque PPM checks cannot qualify native transparency,
  motion or input. Repeat on the integrated release build.
  Local evidence keys are `sprite-I` (engine and export, then package
  cache refusal), `sprite-I2` (process retry and lint), `combined-dev1-shas`
  and `run-index.jsonl`. Both offline package checks passed after restoring
  the pinned tree. These are development observations. Reproduce with
  `BLOOD_NO_VERDICT_CACHE=1` on the [Linux setup](#linux-dev-continuation).

  ```sh
  sh tools/build.sh dev
  export ICHOR_BIN_DIR="$PWD/build"
  blood test engine/sprite/ engine/delivery/export_tests.blood --engine native --timeout 600
  blood test integration/sprite_tests.blood integration/sprite_export_tests.blood --engine native --timeout 600
  ```
- **E2E-CODE-004**. The base `6f03759d` failed both strict launch checks
  with `debug.launch_denied` in an isolated Linux container. LLDB 19.1.7
  from Debian tried to disable address randomization, even for a trivial
  child. Keeping it enabled let that child exit normally. On change
  `unknkqok` the [strict Python comparison](../tests/source_debug/README.md)
  and 7/7 native cases passed. Both suites kept line 4 of `game.advance`
  after rejecting the line 5 comment. Two separate children agreed on
  breakpoint, inspect, step and exit stacks. The native command was
  `blood test dev/source_debug/control_tests.blood engine/gamecode/project_tests.blood integration/source_debug_tests.blood --engine native --timeout 600`.
  The development server used this change. The other four tools were
  from `6f03759d`. Host CI, LLDB 18 fallback and Mac parity remain open.
- **PERF-04, QUAL-07**. The [Linux headless regression](../tools/platform/README.md#linux-headless-regression)
  on `mkksxlpv` over `1096a9d2` passed all four native bench tests, the
  release collector and six Python checks. The [plan](../tools/platform/steady.json)
  was fixed before measurement (SHA-256 prefix `91104fa431a6`).
  Two warmups and 16 measured load/loss/rebuild/unload cycles per
  game yielded 180 OS-confirmed stop/continue pairs. Live RSS after
  the second warmup and maximum measured unload were 2,801,664 and
  2,801,664 bytes in the room, 2,666,496 and 2,707,456 in the arena.
  Every unload returned bodies, pinned voices and fences to zero.
  The [negative checks](../tests/platform/test_steady.py) also passed on
  two earlier runs of the same release binary (`dfdd3bde3647`). They
  perturb each measured cycle and both games. Registration, hashes,
  traces and summaries retained privately. The 2 MiB allowance is a
  local regression limit. No device or platform qualification changed.
- **TERRAIN-001/002, TEXTURE-001/002, CINEMA-001/002, MESH-001/002**.
  On `b66b1ef9` with dev tools built from the combined authoring tree
  `523379b9`, the four process files below passed 13/13. The first
  terrain run incorrectly required an authorized conflict to omit
  details. Its correction compares the entire error through stdin and
  the socket. Denied writers still get no private detail.
  [Terrain](../integration/terrain_tests.blood) checked P10/G4 through
  P13/G5, restart, adoption, replay and an installed 3D traversal.
  [Hull paint](../integration/texture_tests.blood) compared a five-texel
  mask across Undo, Redo and reopen, fork recovery and filtered maps.
  [Dawn](../integration/cinema_tests.blood) covered two clients, lost
  redo, rights, cancel, publication and sampling. These runs predate
  terrain occlusion in the painter.
- **TEXTURE-001, TERRAIN-001**. Change `tvyrprpz` on `4968995c`
  initially missed a translated terrain blocker. The [service fixture](../integration/texture_terrain_tests.blood)
  failed at the hidden plan on the former server (`44e5a5ed`).
  Offline at `d27f1a01` all 241 checks in the second command passed.
  A ridge now blocks the first sample and moving it behind restores
  the five-texel mask. The [published grid](../engine/author/texture_terrain_tests.blood)
  test first miscounted hull triangles, then exposed a revocation
  mapped to `texture.occluder`. Pinned and editable projections agree,
  a revoked grid reports `asset.rights`, and exceeding the blocker cap
  refuses the edit. Local receipts are `domains12b`, `tex-regression-d4`,
  `coreproof2`, `paintVis3`, `coreproof3` and `run-index.jsonl`.
  No editor, display, device or release qualification from these tests.

  ```sh
  # After sh tools/build.sh dev with ICHOR_BIN_DIR set to that build
  blood test integration/{mesh,terrain,texture,cinema}_tests.blood --engine native --timeout 600
  blood test engine/author/ engine/catalog/ engine/content/ engine/cinema/ engine/terrain/ engine/texture/ engine/physics/ engine/render/ engine/delivery/terrain_tests.blood engine/gamecode/terrain*_tests.blood engine/sprite/ engine/mesh/ engine/live/terrain_tests.blood editor/music_tests.blood editor/music_layers_tests.blood --engine native --timeout 600
  ```
- **TEXTURE-001, TERRAIN-001**. At `f4bc5847` the fourteen process
  cases above including `integration/texture_terrain_tests.blood` passed.
  A competing writer made the reviewed plan stale. A fresh plan and
  direct apply through the ridge both failed. Apply still failed after
  a hard restart. Moving it behind restored five texels at revision nine.
  The first run lacked dev tools, so the two injected interruptions
  errored at launch (12/14). For `domains-E2` the server was built
  from `16084a24`, the other four tools from `523379b9`. This mixed
  run checks the ridge interaction. The offline rights case above uses
  the later error mapping. Repeat with one clean dev build.
- **AUTHOR-001/002**. With the same mixed tools, 43/43 process checks
  passed on `985adfa4` across author, mesh, Point, IPC, sprite, terrain,
  texture and cinema. At `d4c7967c` the [closed copy](../integration/author_recovery_tests.blood)
  restored two 640 KiB blocks, an older inverse, transaction lookup and
  exact retry with the original database and blocks moved offline. Undo
  and Redo read the expected bytes. The original kept revision two.
  [Corruption after preparation](../integration/author_export_tests.blood)
  blocked both a fresh export and pending publication. A viewer could
  not repair it. The authorized repair recovered the package hash.
  The [quota case](../engine/author/blocks_tests.blood) held one digest
  twice, checked retention after one cancel and reclamation after both.
  Seven of seven passed in `copy-3` with the private process fixtures.
  With all five tools built cleanly from `f4bc5847`, the same 43 cases
  passed again including the strengthened restore (`core-U-proc`,
  tests at `61c6ba8e`). This excludes later runtime adoption checks.
  Reproduce with a dev build and `ICHOR_BIN_DIR` as above.

  ```sh
  blood test engine/author/blocks_tests.blood integration/author_export_tests.blood integration/author_recovery_tests.blood --engine native --timeout 600
  ```
- **AUTHOR-001/002 · TERRAIN, SPRITE, TEXTURE, CINEMA-001/002**.
  The [typed editing model](../engine/author/domain_model_tests.blood)
  drove two writers through inspect, draft, plan, cancel, competing writes,
  retry, Undo/Redo, grant loss, publication and adoption. Test-only
  `pkg/verify` exhausted 54 states and 263 outgoing transitions per
  domain (depth 8). One shortest prefix per state and an 18-action
  continuation cover the specified inputs. Compare the retained request,
  receipts, event sequence, catalog, scene, source and [consumer values](../engine/author/domain_values_model_tests.blood).
  Negative controls alter draft revision, adopt early or demand the
  wrong product. The original material model stayed at 46 states and
  219 transitions. On `9192b68c` the following run passed 38/38
  (`domain-U2`). The restart action serializes and reopens state in
  process. Check physical recovery and native controls separately.

  ```sh
  blood test engine/author/ engine/terrain/ engine/content/terrain_tests.blood --engine native --show-output
  ```
- **CINEMA-001/002, E2E-RUN-005, VER-REPLAY-001, TEXTURE-002**.
  At `61c6ba8e`, 181/181 native cases passed across live runs, cinema,
  audio, catalog, delivery, game code and player (`film-U1`). At
  `9192b68c`, `film-P1` passed 23/23 process cases against the
  [mixed dev tools](#linux-dev-continuation) used for `domains-E2`.
  [Adopt at 240](../integration/cinema_adoption_tests.blood) changed
  the next B/C cut to 450, kept the active cut at 438 and replayed
  891 ticks. A second run, no-op retry, changed request and rights
  withdrawal checked isolation. [Installed play](../integration/cinema_runtime_tests.blood)
  compared game, camera, pixels and dry audio after taking sources
  and export offline. [Hull checks](../integration/texture_export_tests.blood)
  include failed cyan cook, cold fork, mirrored normals, mip and
  revoked companion. Repeat with the matched tools and on device.
  No native window, speaker, GPU or editor comparison here.

  ```sh
  blood test engine/live/ engine/cinema/ engine/audio/ engine/catalog/ engine/delivery/ engine/gamecode/ player/ --engine native --timeout 900
  blood test integration/cinema*_tests.blood integration/texture*_tests.blood integration/terrain_tests.blood integration/sprite*_tests.blood --engine native --timeout 600
  ```
- **TERRAIN-001/002, CONTENT-019**. On `94ebd77c`, 66/66 native
  cases passed for the terrain and content directories and adjacent
  consumers (`pin-native1`). The [read set](../engine/terrain/residency_tests.blood)
  on a 256 × 256 tile grid held 9 → 16 → 9 pages across a seam.
  A distant request with only eight fetches kept the previous pages.
  Nine admitted the change. The old reader retained its heights until
  release. [An earlier product](../engine/content/terrain_tests.blood)
  under `6c0d606d` loaded but could not become a new publication.
  `CONTENT-019` binds the current 30 implementation files and image
  package pin. Review exposed a false warm hit on corrupted bytes
  retaining the original digest. At `9192b68c`, both warm load and
  patch refused those bytes without changing ownership or samples
  (`domain-U2`, 38/38 above). These bounds concern decoded pages over
  a sparse source. Full game, installed-player and render residency,
  I/O stalls and device cost require separate observations.

  ```sh
  blood test engine/terrain/ engine/content/ engine/render/terrain_surface_tests.blood engine/physics/terrain_query_tests.blood engine/live/terrain_tests.blood engine/gamecode/terrain*_tests.blood engine/delivery/terrain_tests.blood engine/author/texture_terrain_tests.blood --engine native --timeout 600
  ```
- **TERRAIN-003, SPRITE-003, TEXTURE-003, CINEMA-003**. At `93cae53c`
  the native editor subset (terrain, sprite including load, texture,
  cinema, authoring, mesh, source, run sound, inspector, workspace view)
  passed 55/55. [Terrain](../editor/terrain_tests.blood) compared the
  35% and 63% passes with service plans, undo and redo. [Sprite](../editor/sprite_tests.blood)
  exercised indexed layers, timing, selection, pointer cancellation,
  conflict and protected resume. [Texture](../editor/texture_tests.blood)
  checked paint events against the mask and recovered a dropped reply.
  [Cinema](../editor/cinema_tests.blood) retained a competing roll draft.
  These use local test dispatch and memory Rune. Direct drag actions
  cannot establish pointer capture over a repaint. Native comparisons
  against 11, 18/S05, 19, 20 and 29 remain open.
- **SES-RETRY-006, AG-EDIT-006**. The timed fixture on `d27f1a01`
  passed 1/1 with the Linux dev tools (server built from `44e5a5ed`).
  Waiting on the live owner for a full hour now catches early exit.
  [Expiry and restart](../integration/README.md#grant-expiry-across-restart)
  still produced one edit and returned the original receipt.
- **SUPPORT-001, SES-ATOMIC-019**. Five tools built from `94ebd77c`
  passed the release boundary scan. The uncached process group in
  `tools/ci/check.py` passed **127/129**. The [store](../integration/storage_tests.blood)
  probe could not lock offline in a read-only package cache. The same
  probe passed with a private writable copy. In [terminal write interruption](../integration/support_tests.blood)
  a separate trace showed the final rename racing the kill after the
  second file check. On `24cae614` the test confirms a stopped child
  before inspecting staging. Twelve consecutive real kills passed, then
  the store and support files passed 5/5 on the same tools (native,
  600 s). A full replacement run remains separate.
- **Tooling reproduction**. At `6f03759d`, Linux syscall traces showed
  ENOSPC on the marker write with a 4 KiB scratch mount and during the
  [queue fixture's tree copy](../integration/docs_driver_tests.blood)
  with 64 MiB. With a 1 GiB mount and one job the same native tooling
  group passed 37/37. This demonstrates a resource failure signature.
  The prior macOS I/O errors lack matching syscall evidence.
- **E2E-CODE-003/004/005, SES-CATALOG-013**. An optimized server at
  `f4bc5847` could activate after the candidate executable disappeared
  while its child was running. [Restart controls](../integration/code_cycle_tests.blood)
  now interrupt the owner under the writer lock, displace the executable
  or trusted directory, and lose the activation reply. Expect no new
  receipt on refusal, one recoverable success after commit and a conflict
  on changed retry. In Scene 2 a mismatched registration left the old
  module running at tick 2. After repair a stale tick 3 failed without
  advancement. A fresh world started at 0 and moved 0.75 on tick 1.
  At `abf3bb7f` the engine/catalog subset passed 19/19. At `80b8f5cd`
  the four integration files below passed 9/9 with the rebuilt release
  server (`584f8bbb5bba` SHA-256), remaining tools from `94ebd77c` and
  strict LLDB 19.1.7. The [hosted failures](#merged-main-debugging-and-catalog-checks)
  were independently confirmed in both raw test reports. Linux
  `d27f1a01` passed 19/19 catalog, template, restart and debugger tests.
  This covers restart and refusal of state transfer. Mac and hosted
  parity remain open.

  ```sh
  ICHOR_REQUIRE_SOURCE_DEBUG=1 blood test integration/code_cycle_tests.blood integration/gamecode_tests.blood integration/source_debug_tests.blood integration/workflow_trust_tests.blood --engine native --timeout 600 --json
  ```
- **GUI-FOUND-001, GUI-UX-005/006, GUI-LAYOUT-005, CINEMA-003**.
  On `eb0be8d9` the full native editor suite passed 211/211.
  [Role checks](../editor/theme_tests.blood) changed tokens on Assets
  and Mesh, measured the local strip override and preserved a live draft.
  [Toolbar checks](../editor/workspace_toolbar_tests.blood) exercised
  overflow, stale context, scaled caret restoration and two Scene copies.
  On `f4de8440` the [Dawn process](../integration/cinema_editor_tests.blood)
  and [CLI](../integration/cinema_tests.blood) coverage passed 3/3
  with release tools from `94ebd77c`. After another writer moved the
  first cut, explicit replan, Apply, Undo and Redo left Dawn at r6.
  A second service and fresh editor reopened and published the same
  source. The CLI independently read the cut at 192, animation in-point
  18 and Foley start 192137. Sampled 384 × 216 service images changed
  across 191/192 and 437/438. Both reads at 240 matched with no scene
  mutation. These frames do not depict the editor. Compare running
  windows with 29 and listen on a device before native acceptance.

  ```sh
  blood test editor/ --engine native --timeout 900 --json
  blood test integration/cinema_editor_tests.blood integration/cinema_tests.blood --engine native --timeout 2100 --json
  ```
- **TERRAIN-001/002/003**. At `f7e9e122`, `tilesIntegrated` passed
  35/35 native checks in `engine/terrain/`, the terrain tests under
  content, delivery, gamecode, live, physics and render, and
  [Rune terrain](../editor/terrain_tests.blood). The memory pointer
  witness first lost capture on redraw at `932ed1ac`. A stroke now
  survives its own preview and refuses a stale release. Ground probes,
  translated placement, seam traversal and rendering reuse authenticated
  page leases, including after eviction. The placement cap admits
  256 instances of one product and rejects 257. The unique product
  cap admits 4 MiB and rejects the next encodable size. Installed
  process runs have a separate gate. Measure stalls, peak memory and
  visual continuity against 11 on target hardware.
- **GUI-UX-001/004–007, GUI-FOUND-001, TEXTURE-003**. On
  `977f7636`, `headerIntegrated` passed 47/47 native-engine tests.
  After removing a test-loop clone, `headFixSuite` repeated 47/47
  on `bd88984c`.
  [Welcome and header](../editor/welcome_tests.blood) exercised a
  three-activation connection, busy launch rejection, a single Copy
  delivery, refusal after context changed, and disjoint project, workspace
  and command controls at widths 448, 640, 960 and 1440. The paint
  surface lost pointer capture at `62640dda`. The [paint
  test](../editor/texture_tests.blood) now follows the same stroke through
  redraws, including a cancelled stroke. Stills 01–03 and 20 inform
  hierarchy only. Compare real pointer and keyboard use, text entry,
  clipboard, legibility, task timing and assistive technology on device.
- **GUI-UX-008, Linux graphics probe**. At `7055f8c4`,
  `python3 editor/smoke.py <ichord> <ichor> --screenshot <out>` with
  the `94ebd77c` tools reached writer b's initial edit. The nested
  editor test was refused before execution. Locked Rune's
  `linux/shell_linux.c` uses `UI_LINUX_DEP_LIB` from `ui_linux.h` for
  ELF link records. Blood disables that assembly for external packages.
  Stock upstream C and Blood smokes rendered with the pinned wgpu-native
  and isolated software Vulkan. Neither exercised Ichor. Retain external
  package protections and rerun on a compatible approved pin. No editor
  image or final revision comparison. Private logs in `linux-rune`.
- **TERRAIN-001/002, TEXTURE-001**. Clean `sh tools/build.sh dev`
  at `f7e9e122` produced all five tools. `release_files` accepted
  the three production binaries and both positive Debug controls.
  `terrainRelease` ran [terrain](../integration/terrain_tests.blood)
  and [occlusion](../integration/texture_terrain_tests.blood) with
  those tools, 5/5 native. The installed 256 × 256 fixture crossed
  both sides after cold continuation. The smaller fixture exercised
  reversal, interruptions and replay. The server recomputed visibility
  after a hill changed and after reopen. No target frame budget credit.
- **MESH-WORKSPACE-001, MESH-003, AUTHOR-001, TERRAIN-003**.
  At `b7739390`, 58/58 native checks across mesh, authoring, terrain,
  source history, navigation and toolbar. [Memory Rune and CLI](../integration/mesh_editor_tests.blood)
  with `integration/mesh_tests.blood` passed 6/6 using the clean `f7e9e122`
  tools. On mesh-rowboat-v1, switch Scene → Mesh → Scene → Mesh with
  Inspector “Rowbo” and the rail intact. Pick by depth, cancel, drag
  0.04 to 0.08 m, reject an intervening rename and explicitly replan.
  Lose Apply and then the post-receipt inspection. Reconnect, inspect,
  reverse, restart and publish both shared and forked cases. Compare
  the saved source and query all four events since setup.
  Earlier [placement checks](../editor/source_service_tests.blood)
  caught a missing reload after Undo. [Terrain](../editor/terrain_tests.blood)
  stayed on the old asset after a second lost read. History now follows
  the exact placement on both sides and targets the original transaction.
  A changed object, generation, kind or binding blocks reversal before
  review and at submit. Independent source and fixture review complete.
  Native S05, 11 and 18 comparison and platform recovery remain open.
- **AG-DISC-001–004, AG-READ-001–003, AG-EDIT-001–005, SES-CATALOG-013,
  SES-DISC-001, SES-READ-003, SES-REDACT-022, SES-CONFLICT-005,
  SES-UNDO-REF-018, SES-CURSOR-021, SES-EVENT-004, SES-RESUME-007,
  SES-CONVERGE-012**. Snapshot `93edb5bd`, 7/7 process checks with
  `f7e9e122` tools. Run `blood test integration/agent_wire_tests.blood
  integration/agent_edits_tests.blood integration/agent_stream_tests.blood
  --engine native --timeout 600 --json`. Ordinary CLI and framed reads
  agreed on discovery and pinned pages. Reusing a cursor under another
  writer or projection failed. Stale plans, a rollback fault and a wrong
  generation produced no unintended edits or import jobs. Compared
  logical IDs for scene CRUD. Fast and delayed reads agreed on all three
  edit, Undo and Redo events through restart. Restricted events carried
  occurrence information only. A new reference prevented reversal.
  Independent review distinguished these from a changed live catalog,
  trusted partial-history grants, duplicate application in a GUI and
  a simultaneous world, jobs and project reconnect. Those still need
  separate qualification.
- **MESH-WORKSPACE-001, AUTHOR-001**. Snapshot `14c9f12a` with
  `f7e9e122` tools, 3/3 native process cases including
  [two interruptions](../integration/mesh_reopen_tests.blood) and
  [shared and forked editing](../integration/mesh_editor_tests.blood).
  Run both files with `blood test` and `--engine native --timeout 4200`.
  The first child checkpointed both local drafts and terminated itself.
  Required exactly one signal 9 crash. After owner restart a fresh
  editor offered recovery without applying anything. Resume Mesh,
  inspect the authorized rail, keep Inspector pending. Snapshot, source
  and event tail were unchanged. Separately, writer B forked the root
  to Bow rail during a Redo review. No stale Redo, extra event or lost
  Inspector draft. Independent review checked the two process boundaries.
  The [private record](../editor/mesh_reopen_tests.blood) crossed the
  restart as synthetic bytes in a disposable fixture. Repeat with native
  protected storage, interrupted saves and grant changes on macOS.
- **GUI-UX-009, AG-EDIT-006, SPRITE-003**. At `e7128686`, 45/45 native
  checks passed in Point, navigation, speech, recording, client and sprite
  suites. With the `f7e9e122` tool set, 8/8 process tests passed in
  `integration/{point_input,sprite_editor,point}_tests.blood`
  (`--engine native --timeout 2100 --show-output`). Memory Rune used
  the live worker and a separate CLI. [Correction](../integration/point_input_tests.blood)
  checked floor → rail, camera change, same-tick identity and reconciliation
  with a lost response. Project and edit history stayed unchanged.
  [Crab](../integration/sprite_editor_tests.blood) covered competing edits,
  paired publication, cold reads and a separate 16-frame 64×64 load.
  Over 100 reviewed strokes, p95 was 86.9 ms through plan and 106.2 ms
  through commit and reopen. Counted 106,797 serialized request bytes,
  786,432 decoded cel bytes and 28,581,888 B peak editor host RSS. One
  busy Linux host, no device budget verdict. Native 19, dictation, consent,
  accessible input and device playback remain open.
- **AG-DEBUG-001, AG-DIAG-002, SES-OBS-017, SES-DEBUG-011/015,
  SES-ATOMIC-019**. Reproduced accidental rearming at `36480d13`.
  At `fd9c059d`, 35/35 passed in dev server/catalog plus native
  `integration/{authority,live,ipc,diagnostics,agent_edits,author,terrain,texture,sprite}_tests.blood`.
  The development server came from `7e0e3df9` (identical dev code), the
  other four tools from `f7e9e122`. [The process fixture](../integration/authority_tests.blood)
  checks consumption, retry, cancellation, target replacement, same-revision
  stale versus current writes and direct production refusals with controls.
  Expiry and the record limit used [controlled clocks](../dev/server/faults_tests.blood).
  On those binaries `blood test verification/ --engine native --timeout 600
  --show-output` passed 7/7, including both deliberate evidence omissions,
  fixed and four generated CLI histories, paired [bound fault](../docs/getting-started.md#bind-a-precommit-fault)
  and unarmed trials. Finite model 1,781 states, 23,148 edges to depth 6.
  Separately sampled seed 41, 256 accepted histories up to 64 steps.
  This run excludes the planted server and installed-release qualification.

### Live authoring checks

- **TERRAIN-003, TEXTURE-003, GUI-UX-011, SOUND-002/003**. On
  `54d54d36`, native `blood test` of `integration/{terrain,texture,music}_editor_tests.blood`
  plus `integration/{terrain,texture}_tests.blood` passed 11/11 (2,100 s
  per case, memory Rune, real socket owner and CLI from `f7e9e122`).
  The [ridge](../integration/terrain_editor_tests.blood) retained both
  passes across a competing sample and reversal. At 35%, 45 samples
  changed by 10,834 mm in total. The 63% pass took the center to
  980 mm. The [hull](../integration/texture_editor_tests.blood)
  refused a stale Apply, preserved its placement and checked coverage
  spans through publication, installation and play. The [score](../integration/music_editor_tests.blood)
  retained take attribution, refused a late edit and changed only the
  chosen ending. Both offline auditions matched all 36,000 samples
  at tick 60 and replay. Resuming the older voice at tick 61 returned
  35,200 samples before republication and a stale-generation refusal
  afterward. No native 11/20, device listening or assistive technology
  observations.
- **MESH-WORKSPACE-001, MESH-003, SPRITE-003, CINEMA-003,
  GUI-UX-009**. The same build and host dispatch passed 7/7 native
  checks in the following files under `integration/`. These include
  both rail scopes, interrupted drafts with fixture protection, refork,
  lost replies, publication, 100 strokes and a Point correction. This
  verifies memory controls and IPC. Compare S05, 19 and 29 in native
  windows and repeat private recovery against Keychain separately.
  Editor and integration `blood check` and `blood lint` were clean.

  ```sh
  blood test integration/mesh_editor_tests.blood integration/mesh_reopen_tests.blood integration/sprite_editor_tests.blood integration/cinema_editor_tests.blood integration/point_input_tests.blood --engine native --timeout 2100
  ```

### Clean Linux build and fault checks

- **SES-CATALOG-013, E2E-CODE-004, SUPPORT-001, SES-ATOMIC-019**.
  A clean `python3 -B tools/ci/check.py --full` on `cadd7814` with a
  private writable package cache passed 668/668 native and 37/37
  tooling cases. The process group stopped at **138/139** on
  [terminal interruption](../integration/support_tests.blood). With
  one CPU (`taskset -c 1`) on tmpfs the observer missed every staged
  write. This recurred with 1,024 unrelated files. At 4,096 entries
  the backend's existing second profile scan kept staging observable.
  At `7f30a60a` the same test passed 36 times on one CPU
  and 24 across the pool. The 10-attempt bound, timeouts, stopped
  child, unknown record, SIGKILL, restart and cleanup checks stand.
  This still depends on scheduling. On `1f00bd2f` the integrated
  rerun passed 5/5 against the tools built at `0997e822`.

  ```sh
  blood test integration/storage_tests.blood integration/support_tests.blood --engine native --timeout 600
  ```
- **E2E-CODE-004, SES-CONFLICT-005, ECS-MUT-002**. Ran the remaining
  [full lane](../tools/ci/native/main.blood) steps separately on the same clean
  `cadd7814` build. Strict source debug control, LLDB case and agent
  smoke each passed 1/1. The production-manifest pilot passed 7/7
  (1,781 states, 23,148 edges, depth 6) and replayed the original
  and minimized failure. The release scan and lock still matched.
  This does not turn the earlier process failure into a full pass.
- **E2E-PROD-001, EXPORT-002, E2E-CODE-005**. Clean `--package` on `0997e822`
  and [distribution build and verify](../tools/ci/README.md#reproduce-locally)
  passed for the unsigned local Linux CLI. Archive SHA-256
  `bebe6c040114af6d78b8852de2321e4c5d049deb44ea737af4a8cedd5baa6566`.
  Service new/reopen, roguelike, shooter and starter tick 8, package,
  verify, install, play and resume passed outside the checkout.
  The native advisory scan refused Debian. Repeat in Ubuntu 24.04
  x86-64. No hosted, desktop, signing or release credit.
- **E2E-RUN-001, EXE-TIME-001/002, VER-REPLAY-001**.
  [Pacing](../integration/pacing_tests.blood) on `7c5d300d` with the
  `0997e822` Linux tools passed 11/11 native checks in the command
  below. Both authored games matched every tick and event across
  nine single turns, bounded catch-up and owner replay. The 3D
  fixture binds 0 to fire and 37 to idle. Four excess intervals
  dropped no commands. Tied presses survived a failed Step and a
  late input changed no state. Separate VM [frame checks](../engine/input/frame_tests.blood)
  on `f54fd109` passed 5/5 plus 64 generated device and focus
  histories (`--seeds 20261226:64` on SVC-INPUT-001). The VM rejects
  a suite-wide timeout with seeds. The exact named case ran with its
  own budget. No physical input, display pacing or device timing credit.

  ```sh
  blood test integration/pacing_tests.blood engine/input/pacing_tests.blood engine/schedule/clock_tests.blood engine/live/replay_tests.blood --engine native --timeout 2100 --json
  ```
- **GUI-EVENT-014, SES-CONVERGE-012, GUI-FOUND-001, GUI-UX-005/006**.
  On `e13e087f`, `blood test integration/world_editor_tests.blood integration/appearance_tests.blood --engine native --timeout 2100 --json`
  passed 2/2 with the `0997e822` tools. At tick 90, the second editor
  could read and pick the door but could not move it. The owner moved it
  once from x=2 to 8. An older render failed closed, reconnect restored
  matching pixels and one event, and a restricted read cleared the pose.
  Physics and queued input changed only at Step 91. Compare the
  [paused read](matrix.md#design-51) and [separate running inputs](matrix.md#design-ux-075).
  In Scene and Mesh, shared paper and type changes, a local toolbar
  radius, contrast, scale, Focus and reduced motion preserved both
  drafts, IME, mesh picks, authorized plan and play bytes. This checks
  memory geometry, semantic labels and real IPC. The first full editor
  run stopped under memory pressure. The next passed 228/229. In
  **GUI-EVENT-003** a recovered cursor alone issued an unwanted image
  read. On `56832944`, `blood test editor/ --engine native --timeout 900 --json`
  passed 229/229. Rerunning the world fixture alone passed 1/1, including
  a mismatched cursor generation that elicited `cursor.expired` and
  fresh pixels after catch-up. Actual eviction after 257 writes is a
  separate [world test](../engine/live/world_tests.blood). After a lint
  correction to the image reuse guard, `6891565a` repeated 229/229 and
  passed `blood check` and `blood lint` on editor and integration. Native
  presentation, image retirement, spoken feedback and visual comparison
  remain open.
- **SES-VERIFY-016, CONTENT-001, VER-REPLAY-003, VER-OBS-002, VER-ART-001,
  VER-VIS-001**. On `ac0a4d81` with `0997e822` development tools,
  [launcher](../integration/launcher_tests.blood) and [installed scene](../integration/export_scene_tests.blood)
  ran with [control](../integration/authority_tests.blood) and [capture](../integration/jobs_tests.blood).
  `blood test integration/authority_tests.blood integration/jobs_tests.blood integration/launcher_tests.blood integration/export_scene_tests.blood --engine native --timeout 600 --json`
  passed 11/11. On untrusted reopen, discovery excluded authored runs. A trusted
  owner saw the correct contract and build pins. The package manifest,
  content file, recipe and pixel hash identified `paint` and excluded the
  unselected `alternate` with identical source bytes. Launcher and installed
  scene also passed 2/2 on `090e5f9f` with the `de886b5a` tools.
  The production service rejected pause, override, queued input and Step
  without changing the world or project.
  On the disposable service a failed Step retained its private attempt,
  committed no event, and delivered the input once on a fresh Step.
  Observation 33 expired the 32-item page, the event cursor still
  resumed, and the next read after resnapshot returned one change.
  Component hashes, JSONL, exact camera and history metadata, PPM and
  WAV matched the retained run. The test leaves device playback and
  comparison across different presentation profiles open.
- **GUI-CMD-002, GUI-UX-002, GUI-EVENT-006/009, SES-DISC-001,
  SES-READ-003, SES-CATALOG-013, SES-REDACT-022, EXPORT-001–006**.
  On `09f166eb`, `blood test editor/inspector_tests.blood editor/package_project_tests.blood editor/discovery_tests.blood editor/rpc_tests.blood editor/client_tests.blood editor/shortcuts_tests.blood editor/navigation_tests.blood --engine native --timeout 900 --json`
  passed 37/37. With the `0997e822` development tools,
  `blood test integration/inspector_editor_tests.blood integration/export_editor_tests.blood integration/discovery_editor_tests.blood --engine native --timeout 2100 --json`
  passed 3/3. The [Inspector](../integration/inspector_editor_tests.blood)
  kept both competing values. The observer saw one Apply, its Undo and
  Redo, and 13 attributed events from r1 to r14 including peer changes.
  A withheld reply, expired choices and Use saved added no retries.
  [Discovery](../integration/discovery_editor_tests.blood) exposed the
  scoped schema before confirmation. Removing the grant at submit
  cleared private fields. Reconnecting with another grant showed the
  same r2 snapshot as the CLI. The [export](../integration/export_editor_tests.blood)
  compared staged and published bytes after dependency removal. An edit
  between prepare and publish left the r1 package intact and disabled
  hash transfer for the failed job. CLI repetitions changed presentation
  settings without changing package bytes or modes. A later rights denial
  produced no third package. Rune memory scenes and real processes only.
  Check the native clipboard, file manager, visual and keyboard routes
  and filesystem crash boundaries separately.
- **PHYS-CAP-001, VER-RUN-003, E2E-UI-003**. At `56c0f9ee` with
  `de886b5a` development tools, the following native run passed 17/17.
  [2D and 3D builds](../integration/physics_capability_tests.blood)
  rejected an unknown adapter with the same fields over the CLI and
  direct RPC. The build panel distinguished a bad adapter from a zero
  fixed rate. The human command withheld a private path and built after
  correction. The play service refused rollback at tick zero in both
  example games. The supported control reached tick 16.
  [Capture](../integration/capture_editor_tests.blood) matched the
  original room-v1 camera, r0 and tick 16 PPM after a CLI edit to r1.
  An unauthorized read and an expired artifact both failed. After
  removing two unused effects and two copies, `4472261f` repeated the
  capture and monitor subset (4/4). This compares memory controls,
  service observations and verified image bytes. Native upload and
  visual comparison remain open.

  ```sh
  blood test editor/job_capture_tests.blood editor/monitor_tests.blood integration/capture_editor_tests.blood editor/physics_issue_tests.blood engine/gamecode/queries_tests.blood engine/gamecode/dynamics_tests.blood cmd/launcher/build_tests.blood integration/physics_editor_tests.blood integration/physics_capability_tests.blood --engine native --timeout 2100 --json
  ```
- **SOUND-005, SES-PREVIEW-023, GUI-UX-008**. On `6a9d4c12` with
  `de886b5a` dev binaries, the combined native run passed 13/13.
  [Wood B](../editor/sound_host_tests.blood) kept a private −54 dB
  drag beside the saved −2 dB with Follow off and on. Stale submission
  failed. A held r12 artifact response did not start playback after
  r13. Stop cancelled listening during the final verification read.
  The CLI read the resolved trim at r14. The recook yielded 240 samples
  at 7943. Reopening matched the same source and product hash. The
  service rendered synchronously before the delivery delay. Check
  subscription expiry, device sound and native focus separately.
  [Graphics](../integration/graphics_tests.blood) checked keyboard and
  pointer search, stale preference r1, cancellation at r2 and explicit
  Balanced at r3. The CLI saw the change on the same profile only.
  The draft, layout bytes, project, history and shipping recipe stayed
  fixed. A separate session covered Fast Preview, restart, a one-off
  CPU Final and return to the saved settings. These Rune memory cases
  do not measure device rendering or gameplay tier parity.

  ```sh
  blood test editor/graphics_command_tests.blood editor/creator_tests.blood editor/music_layers_tests.blood editor/music_tests.blood engine/presets/model_tests.blood integration/graphics_tests.blood integration/sound_editor_tests.blood --engine native --timeout 2100 --json
  ```
- **QUAL-04/09, RENDER-HEADLESS-001, E2E-RUN-001, E2E-PROD-001,
  EXPORT-004**. On `693a3b2f` with `de886b5a` dev binaries, 15/15 passed.
  [Installed inputs](../integration/player_memory_tests.blood) delete
  the builder before installing. Rune memory keys and the real worker
  reached the starter wall and finish, carried the Vault key to floor
  two and resolved the saved Ridge shot as hit, damage and victory.
  Both games resumed with a changed executable and v2 HUD. Stale saves
  lost no progress. This covers software pixels and ticks. Physical
  input, presentation, Finder and signed distribution remain open.
  On `e37608b8`, 3/3 install and update checks passed again. After
  [stopping the child](../integration/install_interrupt_tests.blood)
  with B staged under the activation lock, killing it left A and its
  save intact. In a separate attempt with stdout disconnected, a new
  process observed B and the migrated save before reading exit status
  or retrying. Retry preserved selector bytes. Rollback restored A
  and reinstall recovered B's spent key. Repeat per filesystem.

  ```sh
  blood test player/ integration/player_memory_tests.blood integration/export_release_tests.blood engine/delivery/install_tests.blood engine/delivery/update_tests.blood --engine native --timeout 2100 --json
  blood test engine/delivery/install_tests.blood engine/delivery/update_tests.blood integration/export_release_tests.blood --engine native --timeout 900 --json
  ```
- **E2E-CODE-001/002, GUI-UX-010, VER-RUN-004, E2E-RUN-006**.
  On `2733c52a` with `de886b5a` binaries, 11/11 passed. The
  [build panel](../integration/build_editor_tests.blood) originally
  lost the compiler diagnostic. It now shows `blood.unbound_name`
  at line four without echoing the source. The old game and catalog
  survived the failed build. A repaired build changed movement only
  after reviewed restart. A coupled code and content change needs its
  own activation evidence.
  [Doorway](../integration/trial_editor_tests.blood) checked admission
  with four busy pairs and eight shared inputs including pickup, save
  and load. Discard left no transaction. Acceptance committed only the
  transform. [Template](../integration/game_trial_editor_tests.blood)
  exercised interaction and Lamp placement. An earlier 1,440-wide
  trial exceeded its bounds. Both sizes now fit the checked commands.
  [Vault and Ridge](../integration/recording_editor_tests.blood) matched
  software pixels after rewind and reproduced the recorded events at
  ticks 3 and 2 after reopening. Another writer could not read them.
  This exercises Rune memory with a live service and ordinary CLI.
  Native focus and presentation remain open.

  ```sh
  blood test editor/build_issue_tests.blood editor/trial_tests.blood integration/build_editor_tests.blood integration/recording_editor_tests.blood integration/recordings_tests.blood integration/trial_editor_tests.blood integration/game_trial_editor_tests.blood --engine native --timeout 2100 --json
  ```
- **E2E-RUN-006, GUI-UX-010**. After review, the paired trial and
  recording cases passed 5/5 on `82d19766` with the same tools.
  The [Activity case](../integration/trial_editor_tests.blood) cancelled
  each review before reversing and redoing the accepted doorway edit.
  Both reopened recordings now check the new owner's live world before
  and after CLI and Rune replay. [Owner loss](../integration/replay_reconnect_tests.blood)
  passed 1/1 on `4628f718`. The open editor required confirmation and
  a fresh snapshot. Removing its grant cleared replay access. After
  another restart the authorized CLI recovered the same archive.
  These checks do not exercise the native focus ring or OS recovery.

  ```sh
  blood test integration/game_trial_editor_tests.blood integration/recording_editor_tests.blood integration/trial_editor_tests.blood --engine native --timeout 2100 --json
  blood test integration/replay_reconnect_tests.blood --engine native --timeout 2100 --json
  ```
- **GUI-UX-005/006, GUI-LAYOUT-013/014, E2E-UI-004**.
  Review found that completing a newer job hid another job's progress
  in Focus. [The failing case](../editor/activity_tests.blood) on
  `b728770f` now checks each job's latest status before and after that
  older job finishes. On `899dccae` against `de886b5a`, 91/91 passed.
  [Thirty keyboard runs](../integration/navigation_editor_tests.blood)
  alternated position and name drafts, reviewed and cancelled. The
  project and queued job stayed unchanged. [Sixteen combinations](../editor/quiet_host_tests.blood)
  retained pending, error, progress and focus semantics before the editor
  received a queued reply. In [two memory windows](../integration/surface_editor_tests.blood)
  a peer moved Mira from X 50 to 54. The draft selection, both pane
  geometries and saved profile bytes survived. Obsolete pointer events
  could not consume another pane's drag.
  Repeat on native screens for Close, monitor loss, IME, VoiceOver,
  fullscreen and presentation.

  ```sh
  blood test editor/activity_tests.blood editor/graphics_command_tests.blood editor/trial_tests.blood editor/build_issue_tests.blood editor/run_recordings_tests.blood editor/surface_tests.blood editor/viewport_tests.blood editor/point_tests.blood editor/zoom_tests.blood editor/layout_display_tests.blood editor/layout_tree_tests.blood editor/workspace_view_tests.blood editor/inspector_tests.blood editor/shortcuts_tests.blood editor/main_tests.blood editor/navigation_tests.blood editor/workspace_toolbar_tests.blood editor/welcome_tests.blood integration/navigation_editor_tests.blood integration/surface_editor_tests.blood --engine native --timeout 2100 --json
  ```

- **GUI-UX-001/003/004/007, E2E-UI-001, SES-DISC-001**. On `6119dc2d`,
  identical editor, service and integration sources to `16af2574`,
  the following passed 36/36, 2/2 and 2/2 with the `de886b5a` dev pair.
  [Welcome](../editor/connect_host_tests.blood) reached Harbor Lab / quay
  in three activations for 30/30 fresh Rune profiles with one live owner.
  [Status trials](../editor/status_witness_tests.blood) showed a legal
  next action in 30/30 runs each for stale draft, lost receipt reply,
  denied capture read and expired history. Those injections use memory
  state. The separate [service check](../integration/capture_editor_tests.blood)
  retained the original stale recording after a real CLI edit.
  [Search](../editor/discovery_host_tests.blood) selected the right tool
  and exposed effect and access before invocation. All six groups
  (`get`, `edit`, `send` × 1440×900 pointer or 960×560 enlarged keyboard,
  30 runs each) met p95 ≤2s for three or four scripted characters after
  focus. This excludes platform IME, human typing and native presentation.
  [Brief delivery](../editor/brief_host_tests.blood) consumed the reviewed
  payload once. A peer change prevented copying the obsolete selection
  and reset opt-ins. Native picker, clipboard and accessibility remain open.

  ```sh
  blood test editor/activity_tests.blood editor/brief_tests.blood editor/welcome_tests.blood editor/job_capture_tests.blood editor/status_witness_tests.blood editor/main_tests.blood editor/navigation_tests.blood editor/client_tests.blood --engine native --timeout 600 --json
  blood test integration/brief_editor_tests.blood integration/discovery_editor_tests.blood --engine native --timeout 2100 --json
  blood test integration/capture_editor_tests.blood integration/connect_editor_tests.blood --engine native --timeout 2100 --json
  ```

- **GUI-UX-002, GUI-EVENT-010, SES-CONFLICT-005**. On `f1cabb8a`
  the two groups below passed 57/57 and 2/2 against the `de886b5a`
  dev tools. A hidden or clipped Inspector used to suppress Activity
  even when the comparison was absent. At 960×560 with enlarged text
  the first resized Rune frame now uses the current bounds. The
  [30 mixed-input rounds](../editor/review_host_tests.blood) used fresh
  memory clients on one disposable owner. CLI and direct RPC supplied
  15 visible peer changes each. All 30 offscreen resets came from the CLI.
  A stale plan never committed. Each explicit rebase showed the target,
  revision and X 8 → 5 diff and the resulting revision. Recovery before
  these rounds also refused stale Apply. Reviewed Undo and Redo returned
  X 8 → 2 → 8. An independent writer checked all 93 post-setup events
  through r94, including writer and reversal targets. The adjacent
  [Inspector case](../integration/inspector_editor_tests.blood) covered
  uncertain Apply. Verify native focus, actual overlap, screen readers,
  Keychain restart and visual differences separately.

  ```sh
  blood test editor/activity_tests.blood editor/status_witness_tests.blood editor/main_tests.blood editor/inspector_tests.blood editor/navigation_tests.blood editor/client_tests.blood editor/recovery_tests.blood editor/projection_tests.blood editor/viewport_tests.blood --engine native --timeout 900 --json
  blood test integration/review_editor_tests.blood integration/inspector_editor_tests.blood --engine native --timeout 2100 --json
  ```

- **CINEMA-002/003**. `2bead486` passed 42/42 on the group below.
  Two players with identical public pins reject one another's frames
  and cancellations. A rejected tick no longer consumes a pending
  withdrawal. The service owns first product identity. The private
  panel cross-checks subsequent image, Listen and Measure replies
  for that publication and ignores a canceled renewal. Wrong nonempty
  hashes failed twice on `c0478c03`, late renewal once on `95bb78c2`.
  [120 Dawn placements](../engine/cinema/seek_tests.blood) compare
  100 alternating seeks at ticks 191 and 71,640 with linear frames and
  all 800 dry samples per destination. The provisional warm seek p95
  was 76,593 ns against 1 ms, max 336,898 ns, peak index 182,000 B
  and peak queue 2. On `a8db837b` seek 61 took 20,647,890 ns, missing
  the zero-over-1/60 s target once. Cause unresolved. These measure
  software seek after binding. Recheck scheduling, service, rendering,
  device sync and hardware separately.

  ```sh
  blood test engine/cinema/ engine/delivery/cinema_tests.blood engine/render/cinema_tests.blood editor/cinema_tests.blood editor/cinema_service_tests.blood editor/cinema_input_tests.blood --engine native --timeout 2100 --json --show-output
  ```

- **E2E-CODE-001/002, SES-CATALOG-013, CONTENT-019, EXPORT-003**.
  At `97e839e8` 53/53 native cases passed. On `9159b15f` with
  `sh tools/build.sh release` from `44ddf077` the six process cases and
  two extra precommit interruptions passed. CLI and socket clients
  [reconciled a lost source adoption](../integration/activation_parity_tests.blood)
  across another disk edit. [Signal Ridge](../integration/paired_activation_tests.blood)
  rejected circular, stale, failed-cook and mixed collision pairs.
  `4eb77db4` had allowed a fresh launch after a collision field changed.
  Both transports now refuse that launch and retain the pinned run.
  Killing the owner during registration left the prior database and
  journal intact with the candidate pending. After database publication
  recovery requires the matching journal, root and database.
  In one closed project lineage the empty and populated cache exports
  matched byte for byte (package SHA-256
  `684df10eb643f0e98a6ead066d564b72a8f83b9d5be1765ae1e36f92ac2b4bd3`).
  Both installed copies reached tick 2. Warm preparation reused ridge
  and scene-main. Compiler objects were present, internal hits unknown.
  Recheck integrated pins, native editor and target installations.

  ```sh
  blood test engine/content/collision_tests.blood engine/content/catalog_tests.blood engine/content/terrain_tests.blood engine/live/terrain_tests.blood engine/delivery/terrain_tests.blood engine/gamecode/project_tests.blood engine/gamecode/module_tests.blood engine/gamecode/terrain_binding_tests.blood engine/catalog/verification_tests.blood engine/catalog/protocol_tests.blood engine/jobs/dispatch_tests.blood --engine native --timeout 2100 --json
  blood test integration/activation_parity_tests.blood integration/paired_activation_tests.blood --engine native --timeout 2100 --show-output --json
  ```

- **MESH-001/003, AUTHOR-001**. The [split rails](../integration/README.md#mesh-at-the-source-limit)
  exceed 4 MiB with explicit defaults. `497a4a59` passed 72/72 including
  obstruction, 1,365-box refusal and 1,364-box success at 816×528.
  No limit increased. On `88bd8347` both release cases passed.
  For 20 fitting drags, nearest-rank p95 pick, CPU preview and Cancel
  were 0.005, 77.32 and 1.04 ms against provisional 16, 150 and 16 ms.
  Peak RSS was 262,369,280 B against 1 GiB. Retain misses too. Earlier
  release `6a4d81de` measured 241 ms preview, integrated dev 608 ms.
  With `a5b27b54` tools the two near-limit and five mesh process cases
  passed including a real reopen, receipt replay, Undo and Redo.
  On 20 copies planning missed 2 s p95 twice (2.51 s with `61488c78`
  tools, 3.68 s with `a5b27b54`). Apply met 5 s p95 at 2.15 and 4.42 s,
  with a 5.18 s maximum in the latter. Shared CPU load varied.
  Recheck on a quiet host. No display or native pointer result.

  ```sh
  blood test engine/author/blocks_tests.blood engine/catalog/ engine/mesh/ editor/mesh_limit_tests.blood editor/mesh_tests.blood --engine native --timeout 600 --show-output --json
  blood test integration/mesh_tests.blood --engine native --timeout 2100 --json
  ```

- **GUI-FOUND-001, SPRITE-003, CINEMA-003**. Reviewed [19 and 29](../docs/design/README.md)
  against the [in-memory submissions](../editor/authoring_colors_tests.blood).
  Dense lanes now reach the 100th clip and cut. Check 239/240/241, narrow
  cues, zoom, the playhead keyline, clipped sprite edges, refused moves,
  high contrast, selection and palette limits without recoloring source
  pixels. Two theme cases at `227f1092` still used a removed mesh field.
  With accessor calls at `a7e8a146`, 25/25, check and lint passed.
  Inspect timing bars versus thumbnails, track waveforms, focus and
  legibility on the actual native surfaces before crediting visual parity.

  ```sh
  blood test editor/authoring_colors_tests.blood editor/theme_tests.blood editor/sprite_tests.blood editor/cinema_input_tests.blood --engine native --timeout 600 --json
  ```

- **TEXTURE-001–003, CONTENT-019**. On `7cb78fe7`, one
  [Rune load case](../editor/texture_load_tests.blood) passed. Memory input,
  fake image slots and both CPU previews used a 2048² hull and 100 strokes
  of 256 points. Point 257 rejected the entire stroke. For 25,600 samples
  p95 was 7.82 ms against provisional 16.67 ms. This hides a 3.90 s worst
  sample. Press, release to queue and release through both views cost
  2.10, 1.34 and 2.81 s p95. Keep this responsiveness defect open.
  Span capacity was 2,460,800 B against 4 MiB. Estimated peak mask work
  including reserve was 36,015,232 B against 64 MiB. Process peak RSS was
  214,818,816 B painting and 526,512,128 B including publication. CPU cook
  took 1.70 s, encoding 2.97 s. Separately, staging took 3.88 s and clean
  preparation 0.30 s. Corruption blocked staging. Retry reproduced six
  independently pinned map digests. The combined `bd2fcb4f` run after
  brush lint and importer repinning passed 39/39. Repeat through 100
  service commits and real display capture before claiming latency there.

  ```sh
  ICHOR_TEXTURE_LOAD=1 blood test editor/texture_load_tests.blood --engine native --timeout 2100 --show-output
  blood test engine/texture/ engine/author/texture_tests.blood engine/author/texture_terrain_tests.blood engine/author/domain_model_tests.blood editor/texture_tests.blood editor/texture_load_tests.blood engine/content/catalog_tests.blood --engine native --timeout 2100 --json --show-output
  ```

- **AUTHOR-001/002, MESH-003, MESH-WORKSPACE-001**. With
  [one encoding per proposed source](../engine/author/transaction.blood),
  `897ebae7` passed 101/101 authoring checks including matching
  [plan, receipt and product](../engine/author/plan_identity_tests.blood)
  and rejection of another profile. A clean dev build passed.
  On `449b1559` with those tools both near-limit mesh cases passed.
  Over 20 fresh copies, planning took 1.917 s p95 (3.148 s maximum)
  and Apply 1.912 s (2.412 s maximum). Both provisional p95 limits
  held on this run. CPU contention varied across runs. The real
  process group passed 33/33 including same-revision writers.
  The first full editor suite passed 273 with three refusals.
  Two theme checks and the fork Redo case read the removed mesh field.
  After switching only these callers to the accessor at `14dd131f`,
  editor passed 276/276 and player 9/9. No Mac or GUI qualification.

  ```sh
  blood test engine/author/ engine/mesh/ engine/sprite/ engine/terrain/ engine/texture/ engine/cinema/ --engine native --timeout 600 --json
  sh tools/build.sh dev
  blood test integration/mesh_limit_tests.blood --engine native --timeout 600 --show-output
  blood test integration/author*.blood integration/mesh_tests.blood integration/point_tests.blood integration/ipc_tests.blood --engine native --timeout 600 --json
  blood test editor/ --engine native --timeout 900 --json
  blood test player/ --engine native --timeout 900 --json
  ```

- **GUI-UX-008, E2E-UI-003**. At `d910d946` with `a5b27b54` tools the
  [IPC case](../integration/capture_editor_tests.blood) passed 1/1.
  The [memory editor](../editor/job_capture_tests.blood) uses command
  search at 1600×1280 to switch through Quiet Canvas, Split Lens and
  Orbit / Timeline. It checks the same toolbar bounds and exact
  accessible heading by node ID as focus changes, then reopens the job
  monitor each time. No freshness action or historical image is
  offered before catch-up. The CLI and editor agree on the stale r0
  job, its bytes, r1 scene and transaction, and unchanged graphics.
  The replaced panel's upload never appears in the new panel. Check
  real uploads and [S03](matrix.md#design-s03) on native windows.

  ```sh
  blood test integration/capture_editor_tests.blood --engine native --timeout 2100 --json
  ```

- **RENDER-AA-001, RENDER-COORD-001, RENDER-GRAPH-001**. Two of three
  [moving-view cases](../engine/render/temporal_change_tests.blood)
  failed on `1954e81a`. One reused temporal input from a replaced
  shadow pass, another crossed a camera coordinate change. At
  `0d9171ce`, `blood test engine/render/ --engine native --timeout 600 --json`
  passed 49/49. The first image after a producer swap matches a cold
  frame. A refused reversed-depth graph leaves no pending fence.
  Sprite and post replacements preserve history. Check capture pins
  against jitter, coordinates, depth, motion and explicit breaks while
  a second view continues uninterrupted. These are CPU results only.

- **E2E-ASSET-002, CONTENT-018, MESH-002, SVC-ANIM-001**.
  Two shared and forked rail launches using `897ebae7` tools exposed
  a stale read. Rendering refused revoked content but `content.resolve`
  still returned the mesh. Checking the requested source alone left
  both [dependency cases](../engine/content/resolve_rights_tests.blood)
  failing at `3060f28c`. After checking the pinned dependency set,
  `ce61de4d` passed 50/50 content tests plus check and lint. At
  `0f6b9b32` 115/115 passed together. Fresh reads and refreshes
  fail with `asset.rights` across old and current pins. Verify
  [eviction](../engine/content/catalog_tests.blood), unchanged held
  values and sibling reads separately. Retest the installed rails with
  rebuilt binaries. An independent offline package has no live callback.

  ```sh
  blood test engine/content/ engine/mesh/ engine/render/ --engine native --timeout 600 --json
  ```

- **GUI-LAYOUT-005, GUI-UX-005**. Compare [UI-095 and UX-062](../docs/design/catalog-panes.md)
  against the [header case](../editor/pane_reveal_tests.blood). Keep
  editor names visible as directed by the [owner](../docs/architecture/tooling/canvas-experience.md).
  The secondary caption recedes. UI-096 has no distinct reference.
  The passive affordance failed at `b284811f`. At `49c1ab7c` the
  memory driver omitted the runner’s focus invalidation. With that
  step and a direct click without prior hover, `111a9124` passed
  15/15 plus check and lint. At 1440×720 and enlarged 448×720,
  pointer and keyboard reached the same button without changing bounds,
  active pane or project. Escape restored focus. Require real display
  and VoiceOver checks before crediting desktop behavior.

  ```sh
  blood test editor/pane_reveal_tests.blood editor/workspace_view_tests.blood editor/workspace_toolbar_tests.blood editor/zoom_tests.blood editor/appearance_host_tests.blood --engine native --timeout 600 --json
  ```
- **MESH-001/002/003, CONTENT-018**. The [two rail launches](../integration/mesh_runtime_tests.blood)
  that exposed the stale read above now pass. At `de722642`, check
  and lint passed and the [cold mesh decoder](../engine/mesh/publication_tests.blood)
  passed 3/3 including tangent axes and handedness. With rebuilt
  `14cfa4f9` tools, 9/9 process cases passed. Compare the two live
  placements, retained run and installed save through failure, update,
  withdrawal and restart. A shared edit raises both rails. A fork raises
  one. CLI and socket checks include the denied dependent read. The
  independent installed launches compare CPU pixels and game state.
  On 20 new near-limit copies plan and Apply p95 were 1.981 and
  1.818 s, maxima 2.322 and 3.468 s. Keep the previous timing misses
  and repeat on the declared host. No native viewport or pointer claim.

  ```sh
  sh tools/build.sh dev
  export ICHOR_BIN_DIR="$PWD/build"
  blood test engine/mesh/publication_tests.blood --engine native --timeout 600 --json
  blood test integration/mesh_runtime_tests.blood integration/mesh_tests.blood integration/mesh_limit_tests.blood --engine native --timeout 2100 --json --show-output
  ```
- **ECS-SCHED-002, EXE-SCHED-004, EXE-PLUGIN-003**. At `cc3e57cc`
  25/25 native scheduler tests passed, including [disjoint writers
  and a rejected initializer](../engine/schedule/ownership_tests.blood).
  Check the opaque exclusion edges, pool rendezvous and serial result,
  then reverse cleanup, dispatch and reuse in the static trusted host.
  VM planning passed 3/3. At `a1509663` both scheduler
  counts repeated and check and lint passed. On seeds 20261227:64, animation graph,
  ECS history, audio replay and input frames each ran 64 cases on
  both engines. Playback's independent movement count ran 64 natively.
  The VM refused playback for host effects and ran zero cases.
  These are fixture checks, with no cross-host timing or device claim.

  ```sh
  blood test engine/schedule/ --engine native --timeout 600 --json
  blood test engine/schedule/plan_tests.blood --engine vm --json
  for engine in native vm
  do
    blood test engine/animation/graph_tests.blood -k "catch-up matches analytic" --engine "$engine" --seeds 20261227:64 --json
    blood test engine/ecs/history_tests.blood -k "seeded live histories" --engine "$engine" --seeds 20261227:64 --json
    blood test engine/audio/replay_tests.blood -k "varied callback sizes" --engine "$engine" --seeds 20261227:64 --json
    blood test engine/input/frame_tests.blood -k "generated device and focus histories" --engine "$engine" --seeds 20261227:64 --json
    blood test engine/playback/game_tests.blood -k "independent movement count" --engine "$engine" --seeds 20261227:64 --json
  done
  ```
- **GUI-LAYOUT-012/013, GUI-EVENT-006/008, GUI-UX-011, SOUND-005**.
  [Score checkpoints](../editor/draft_music_tests.blood) now reconstruct
  notes and numeric mix changes over a matching authorized cue with
  existing recordings. The checkpoint excludes recordings, rights,
  take reviews and structural changes. The original dirty-score fixture
  on `6a41fb22` lost the edit. The extended tests passed 35/35 on
  `b46f216c`. Separately, removing read access before [queued actions](../editor/draft_revoke_tests.blood)
  left a version available after Resume (`034f8068`), left both drafts
  after Keep (`9159c449`) and switched to the lobby despite losing read
  access to a parked cue (`3101ea8b`). On `a977f9ed` all 38 native
  cases passed, plus check and lint. A fresh authorized model sees
  only the Inspector draft after Keep or switch cancellation. No pending
  submission. This uses the fixture store. Require process loss, real
  Keychain, device output and window checks separately.

  ```sh
  blood test editor/draft_revoke_tests.blood editor/draft_music_tests.blood editor/draft_tests.blood editor/exit_tests.blood editor/music_tests.blood editor/music_layers_tests.blood editor/music_take_tests.blood --engine native --timeout 2100 --json
  ```
- **E2E-CODE-001/002, MESH-WORKSPACE-001, MESH-003, E2E-UI-003**.
  Linux x86-64, Blood 0.0.23, verdict cache off. Use dev tools built
  at `14cfa4f9` with the ordinary service and CLI. At `18513534`
  [paired candidate checks](../editor/build_pair_tests.blood) and
  neighbors passed 27/27. Both [ordinary](../integration/build_editor_tests.blood)
  and [Signal Ridge](../integration/paired_editor_tests.blood)
  restart cases passed (2/2) in the memory frontend. After reimport
  and lost build and restart replies, Rune, CLI and socket agreed on
  one new revision, active collision product, catalog and movement.
  Retain the executable and generation together on refusal.
  Earlier runs with these tools passed 3/3 for [two drafts, process
  loss and competing refork](../integration/mesh_reopen_tests.blood)
  at `de722642`, 1/1 for [a stale recording](../integration/capture_editor_tests.blood)
  at `47c1d626` and 6/6 activation cases at `90a18f9f`.
  Check gestures and screenshots in a real window separately.

  ```sh
  blood test editor/build_pair_tests.blood editor/build_issue_tests.blood editor/client_tests.blood editor/authored_tests.blood editor/authored_clock_tests.blood editor/run_sound_tests.blood editor/run_recordings_tests.blood editor/package_project_tests.blood editor/physics_issue_tests.blood --engine native --timeout 2100 --json
  blood test integration/paired_editor_tests.blood integration/build_editor_tests.blood --engine native --timeout 2100 --show-output --json
  blood test integration/mesh_editor_tests.blood integration/mesh_reopen_tests.blood --engine native --timeout 2100 --json
  blood test integration/capture_editor_tests.blood --engine native --timeout 2100 --json
  blood test integration/activation_parity_tests.blood integration/paired_activation_tests.blood --engine native --timeout 2100 --show-output --json
  ```
- **CONTENT-019, E2E-CODE-002, EXPORT-003**. At `31f1d148` the
  [older collision pair](../engine/content/collision_tests.blood) failed
  (4/5). Read an issued pair against its own recognized recipe. Reject
  an unknown importer, mismatched key and old implementation on a new
  publication. On `772b68ae` 56/56 content and binding checks and
  7/7 activation cases passed with `8f3791dc` dev tools.
  [Earlier producer](../integration/README.md#reopen-an-earlier-paired-publication):
  at `4a54c118`, the same-tool control and a separate `14cfa4f9` producer
  (`ba7c239c` pin) with `8f3791dc` reader (`11f6aa08` pin) each
  passed 1/1. The reader reopened the original project, verified the
  catalog and ground hit, then matched two ticks of installed play
  with project and source offline. This checks one upgrade path on Linux.

  ```sh
  blood test engine/content/ engine/gamecode/terrain_binding_tests.blood --engine native --timeout 600 --json
  blood test integration/activation_parity_tests.blood integration/paired_activation_tests.blood --engine native --timeout 2100 --show-output --json
  ```
- **TEXTURE-001–003, CONTENT-019**. The [same hull](../editor/texture_load_tests.blood)
  at `4f7bb552` matched command replay, both CPU images and all six
  map digests. The earlier [drag](../engine/texture/drag.blood) prepared
  a full projection at press. Preparation ahead of input reduced press
  p95 from 2,099.62 to 8.95 ms. Move p95 was 2.33 ms. Over 25,600
  samples p95 was 2.39 ms and the maximum was 373.83 ms. Estimated mask
  work with reserve was 51,359,648 B. Release to queue and through both
  previews (25.91 and 26.24 ms p95) still missed 16.67 ms. Preparation
  itself cost 1,731.60 ms p95. These are Linux CPU measurements on the
  worker revision with the earlier importer. Keep the long tail, setup,
  commit, real pointer and GPU checks open.
  With importer `1526e8a8` at `9e0c74b9`, 54/54 native checks, check,
  lint, the five-target dev build and [upgrade](../integration/README.md#reopen-an-earlier-paired-publication)
  from `8f3791dc` passed. The first four-file process run passed
  8/9. The Rune child exited during the shared/forked test.
  [Restricted child diagnostics](../integration/host_driver_tests.blood)
  at `2b5e4ab0` located the failure at the first press, before choosing
  Shared or Fork. Keep the image when declining an idle press. Cancel
  an active gesture on scope loss. At `34c0c3d1` all 10 process-suite
  cases passed, including the diagnostic control and the original nine.

  ```sh
  ICHOR_TEXTURE_LOAD=1 blood test editor/texture_load_tests.blood --engine native --timeout 2100 --show-output
  blood test engine/texture/ engine/author/texture_tests.blood engine/author/texture_terrain_tests.blood engine/author/domain_model_tests.blood editor/texture_tests.blood editor/texture_load_tests.blood engine/content/catalog_tests.blood engine/content/collision_tests.blood engine/gamecode/terrain_binding_tests.blood --engine native --timeout 2100 --json --show-output
  blood test integration/host_driver_tests.blood integration/texture_tests.blood integration/texture_terrain_tests.blood integration/texture_export_tests.blood integration/texture_editor_tests.blood --engine native --timeout 2100 --json
  ```
- **GUI-EVENT-001–004, GUI-EVENT-008**. At `c4184117`, all 35
  selected checks passed with the `9e0c74b9` dev binaries on Linux.
  [World reduction](../editor/streams.blood) checks the entire retained
  page before advancing. An operation may repeat the tick without
  advancing the transaction revision. Running simulation can advance
  observation without any operation. [Expiry tests](../editor/recovery_tests.blood)
  interleave catch-up, authorization loss and replacement under the
  same name in memory. [Owner and peer](../integration/world_editor_tests.blood)
  checked three distinct safe points at tick 90, exact edit and
  Resume/Pause identity, denied observation and the subsequent Step.
  Repeat expiry races across processes and test lifecycle separately.

  ```sh
  blood test editor/monitor_tests.blood editor/world_view_tests.blood editor/recovery_tests.blood editor/activity_tests.blood integration/authority_tests.blood integration/world_editor_tests.blood --engine native --timeout 2100 --json --show-output
  ```
- **GUI-CMD-001–003, GUI-UX-004/009, SES-CATALOG-013**. At
  `93058001`, 59 native editor checks and three process checks
  passed (Linux, `14cfa4f9` dev binaries). On the `p-demo` owner
  catalog `cat-1` v1.0 revision 1, [compare all pages](../editor/command_form_host_tests.blood)
  with ordinary CLI discovery. Pointer and Enter each opened all
  132 operations and nine aliases without submission (282 openings).
  [Peer and owner](../integration/command_form_tests.blood) checked
  selected submissions, stale edits, authorization and receipt scope.
  [Refresh and focus](../editor/command_form_tests.blood) guard against
  a delayed action, reused panel, changed grant or cancelled review.
  Grant changes on the owner and simulated catalog removal are
  separate cases. Native menus, microphone, plugin unload and physical
  interaction still need observations.
  On the combined editor `c617f4e1` and `9e0c74b9` dev binaries,
  67/67 native and 5/5 process-suite checks passed. The latter
  includes the child diagnostic control, catalog forms, discovery,
  Point & Tell and [Signal Ridge](../integration/paired_editor_tests.blood)
  after a change of collision inputs and lost build and restart replies.

  ```sh
  blood test editor/command_form_tests.blood editor/host_tests.blood editor/exit_tests.blood editor/client_tests.blood editor/shortcuts_tests.blood editor/discovery_tests.blood editor/navigation_tests.blood editor/point_tests.blood editor/trial_tests.blood editor/connect_host_tests.blood editor/creator_tests.blood editor/speech_tests.blood editor/surface_tests.blood editor/build_pair_tests.blood editor/build_issue_tests.blood --engine native --timeout 2100 --json --show-output
  blood test integration/host_driver_tests.blood integration/command_form_tests.blood integration/discovery_editor_tests.blood integration/point_input_tests.blood integration/paired_editor_tests.blood --engine native --timeout 2100 --json --show-output
  ```
- **GUI-LAYOUT-013, MESH-WORKSPACE-001, TERRAIN-003, SPRITE-003,
  TEXTURE-003, CINEMA-003, SOUND-005, GUI-UX-011**. With `9e0c74b9` dev binaries,
  [six checkpoint scenarios](../integration/README.md#reopen-private-authoring-work)
  and a peer fork checked Reopen, Later and explicit Resume against a
  restarted service. At `e958b095` the texture child failed at
  `checked_bytes` (6/7). A concurrent Linux OOM kill left the cause
  ambiguous. The repeat at `3af4c085` passed 7/7. Neither run had a
  reliable signal witness. At `67460988`, 9/9 passed including two
  harness checks. Each of the six killed children wrote the intended
  marker immediately before signal 9 and the kernel kill count stayed
  unchanged. The owner never received an automatic draft submission.
  On the merged host `863e98a2`, 54/54 native checks passed and
  the two harness controls and interrupted texture process passed again.
  Fixtures simulate protected storage. A device kill, credentials,
  revocation in the real store and window restoration still need hardware.

  ```sh
  blood test editor/terrain_tests.blood editor/host_tests.blood editor/draft_tests.blood editor/draft_music_tests.blood editor/texture_tests.blood editor/sprite_tests.blood editor/cinema_tests.blood --engine native --timeout 900 --json
  blood test integration/host_driver_tests.blood integration/texture_checkpoint_tests.blood --engine native --timeout 2100 --json --show-output
  ```
- **CONTENT-006**. At `2cc1c5dd` with the `9e0c74b9` tools,
  [fresh owners](../integration/content_clean_tests.blood) and separate
  stores reproduced the same P6, material and scene publication with
  file creation reversed. Compared source records, recipes, resolved
  bytes, dependency pins, environment and the missing-input diagnostic.
  Changing one pixel changed all three keys. One native process test
  passed. This fixes the locale and checks one importer family.
- **QUAL-08, CONTENT-022**. The first [collector](../tools/platform/repro.py)
  run passed its byte controls but registered the jj parent `2df6baae`
  while exercising `a8874ad4` procedures. Excluded from exact revision
  credit. Collection now refuses unmatched procedure files and checks Git objects with replacement refs disabled. A missing
  test module failed the preflight as intended.
  On a clean procedure checkout at `de4b0119` (same engine and
  release tool sources as `9e0c74b9`), the [Linux release fixture](../tools/platform/README.md#linux-release-reproducibility)
  passed fresh 1/1, offline recheck and 17 evidence controls.
  The A stages matched before publication in all five files, modes
  and bytes. Removing paint removed the texture, notice and capability
  without changing the game executable. Changing source and content
  changed the package. Nine installed ticks covered A, B and rollback
  with source offline. The ordinary run without a collector passed
  2/2 including the clean import. No release, platform qualification
  or build provenance inferred.

  ```sh
  blood test integration/content_clean_tests.blood integration/export_release_tests.blood --engine native --timeout 2100 --json --show-output
  ```

- **GUI-EVENT-001–004, GUI-EVENT-008, GUI-EVENT-011, GUI-CMD-003**.
  At `4edba9ee` on Linux x86-64 (Blood 0.0.23, verdict cache off),
  [stream recovery](../editor/lifecycle_tests.blood), [delayed messages](../editor/epoch_host_tests.blood),
  command forms and recovery passed 38/38 native. A catalog change
  first retired too much state. Pending parameters now return only
  after the same authorized descriptor and a fresh snapshot and poll.
  Revocation retires the affected access. No review or result is restored.
  The earlier nested build refusal in the export witness needed an
  owned job ID. Editor check and lint passed.
  The broader editor and integration run passed **161/166** with
  the `9e0c74b9` service binaries. Five [window-host cases](../integration/editor_tests.blood)
  reported native window host unavailable (shared edit, creator, monitor,
  capture, music and texture). This host's header-free Rune path refuses
  window creation even for that offscreen runner. Recheck all five on
  a supported desktop. No visual, Keychain or platform credit.

  ```sh
  export BLOOD_NO_VERDICT_CACHE=1
  blood test editor/command_form_tests.blood editor/epoch_host_tests.blood editor/lifecycle_tests.blood editor/recovery_tests.blood --engine native --timeout 2100 --json --show-output
  ```

## Merged-main debugging and catalog checks

26 December 2026 · Local Mac arm64, macOS 27.3.1, Blood 0.0.23
(`d1b78d0b`), source `f3fc22cb`. Disabled the verdict cache.
The [merged-main run](https://github.com/ricky-yosh/Ichor/actions/runs/51911158994)
on `f02bddec` reported 542/544 native cases on Linux and 625/628 on Mac.
Both hosts returned `debug.unbound` in the two **E2E-CODE-004** cases.
The additional Mac failure at `engine/gamecode/project_tests.blood:128`
checked LLDB output for `game.advance` at line 4. The earlier stale
request deliberately used the wrong generation.

- **Backend**. The [full lane](../tools/ci/README.md) on a clean local
  checkout of `f02bddec` passed 628/628 native cases, including the
  **SES-CATALOG-013** declarations. Reversing the source debug and
  gamecode test targets passed 5/5. The separate tooling suite returned
  35/37 with I/O errors in the archive marker and read-only queue tests.
  The lane stopped there. The process and release checks did not run.
- **Debugger**. On the same Mac, LLDB 18.1.8 resolved the exact source
  location but returned an invalid function at that address. Apple LLDB
  21 returned a typed function. Both found the game code symbol. The
  [binding change](../dev/source_debug/debugger.blood) uses the pinned
  compiler's symbol format only for a code symbol when the function is
  unavailable. An isolated comparison passed six bindings across Mach-O,
  ELF and the starter dSYM with the two debuggers. All six refused the
  adjusted location for a comment on line 5. This comparison exercises
  symbol resolution only. Keep hosted runner parity and child execution
  separate.
- **E2E-CODE-004**, local change `xnqxwpyupxqy` on `ed5011b0`.
  `blood test dev/source_debug/control_tests.blood engine/gamecode/project_tests.blood --engine native --timeout 600 --show-output --json`
  passed 5/5 with no skipped, refused or cached cases. Both the isolated
  scene and the protected build launched, stopped and exited. The
  [negative case](../dev/source_debug/control_tests.blood) retained the
  exact breakpoint after a request on a comment. The reverse-order run
  above used the unmodified code.
- **CLI and GUI**. No new ordinary CLI or native window credit from those
  backend and binding checks.

## 26 December local checkpoint

Starting at PR #25 merge `f02bddec`, local development only. Blood 0.0.23,
macOS arm64, uncached verification. No hosted workflow or Linux rerun.
The Mac baseline passed 628 native cases. Two of 37 tooling tests reported
I/O errors. Both passed in isolation and the reused suite passed 37/37.
The failures have no established cause. At `50de360c` the eight Mac Blood
probes passed with `python3 -B tools/qualification/run.py` and the matched
official source. This does not cover device or release acceptance.

**SES-RETRY-006, SES-CATALOG-013, SES-PREVIEW-024, AG-EDIT-006.**
The private project fixture binds transaction recovery to the submitted
digest. A corrected or expired task can still recover its exact committed
result. Explicit revocation withdraws access, including after restart.
Independent code review found no remaining issue in this path. Focused
native checks passed 94/94, and six pure scene VM cases passed. Other VM
runs refused native effects or exceeded the memory limit. No credit for
those refusals. After `sh tools/build.sh dev`, the following process run
passed 11/12 including the new digest and revoke/restart cases.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test integration/point_tests.blood integration/ipc_tests.blood --engine native --timeout 600
```

`point test_two_clients_race_at_the_same_revision` returned an I/O error.
An earlier run with incomplete development binaries also had a correction
case I/O error. Reproduce with both development binaries and isolate process
startup, the race and shutdown. Process-level expiry followed by restart
and protected draft recovery remain open.

### Workspace and source checkpoint

Local `dev` after `8039aaea`, 26 December 2026. Work in progress.
The integrated sources were type-checked on macOS arm64 with Blood 0.0.23.
The counts below are independent development runs on earlier subsets.
None establishes acceptance of the integrated build.

- **E2E-CODE-004, SES-CATALOG-013.** The Mac clean full lane on
  `50de360c` passed 627 of 628 native cases. Both debugger cases and the
  catalog case passed. The isolated template tick comparison against
  compiled Scene 2 games failed. The lane stopped before later steps.
- **AUTHOR-001, AUTHOR-002.** The service branch passed 67 native checks
  including a 46-state, 219-transition model, and 10 CLI/RPC process
  checks including the existing authored live cases. The four block tests
  and two transport tests preceded the retention change. Recheck orphan
  reclamation, live leases, history, corrupt blocks at export and closed
  backup restoration. No physical interruption claim.
- **GUI-FOUND-001, GUI-UX-005, GUI-UX-006, GUI-LAYOUT-013.** The personal
  layout run passed 19 tests including simulated write interruption.
  The integrated editor run before the final fixes passed 165 of 168.
  Recheck the Activity draft under 100 edits (GUI-EVENT-010/011 and
  SES-CONVERGE-012), the floating Inspector during first draft creation
  (GUI-LAYOUT-006 and GUI-EVENT-006), and Scene run sound discovery.
  The Inspector placement change followed that run. Live Keychain,
  detachment, crash recovery and the final score receipt changes need
  integrated verification.
- **MESH-WORKSPACE-001, MESH-001, MESH-002, MESH-003.** The typed
  Scene to Mesh return test passed before the final viewport changes.
  Earlier mesh tests passed 38/38. The ordinary client and service
  exercised shared and forked rails, reversal, repair and publication.
  Repeat picking, the rowboat drag and S05 on a running device.
- **TERRAIN-001, TERRAIN-002, SPRITE-001, TEXTURE-001, CINEMA-001.**
  Four terrain stroke cases and three sprite source cases passed in
  isolation. Terrain, texture and cinematic algorithms are partial and
  lack end-to-end wiring. Recheck the integrated sprite importer pin,
  paired products and service. No GUI or package acceptance for these.

Resume from the [queue](queue.md) and [implementation ledger](implementation.md).
Start with the failures above, then rerun the [development checks](../docs/development.md)
and full [evidence procedure](evidence.md). Use a fresh output directory
for the full lane. Never commit fixture grants or raw process output.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood test editor/ --engine native --timeout 900
blood test engine/author/ engine/mesh/ engine/sprite/ engine/terrain/ engine/texture/ --engine native --timeout 600
sh tools/build.sh dev
blood test integration/author*.blood integration/mesh_tests.blood integration/point_tests.blood integration/ipc_tests.blood --engine native --timeout 600
```

Luna reviewed subsets. The combined checkpoint still needs independent
code, acceptance and UX review. No native screenshot comparison, motion
capture, VoiceOver session, Linux qualification, device or release signoff
is claimed. Earlier matrix gaps and unapproved candidates remain separate.

## Sea Glass reconciliation

26 December 2026 · Audit baseline `8416809`. The [supplied ledger](../docs/design/sea-glass-v3.md)
matches SHA-256 `fbbf7c3aa2a1048165ac60ed664720703a1cc0eb01bbe1a96a74532698b875f5`.
Reconciled [30 studies and 35 atlas entries](../docs/design/revisions.md#revision-rulings)
and [subsequent owner decisions](../docs/decisions-made/editor-workspaces.md#owner-clarifications).
All 182 catalog IDs resolve in the matrix. UI-087 remains exploratory
without a contract. The UI-096 comparison is still missing.

On clean `43a8a40`, Debian 13 x86-64, Blood 0.0.23 (`304e45c1`), reran
existing cases using the [audit command and disposable setup](#editor-audit).
Application and Blood test sources match `0f2d488`.

- `editor/` passed **76/76**. GUI-LAYOUT-012/013, GUI-EVENT-006/009 and
  GUI-CMD-002 cover in-memory purge, exit review, receipt lookup, continued
  typing, selection and stale plans. GUI-LAYOUT-014 remains a model check.
  The host case exercised unavailable service handling with smoke disabled.
- `ichorchecks.ipc test_lost_reply_crash_and_writer_resume`,
  `ichorchecks.live test_project_and_isolated_run`, `integration/jobs_tests.blood`
  and `integration/support_tests.blood` passed **10/10**. SES-RETRY-006,
  SES-SCOPE-008, AG-JOB-001/002 and SUPPORT-002 have process observations
  for receipt recovery, isolated inputs, job history and report boundaries.
- `integration/ --tag progress` passed **24/24**. The [Python suite](README.md#reproduce-the-inventory-and-matrix)
  passed **26/26** on the same content. These check documentation integrity.

No runner-reported failure, cached verdict, skip, refusal or omission.
No window, screen reader or macOS observation. No new GUI behavior was
exercised. [All five ledger checks](../docs/architecture/tooling/workspace-witnesses.md#ledger-checks),
template exchange, native key remapping, quiet job review and **private
draft recovery** need new evidence, including an editor process kill.

## Editor audit

26 December 2026 · Debian 13 x86-64 · Blood 0.0.23 (`304e45c1`).
[Source audit](../docs/design/audit/README.md) on `0f2d488`. Repeated the
module checks and exercised processes on `bb8327e` with identical
application and test sources. No Mac, graphical desktop or device run.

Use `BLOOD_NO_VERDICT_CACHE=1 BLOOD_JOBS=1 blood test TARGETS --engine native --timeout 600 --json`.
Use an owned, private `TMPDIR` and the [integration driver](../integration/README.md).
The four required tools were built from this checkout outside the repo using
the [build script's](../tools/build.sh) release CLI/service and dev Debug
CLI/service commands, with `ICHOR_BIN_DIR` set to that directory.

- **GUI-LAYOUT-014, GUI-UX-005/006, GUI-EVENT-006, E2E-UI-001** and related
  module coverage. `editor/ player/` passed 84/84 (76 and 8). See
  [Zoom model limits](../docs/design/audit/workspace.md#what-zoom-proves).
  Without smoke variables the [editor host case](../editor/host_tests.blood)
  checks a lost connection, and the [player host case](../player/host_tests.blood)
  returns early. An initial standalone player run passed 7/8. The
  [existing-destination assertion](../player/setup_tests.blood#L138)
  failed with the sandbox's default `/tmp` (owner 65534, outside the
  [allowed ancestor policy](../engine/delivery/finder.blood)). The unchanged
  suite passed under the private directory. No real Finder install tested.
- **GUI-UX-008 / SES-PREVIEW-023** · `integration/graphics_tests.blood`
  with `--timeout 2100` passed 1/1. Editor worker, service restart, CLI,
  isolated saved Fast Preview and one-off Final on CPU. No window opened.
- **GUI-CMD-001, SES-DEBUG-015, VER-RUN-004, AG-EDIT-006, SUPPORT-002**
  and related process behavior. The `integration/` files `ipc_tests.blood`,
  `preview_tests.blood`, `point_tests.blood`, `jobs_tests.blood` and
  `support_tests.blood` passed 30/30. These exercise grants, discovery,
  rejection, private trials, corrections, stream recovery and reports.
  No graphical command parity or clipboard result follows.
- **CONTENT-002 and related source paths** · `integration/import_assets_tests.blood`,
  `integration/content_tests.blood` and `integration/animation_tests.blood`
  passed 11/11. Import, publication, recovery and sampling leave the five
  [editable source journeys](../docs/design/audit/assets.md#five-approved-workflows-still-need-editable-sources)
  open.

No runner-reported skips, refusals, omissions or cached verdicts on those
successful selections. The reference slice also passed 19 Python tests and
24 native progress cases. The [catalog](../docs/design/revisions.md) now
accounts for the import, including 35 JPEGs the old scanner ignored.
The expanded M6 assertions require new [UI evidence](evidence.md#ui-acceptance).
No gate or full CI rerun is claimed.

## Blood 0.0.23 migration

Local Debian 13 x86-64 development run on `d891aeb` plus `adf5368`,
`9a2b4cd` and `dd64d8c`. See [compiler and probe evidence](blood-runs.md#blood-0023-on-linux)
and [CI reproduction](../tools/ci/README.md#reproduce-locally).
Verdict caching was disabled. Keep raw logs and replay workspaces private.

| Check | Observed result |
| --- | --- |
| SES-CATALOG-013 | The original [query fixture](../engine/catalog/discover_tests.blood) sent duplicate depths before and after changing compilers. With one explicit depth, all three targeted tests passed natively and in release. All 43 catalog tests passed natively. |
| EXE-CONCUR-001 and SES-DEBUG-015 | Both [pool orders](../engine/schedule/publication_tests.blood) and the shortest arrival-order failure replayed. The [clock model](../dev/live/model_tests.blood) caught the planted Step offset on original and reduced inputs and passed both clean controls. The 17-case release selection also covered CONTENT-019, game snapshots and Finder. |
| SES-ATOMIC-019 | The [pilot](../verification/README.md#replay) used the scanned release server. Seven native tests passed. The finite model reached 1,781 states and 23,148 edges at depth six. Sampling accepted 256 histories at seed 41. Real clients exercised 13 fixed and 61 generated actions. The planted partial commit shrank from five actions to two in 87 attempts. Both separate replays reproduced the same batch divergence. Both clean controls passed. |
| Workspace | All 12 locked packages verified online and offline. SDK and template checks, `blood check`, lint and 544 fresh headless native tests passed. The full command stopped at tooling (28/37). A separate `--release` run passed the identical 544 tests. Both runs completed all 579 cases with zero skips, refusals, omissions or cached verdicts. |
| Separate Linux stages | The package build and release exclusion scans passed. Two clean builds matched on all three release binary hashes. The extracted CLI archive built, packaged, verified, installed, played and resumed the starter. All 91 process cases and one agent smoke case passed. |
| Editor and player | Both release entry points compiled and 84/84 native module tests passed. The host lacks Wayland, XCB and xkbcommon headers. This exercises the headless build only. Keep the [desktop gate](../tools/ci/README.md#linux-desktop-blocker) open. |

**Historical full run incomplete.** [#24](https://github.com/ricky-yosh/Ichor/pull/24)
added 147 media files absent from the design catalog. On the base and the
migration branch this blocks matrix and queue validation and two Python
progress tests. A disposable control with the same migration code and only
the pre-#24 design tree passed 37/37 tooling and 12/12 Python progress
tests. The [editor audit](#editor-audit) later resolved this catalog blocker.

The optional debugger check skipped. Both required debugger checks failed
with `debug.unavailable` because this host lacks `/usr/bin/lldb`.
Repeat on a permitted host. The OSV query was denied and the Ubuntu
native advisory check requires Ubuntu 24.04. No Mac execution, GUI
qualification or publishing occurred. Earlier entries describe their own pins.

## Beta scope

The original `dev` work started from `14c5001` and merged into main as
[`b1139c0` in #17](https://github.com/ricky-yosh/Ichor/pull/17).
The [merge run](https://github.com/ricky-yosh/Ichor/actions/runs/51255809750)
was marked failed. The Ubuntu job passed and macOS was cancelled.
The integration notes and branch inventory below describe that development
cycle. The individual worker hashes predate the squash merge.

See the [post-merge audit](audit-fixes.md) for the upgrade rules, regression
coverage and limits of the local Linux checks. The Python commands in the
historical entries refer to those revisions. Use the [native test map](native-parity.md)
to find the current selectors and outstanding host checks.

Start with [a local project](../docs/getting-started.md) and the
[Rune editor](../editor/README.md). Develop against the full feature set.
Run focused regressions for core behavior, data integrity, permissions and
player privacy. Exercise integrated user journeys periodically. Use independent
Luna review for consequential architecture and high-risk changes. Keep
exploratory QA and formal qualification separate from feature status.
[CI](../tools/ci/README.md#when-checks-run) keeps PRs focused and runs the longer
automated suite on `main`, version tags and manual full runs.

## Integration and verification

- `286e785` pinned Blood 0.0.19. Local fast-forward from
  `codex/toolchain` retained the worker commit unchanged. The installed
  macOS arm64 archive receipt matched the [historical setup](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-setup.md).
  Tagged source `2d107f137191b2c89b36998034017627a48fbf34` differs from
  the installed skill only in the manual install version. With that checkout
  outside Ichor, `bash skills/blood/check-examples` passed 49 tests in
  16 examples. These are upstream tool checks.
- `04333bf` added the command envelope for SES-TYPE-002. After independent
  review, duplicate detection sorts decoded keys. From that checkout,
  `blood test --engine native` and `blood test --engine vm` each passed
  two tests, with no skips or refusals. `blood check` and `blood lint`
  passed. This exercises parsing and response correlation only.
- `5145dee` integrated the ordinary client, service, development-only tools
  and installer. `d822223` bound publication to the trusted source
  directory identity. A real directory replacement reproduced the original
  issue. The integrated fix passed the gamecode process checks, update and
  rollback, three report checks and six IPC checks on macOS arm64.
- `c8433fa` connects content publication, jobs, scoped audio links,
  project-backed worlds, isolated runs, physics and development diagnostics.
  `3730187` adds the launcher. On this integration, `sh tools/build.sh dev`
  produced the two server and CLI pairs. The commands `python3 tests/launcher/check.py`,
  `python3 tests/live/check.py` and `python3 tests/diagnostics/check.py`
  exercised project creation, conflict-free reopening, project and run
  isolation, step recovery and protected diagnostics. Two live workflows,
  one launcher workflow and one diagnostics workflow passed. The launcher
  compared verification pins to a one-tick recording and inspected the joint
  fixture. A copied locator could not shut down the other project.
- `285a0e1` integrates scene transforms, typed PNG and OBJ sources, local
  co-op and native editor controls. `b033e0a` adds scene-based rendering,
  presentation cameras, installed game play, batch game code and the
  corresponding discovery contracts. `413107b` adds isolated authored
  runs and the CLI workflow code. These are integration points. Backend
  routes and tests for the combined paths are tracked separately.

### Desktop packaging and launcher

- `0fdba30` connects the ordinary service and the development extension.
  It adds scene staging, linked music checks and destination identity to
  publication. `b859950` builds the editor, on-device dictation helper and
  installed player. Both server/CLI pairs, installer, editor and player
  built on macOS arm64. The five regular binaries passed the development
  marker scan. `python3 tests/speech/package.py` inspected the deployment
  targets and usage descriptions. No microphone or consent prompt was used.
- On those integrated tools, `python3 tests/launcher/check.py -v` verified
  creation and reopening with spaces in the path, local endpoint identity
  and explicit code trust (E2E-CODE-001, E2E-UI-001). The original
  `tests/launcher/workflow.py` ran the starter to the exit in eight ticks
  and verified the release manifest and executable. `python3 tests/input/check.py`
  exercised private inventory and terminal controls (SVC-INPUT-001,
  SVC-UI-001). `python3 tests/animation/check.py` compared poses, picks
  and real rendered pixels before and after a tick and refused access after
  revocation (SVC-ANIM-001, RENDER-CAPTURE-001).
- `python3 tests/gamecode/check.py GameCode.test_export_requires_original_destination_directory GameCode.test_export_requires_original_source_directory`
  rejected both swapped roots. `python3 tests/audio/check.py Audio.test_stems_rights_cancellation_and_package_link`
  verified the cue payload and notices, invalidated a pending release
  after an edit and marked the last release stale (EXPORT-001–005,
  SOUND-005). The linked ending case `python3 tests/playback/check.py`
  passed on the earlier integrated game service.
- `ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 tests/source_debug/check.py -v`
  launched a trusted development target, bound a source line, inspected
  its stack, stepped and continued to exit. The production and disposable
  databases must be separate. The first test used the same database and
  failed at production startup. After separating them, the scenario passed,
  including production rejection (E2E-CODE-004, SES-DEBUG-015). Blood
  0.0.19 did not emit local-variable records for this starter.
- `python3 tests/player/smoke.py` ran the native offscreen player harness
  against a real installed release with its source directory moved aside.
  Movement affected the cooked image, saving required an explicit action,
  reopening recovered the frame and a stale writer could not replace it
  (E2E-PROD-001). The inner test reported one pass with no skips. The
  enclosing log wrapper then failed assigning a read-only zsh variable.
  The editor monitor case in `2efe3be` recovered an edit, a world step,
  an artifact and a cancelled job over the integrated development service
  after a disconnect (GUI-EVENT-003/007/014).

<a name="current-integration"></a>
## Pre-merge development runs

These entries describe the integration cycle above. For the current
scope and remaining checks follow the [matrix](matrix.md).

- `6f0f791` and `447af36` provide scoped scene browsing and recovery.
  `0753348` adds selectable 2D and 3D XPBD alongside the reference
  adapter. Unsupported shape and joint requests are rejected. Native
  portability checks cover a bounded fixture (EXE-BACKEND-002, PHYS-CAP-001).
- `5931f13` and `25f7ed9` implement frozen report review and verified
  copy (SUPPORT-002). The focused editor test covered stale replies,
  cancellation and changed bytes. Physical clipboard behavior is pending.
  `f610b71` exposes animation source import from Assets.
- `c7e61c9` rechecks published rights for cue-only and mixed scenes.
  `d4e3473` binds private trial retries, reads and acceptance to the
  caller profile and supplies paired rendered views (SES-PREVIEW-024).
  Legacy receipts without that profile still load but cannot be replayed.
  Trial collisions use static unit boxes at parent-adjusted positions.
  Mesh surfaces and animation offsets affect the image only.
- `c3f6538` adds scene selection and explicit rescan. `dd9ae92` and
  `81e910d` keep the reviewed source and parent directory open for
  the session. `python3 tests/content/check.py Content.test_workspace_rescan`
  accepted the original and refused replacements of either (CONTENT-014).
- `9706d8d` through `287f126` connect the Scene@2 interface, physics,
  actors, camera and game rules. `66318d3` and `6179b40` expose them
  through the service and launcher. `python3 tests/playback/templates.py`
  passed both games. The dungeon reached floor two on `dddddddde.` and
  the arena reached victory on `f.wwwddtf.`. The original Frame@1 game
  remains available. `e489743` adds private Scene@2 debugger input.
- At `6958d04`, `python3 editor/smoke.py build/ichord build/ichor --project --template roguelike --screenshot build/project.png`
  created, compiled, ran and packaged a project through the offscreen
  Rune editor. `python3 tests/player/smoke.py shooter` ran the installed
  3D game with its source moved, recovered query state and ammunition
  and blocked a stale save. Both export process tests passed. Five native
  editor tests covered music, scene selection and paired trials.
- `f21e345` and `6124aa3` expose verified replay through `play --record`,
  `recordings` and `replay`. The recording belongs to its writer and
  profile. Verification checks the engine, game build and current rights.
  A recording can hold 1,024 ticks. The archive allows 64 recordings,
  16 MiB and 256 deletion receipts. Play can continue beyond the recording
  limit. `addc768` allows confirmed removal after products expire.
  `54e1f8a` keeps job ownership across restart. Legacy private drafts
  with no profile remain inaccessible.
- `d4be264` and `a92927c` connect typed Actor fields and the inspector.
  `fcdda40` binds game events to clips in foreground and installed play.
  `ce54c7c` and `07d7644` add window and terminal remapping and preserve
  compatible saves across recooks. A changed schema needs a separate
  save root. `b903b5f` adds blank 2D and 3D games. `e0dbe3d` separates
  granting distribution rights from explicit publication.
- Integrated process checks after `579f584` covered
  `tests/point/authored.py`, `tests/playback/recordings.py`,
  `tests/launcher/workflow.py`, `tests/launcher/import_assets.py`,
  `LocalDelivery.test_installed_scene_and_saved_query`,
  `Jobs.test_job_stream_resumes_without_duplicate_terminals` and
  `LocalIPC.test_delegation_does_not_grant_project_access` (eight passes).
  The [Actor example](../docs/examples/actors.md) built with a minimal
  system PATH, packaged and ran twice without source. The saved health
  went from eight to seven to six.
- At `85adc6b` with `6c50b63`, three process tests exercised private music
  forks, doorway recovery and rejection of a corrected asset binding.
  Eight native tests exercised launcher, navigation, music, recording
  and player setup. A relocated Ichor.app built and played a blank 3D
  project under the system PATH. The tools found the installed Blood
  compiler. Neither app requires development binaries.
- `d8ff001` adds continuous installed play with pause on focus loss or
  a gap over five seconds. `6185caf` includes Finder installation to a
  new directory on the startup disk. `e116b79` mixes simultaneous events
  and retains overlapping audio. `6a6dff5` bounds native processes.
  `3c1da55` includes release identity in local reports. `6b9a95b` adds
  CLI recovery hints. `ed03638` pins generator inputs to exact asset
  revisions. Reimport ambiguous legacy inputs before publication.
- `9e757ac` integrates opt-in fixed-step motion with published animation,
  contacts, replay and installed play. Four native tests passed in
  `engine/gamecode/{root_motion,dynamics,runtime_motion}_tests.blood`.
  `python3 tests/launcher/workflow.py Workflow.test_motion_replay_and_installed_contacts`
  built [the puck](../docs/examples/puck.blood), replayed four ticks,
  installed it and observed contact begin, continue and end across three
  launches with the source moved aside. The same build passed
  `Content.test_project_input_custody`,
  `LocalReports.test_review_save_restart_and_revocation` and both IPC
  checks for raw Debug access and delegated project access. A 2D project
  from before the motion extension played on its old build and after
  recompilation with identical movement and unchanged game source.

### Private trials and victory events

- At `0bfe8f3`, `python3 tests/preview/game.py -v` exercised an edited
  scene through an unmodified 2D template. The authorized owner compared
  the same action, picked the proposed object and observed the other
  writer's denial. Changing a source byte blocked stepping, rendering
  and accepting. Restoring the source allowed one accepted edit. A
  restarted service recovered the same receipt. The separate doorway
  process check passed. `cdc9bca` adds both choices to the inspector.
  The two editor module tests use fixture build metadata and real
  template source. Only the four known template systems can run in this
  private comparison. Unrecognized native code returns `preview.unsafe`.
- At `d70a7b8`, `python3 tests/audio/check.py Audio.test_authored_victory_trial Audio.test_private_draft_forks_one_level_with_reversible_selection`
  and `python3 tests/point/authored.py` passed. These compared the exact
  live and saved victory, rejected a damage event on the same tick and
  checked a reversible private fork. The authored music path requires
  60 Hz. This checks the rendered sound data and event selection.
- `6aa0bce` selects the development host for content, packages and
  installation. The worker's five native checks and Mac update/rollback
  case passed, including rejection of a foreign target. Linux x86-64
  remains untested here. `4c2ac5e` reports the physics selector's
  diagnostic without echoing arbitrary adapter text. Five focused
  native checks passed on the worker.

- `31f160b` adds optional continuous play. The clock pauses on focus
  loss, a review or an error. It also pauses at tick 1,024 before the
  run outgrows the recording limit. On the combined editor at `733087e`,
  five focused native checks passed in `editor/component_data_tests.blood`,
  `editor/authored_clock_tests.blood` and `editor/trial_tests.blood`.
  These exercise editor state changes without a physical display.
- `aeafc2b` integrates versioned component edits, world queries and reads
  from game systems through recording and installed play. With the
  release tools, `python3 tests/launcher/workflow.py Workflow.test_typed_scene_components -v`
  created a typed value, reopened the project, checked the receipt and
  live query, replayed the reward and ran the installation twice without
  source. The [Loot example](../docs/examples/components.md) also changed
  a reward from 10 to 16 without recompiling. `python3 tests/preview/game.py -v`
  and `python3 tests/export/check.py LocalDelivery.test_release_update_and_rollback -v`
  passed on that build. A motion-era game ran on its existing executable
  and rebuilt from the unchanged source with the same movement.
- `fc92bf9` adds an optional event surface. Two focused native checks
  passed in `engine/gamecode/runtime_tests.blood` and
  `engine/gamecode/bridge_tests.blood` with the filters
  `-k "optional surface" -k "Frame 1 pins"`. An invalid surface rejects
  the whole tick. Events with no surface keep their previous encoding.

- `56a7822` connects the last acknowledged run batch, content rights
  and saved player history to the published cue mixer (SOUND-003/004/006,
  E2E-RUN-004/005). On the merged release tools,
  `python3 tests/audio/check.py Audio.test_authored_steps_and_installed_history Audio.test_surface_sequences_have_isolated_history -v`
  passed. Five [steps](../docs/examples/footsteps.md) matched the audition
  samples and fallback choice. Another writer, a stale revision and then
  revoked rights all failed. Three separate installed player commands
  resumed the same selections after moving the source aside. Status
  withheld private history. Component editing and release rollback passed
  on the same build.

### Music and offscreen editor checks

- `25b255e` integrates `55b5281`, `a3f7974` and `14533fc`. Eight native
  tests passed using `blood test --engine native editor/music_take_tests.blood editor/music_layers_tests.blood editor/run_sound_tests.blood editor/game_audio_tests.blood editor/music_tests.blood editor/music_trial_tests.blood --timeout 180`.
  The local checks cover the verified WAV handoff, file replacement,
  reviewed adoption, cancellation, solo, looping, private endings and
  conflicting edits. At `c22a742` a WAV whose base64 alone filled 1 MiB
  reproduced a preview that could never be submitted. The focused
  `editor/music_take_tests.blood` case passed after moving the complete
  request size check to inspection.
- The `25b255e` workspace resolved 11 pinned dependencies offline. Type
  checking, scoped lint and all seven builds passed on macOS arm64.
  The five regular binaries passed the development marker scan. Both
  app property lists and `python3 tests/speech/package.py` passed. The
  bundled CLI in a relocated **Ichor.app** built and played an empty
  3D game with only system tools on PATH.
  `python3 editor/smoke.py build/ichord build/ichor --project --template shooter`,
  the same command with `--music` instead of the project options and
  `python3 tests/player/smoke.py shooter` passed using Rune offscreen.
  `python3 tests/diagnostics/check.py -v` and `python3 tests/point/authored.py -v`
  passed. The two [editable games](../docs/examples/editable-games.md)
  also played from installed releases with original linked cues. With
  the projects moved aside, the ten-action routes produced 12 offline
  intents for Lantern Vault and 10 for Signal Ridge. No device output
  or physical display was checked.
- `8c1c880` adds `python3 tests/ipc/check.py LocalIPC.test_cli_and_rpc_share_discovery_pages -v`
  and `python3 tests/support/check.py LocalReports.test_unwritable_reports_leave_project_results_intact -v`.
  Both passed on those tools. The ordinary CLI and an independent socket
  client shared two catalog pages and a cursor rejection. Occupying the
  diagnostics staging path left the original log intact, disclosed loss,
  preserved the edit and conflict outcomes and kept the durable receipt
  through restart (AG-DISC-004, SUPPORT-001).

- `033d69e` routes an authorized owner’s paired game trial through a
  static template host (EXE-PLUGIN-001–004). On the integrated release
  service `python3 tests/preview/game.py -v` passed. Two calls, lifecycle
  through unload, a changed source rejection and acceptance of the
  reviewed edit are observable. The trust boundary remains exact
  template code and restart. Arbitrary libraries are outside this host.
- `ae79c45` labels **E** as **Open gate** and **Reload** for the two
  example bindings. The two focused native shortcut cases include
  an authored override.
- `d52331b` integrates private frame capture, offline comparison,
  motion history and semantic input intents. Run
  `python3 tests/launcher/workflow.py Workflow.test_visual_capture_and_review Workflow.test_motion_replay_and_installed_contacts -v`.
  Both passed on the integrated release tools. The changed route
  produced a tick-two exact diff and object failure even though its
  pixel threshold passed. Replacing the baseline retained the original.
  The Puck example saved and verified four ticks through a correction,
  then resumed contacts across installed launches (VER-VIS-001–003,
  E2E-RUN-002). Four native cases passed with
  `blood test --engine native engine/catalog/verification_tests.blood cmd/visual/command_tests.blood engine/render/visual_tests.blood -k "authored play requires" -k "offline visual" -k "actual camera"`.
  `python3 tests/input/check.py -v` passed. The process case covers the
  initial disabled sound generation. The [native case](../engine/input/session_tests.blood)
  checks matching published intent and focus IDs across retries and
  replay (E2E-RUN-004). Neither establishes device output.
- `f3770bc` adds
  `python3 tests/launcher/workflow.py Workflow.test_generated_ridge_upgrade -v`.
  The case passed. A stale generator input failed before adoption.
  Both Signal Ridge releases carried the original and derived credits.
  With the project offline the installer migrated a save on tick nine.
  The resumed shot won the game on tick ten. Rollback restored the
  saved installation (E2E-ASSET-001/002, E2E-PROD-001).
- `a6051cb` extends
  `python3 tests/audio/check.py Audio.test_authored_steps_and_installed_history -v`.
  An old and a new authored run stayed open across publication and
  restart of the active game code. The old run retained its exact mix
  and picture. The second run used the new fallback. The service rejected
  a mismatched generation, reads after close and revoked audio. The
  installed first release retained five original intents across three
  launches (E2E-RUN-005). The run lease uses the owning writer and profile,
  session incarnation, world ID and content generation. It expires on
  close or service exit. Rights can expire sooner.

### Reopened recording and personal workspace

- `a6a9259` extends
  `python3 editor/smoke.py build/ichord build/ichor --project --template shooter`.
  This passed with Rune offscreen. After a checkpoint, another step
  and a rewind, the editor saved one tick and closed the private run.
  It reopened the recording. The ordinary CLI matched its ID, recording
  hash, final digest and ordered event digest (E2E-RUN-006).
- `380cc12` adds `python3 tools/desktop/examples.py build/Examples`.
  Use a fresh destination. Both projects reopened with their saved scores.
  On the rebuilt macOS arm64 tools, playing `dddddddde.` reached floor
  two in Lantern Vault and `f.wwwddtf.` secured Signal Ridge. The
  two package hashes matched the earlier local examples.
- `4759ea5` hides the scene grid in quiet mode without dropping the selected
  outline, picks or status signals. Two cases passed with
  `blood test --engine native editor/main_tests.blood editor/viewport_tests.blood -k "GUI-UX-006"`.
  They examine the Rune accessibility tree and scene pixels.
  `python3 editor/smoke.py build/ichord-dev build/ichor --monitor`
  passed after checking the verified hash before explicit monitor closure.
  Layout changes between Quiet Canvas, Split Lens and Orbit / Timeline
  retained the job, stale artifact and project transaction. Reopening
  withheld actions until catch-up. Closing the panel cleared its watch
  (GUI-UX-008).
- `2e2663b` integrates the independently reviewed owner shutdown and
  last-window handling (GUI-LAYOUT-013). The two focused native tests in
  `editor/exit_tests.blood` passed on the worker. On dev the shooter
  `--project` scenario clicked **End session for everyone** on its
  temporary service, received confirmation and cleared the editor’s
  authorized view. A new trusted service reopened the database. Its CLI
  still matched the editor’s saved tick and ordered events.
- `1faa1ac` integrates the [workflow report](../tools/agent-bench/README.md)
  (AG-UX-001–005). `python3 -B tests/agent-bench/accounting.py` passed four
  cases. Use `python3 -B tools/agent-bench/bench.py --task live-stale-v1 --evidence build/debug-sample`
  with a new private directory. The previous setup requested the door
  before opening it and compared a receipt with a snapshot. Revision two
  explicitly opens the fixture, compares snapshots across the rejected
  step and checks that a single corrected step reaches tick 91.
  One trial passed. A self-comparison through `--compare` reported
  incomplete evidence for the one sample, as required.
  One invocation each with `game-2d-room-v1` and `game-3d-arena-v1`
  and distinct fresh evidence directories saved both replay records and
  the 3D frame and passed the fixture checks. These runs checked behavior.
  No latency, token-efficiency or other benchmark target is qualified.
  Disposable transcripts were removed with the temporary directory.

## Beta audit

Five independent Luna source reviews divided the 241 IDs in the
[matrix](matrix.md) by capability group at
`25b255e3b1d8a13a76b5c303d6b7bec1860a2469`. The counts describe the
review scope. Each ID retains its own [test and limitations](implementation.md).

| Groups (CAP prefix omitted) | IDs | Follow-up |
| --- | ---: | --- |
| SESSION, AGENT-DISC, AGENT-EDIT, AGENT-UX, JOBS, DEBUG, SUPPORT | 48 | Catalog cursor and reporting failure cases in `8c1c880`. The monitor compares an authorized job and artifact with the CLI across reconnect. |
| CONTENT, EXPORT, ASSET-FLOW, CODE-FLOW, PERF, QUAL, PRODUCT | 52 | Generated art and 3D saved progress in `f3770bc`. Physical host measurements remain manual. |
| ANIM, AUDIO, RENDER, SOUND, MUSIC, PLAYABLE-PREVIEW | 28 | Complete WAV request sizing in `c22a742`, leased audio and camera reads in `a6051cb`. |
| GUI-CMD, GUI-UX, GUI-LAYOUT, GUI-EVENT, FRONTEND, POINT-TELL, UI | 46 | Reopened recording in `a6a9259`. Native screen readers and physical displays remain manual. |
| ECS, EXEC, PHYS, INPUT, NET, SCRIPT, VERIFY, RUN-FLOW | 67 | Template lifecycle, motion, frame comparison, semantic event and adoption follow-ups reviewed again on `a6051cb`. |

The source audit and the checks above carry no release approval. The
owner’s reduced beta verification plan keeps manual testing and formal
target qualification separate. The current dev checkout includes
the integrated workers listed below. Check for unmerged tips before
resuming from this ledger.

### Coverage at the beta handoff

At `7d711823e4dda2afe0b3e82a3d6e22a6e07a4c7f`, the desktop apps
use Blood's `ui.desktop` for folder selection. `b1cc3da` pins the extra
GUI dependency. CI's clean lock comparison and offline fetch matched all
12 packages at the pinned source revision. `9d023c9` updates the player,
`c2e2db9` updates the editor and `7d71182` rechecks a release before
selecting its folder in Finder. Luna reviewed the change for trust,
revocation and privacy. Folder selection edits a draft. The editor clears
code trust on a project change. The player needs the builder's independently
supplied hash and separate reviews for installation and launch.

On macOS arm64 the following focused checks passed.

- `blood test --engine native player/setup_tests.blood` ran three cases.
  `blood test --engine native editor/package_project_tests.blood editor/launcher_tests.blood`
  ran seven. They cover cancellation, typed fallback, trust, stale
  selections, manifest changes, panel visibility and revocation.
  These used memory hosts. Native dialogs, Finder, clipboard and OS
  accessibility still need manual QA.
- Scoped check and lint passed for both apps. Rebuilt both release
  executables and ran `sh tools/desktop/macos.sh`, `plutil -lint` on
  both property lists and `python3 -B tests/speech/package.py`.
  The release scan checked five regular binaries against the two
  development controls. The local binaries have ad hoc signatures.
- `python3 -B editor/smoke.py build/ichord build/ichor --project --template shooter`
  and `python3 -B tests/player/smoke.py shooter` passed with the
  [offscreen drivers](../editor/smoke.py) and real local processes.
  A local package smoke installed both [example games](../docs/examples/editable-games.md)
  from an unpacked archive and played ten actions in each. Lantern Vault
  reached floor two. Signal Ridge reached victory. The bundled launcher
  also created, built and played a new 3D project from a relocated app
  with only system utilities on PATH and Blood installed locally.

Luna reviewed the later matrix edits, the reporting-tool references,
generated asset custody and upgrade paths through `1faa1ac`. Signal
Ridge exercises upgrade, resume and rollback with an externally generated
texture. The 2D save fixture separately exercises explicit unlock migration
and missing-target refusal. The 3D run did not exercise unlock migration.

At `1faa1acdec6756905702a839dbc9d9652bc6b7ff`, all worker tips are
ancestors of dev. The matrix has 237 direct references and four pending
references. The latter have the following dependencies.

| ID | Current path | Pending work |
| --- | --- | --- |
| PERF-04 | The platform collector can record resident samples. | Preregister the cache allowance and steady-state bound, then measure repeated load and unload in manual performance QA. |
| QUAL-07 | Software cases cover renderer and audio loss, resume and stale resources. | Exercise interruption, resource recreation and recovery on physical target devices. |
| E2E-CODE-003 | Activate a compatible build by restarting it. | State-preserving hot reload needs a profile qualified under B-02, B-04 and B-06. No such profile is selected. |
| E2E-UI-002 | Local private IPC checks grants and freshness. | A separately authorized remote profile and its transport are required for remote reconnect and revocation. |

For the other 237 IDs, see each entry’s remaining work in the
[implementation ledger](implementation.md). Direct coverage ranges from
a single assertion to an integrated journey. It does not mean 237
acceptance checks passed. Run the [progress checks](README.md#reproduce-the-inventory-and-matrix)
to check mapping, ownership
and generated files. The five [ledger tests](../integration/implementation_tests.blood)
exercise the validator.

## Scene edit pilot

The development harness at `45eda20` uses the pinned Blood compiler and
test-only `pkg/verify`. The integrated macOS run used the real bsqlite
store, both normal clients and the separate development controls. The
finite domain reached 1,781 states and 23,148 edges at depth six. Its
exhaustion applies to that model alone. The sampled run accepted 256
histories at seed 41. The real process run checked 13 fixed and 61 generated
actions. Missing stream segments and missing fault witnesses reported
incomplete evidence. A planted partial commit produced a five-action failure.
Reduction retained two actions in 87 attempts. Both histories passed on
the clean binary. Seven native tests and both replay processes passed.

The integrated `sh verification/qualify.sh` invocation exited 2 after both
replays. Its final shell command was read during an edit to the running
script. Keep this invocation incomplete. The updated copy step in `2d2a057`
passed `sh -n` and reproduced the lock from an isolated copy including
the nested platform package. See [continuous builds](#continuous-builds)
for the subsequent replay run.
The pilot excludes uncontrolled scheduling, restricted projections and
power-loss recovery.

## Continuous builds

- On [the delivery branch](https://github.com/ricky-yosh/Ichor/pull/19),
  [focused CI at 5bdda35](https://github.com/ricky-yosh/Ichor/actions/runs/51289605473)
  passed on both hosts with 22 fresh native tests apiece, IPC, launcher,
  lock, generator and progress checks.
- A local macOS arm64 `--full` run at `0490ab9` passed B-01 through B-08,
  611 fresh native tests, integrations, eight editor and two player offscreen
  cases. Seven scene pilot tests and both replay witnesses passed with the
  scanned server and a separate mutant. Ad-hoc ZIPs passed extraction,
  signature and launch-argument checks. No active console was available
  for a visible window check.
- [Full CI at 5bdda35](https://github.com/ricky-yosh/Ichor/actions/runs/51289596261)
  passed 533 Linux and 611 Mac native tests, replay and separate verification of
  all four downloaded archives. The Mac verifier observed editor and installed
  player windows. The first Mac attempt failed with `debug.unavailable`.
  A retry passed on the same commit, but the [Linux integration at aa7e610](https://github.com/ricky-yosh/Ichor/actions/runs/51304131925/job/158486532972)
  later returned the same error on an isolated launch.
- A local Mac reproduction returned the expected breakpoint, pause, step
  and exit in 39 of 42 launches. A diagnostic build then recorded two LLDB
  crashes and four missing steps in 72 attempts. Crash reports implicated
  the CLI event handler processing stop notifications. The [development
  debugger](../tests/source_debug/README.md) now uses a private debugger
  and one listener. All 128 subsequent local launches through the development
  service reported the four stops in order. CI retains parallel native tests
  and requires the real debugger integration to repeat the launch successfully.
- The [Mac observation fixture](../tools/platform/README.md) now checks the
  current reference physics adapter, the three retained release stages and the
  full movement path. Its local collector and 14 offline checks passed.
  The checker returned 2 for incomplete target qualification as expected.
- The [Linux desktop probe](../tools/ci/README.md#linux-desktop-blocker)
  failed for both Rune applications. Linux artifacts cover the headless
  tools and terminal runtime only.

## Branches before the merge

At the handoff, `dev` was the only active checkout. The integration team
recorded all 29 local `codex/` tips as ancestors of `7d71182` and retired
the temporary worker checkouts. The table records their dependencies.

| Work | Branches | Integration dependencies |
| --- | --- | --- |
| Inventory and qualification | ledger, probes, platform | Registry, gate definitions, tagged compiler |
| Runtime and world | ecs, schedule, live, physics | Identity, clock and safe-point checks |
| Session and tools | scene, ipc, cli, catalog, support, jobs | RPC, local grants, durable publication |
| Scene pilot | model | Two CLI clients, one authority, retained stream and witnessed development failure |
| Build, assets, distribution | gamecode, content, export | Pinned compiler, product generation, jobs |
| Game execution | input, animation, audio, render, playback, net | Fixed ticks, scene and versioned content |
| Creator workflows | point, preview, ui, presets | Authoritative edits, isolated playback, authorized views |

## Authoring plan review

At `7a3ed12` the [progress checks](README.md#reproduce-the-inventory-and-matrix)
passed on macOS arm64 with Python 3.14.4 and Blood 0.0.19 (`54f5e63e`).
Matrix and queue regeneration was byte-identical. All 12 Python tests
and 24 native progress cases passed with no skips or refusals. The
inventory preserved the 241 prior assertions and added 19 pending checks.
This run covers documentation and routing only.

## Open qualification

The [approved authoring workflows](../docs/decisions-made/asset-authoring.md)
have [Linux source and service observations](#linux-dev-continuation) and
[editor memory checks](#live-authoring-checks). Track
[AUTHOR-001](matrix.md#author-001), [AUTHOR-002](matrix.md#author-002)
and each tool through the [queue](queue.md#cross-stage-journeys). [GUI-FOUND-001](matrix.md#gui-found-001)
and the [S05 round trip](matrix.md#mesh-workspace-001) have partial
[Linux window observations](#linux-input-and-authoring). Complete the
matched native comparisons, failure paths and device checks separately.

macOS arm64 is a development host. No shipping profile, performance
budget or release approval has been granted. LLDB launch and stepping
are distinct from process attachment, which macOS denied.
Hosted checks and temporary download receipts do not establish shipping
profile support. Physical displays and projectors, device audio, power loss,
hardware-specific behavior and extensive benchmarks remain manual QA.
Keep visual design decisions with the project owner.
