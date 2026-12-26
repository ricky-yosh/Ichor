# Before implementing an editor screen

[Live queue](../../../PROGRESS/queue.md#cross-stage-journeys) · [Matrix by design ID](../../../PROGRESS/matrix.md#design-references) · [Authority and revisions](../revisions.md)

This is a source walk of the Blood 0.0.23 editor at `0f2d488`. Use the
[implementation ledger](../../../PROGRESS/implementation.md) for exact test
names, [work log](../../../PROGRESS/work.md) for runs and the linked owner
for the assertion. A reachable button can still lack the required transition.
A missing route here means no matching editor path was found at that revision.

1. [Shell and shared controls](foundation.md) · native entry, rendering,
   text, keyboard, styling, accessibility, motion and host gaps.
2. [Workspaces and windows](workspace.md) · existing reducer, Zoom, profile,
   detach, recovery and consolidation risks. Read this before layout work.
3. [Open, find and select](start.md) · launch, search, Inspector, 2D and 3D.
4. [Project edits and activity](collaboration.md) · service, conflicts,
   review, Follow, Point & Tell, history and trials.
5. [Assets and sources](assets.md) · import, dependencies, five approved
   workflows, animation and exploratory tools.
6. [Music, audio and game controls](creators.md) · authoring, code and systems.
7. [Run, diagnose and deliver](play.md) · play modes, debugging, recordings,
   diagnostics, packaging, player setup and release.

## Trace a change

Start with [GUI-LAYOUT-014](../../../PROGRESS/matrix.md#gui-layout-014).
Open the [two-pane](../../../PROGRESS/matrix.md#design-ux-043) and
[four-pane](../../../PROGRESS/matrix.md#design-ux-089) films. Follow the
[model and missing observations](workspace.md#what-zoom-proves) to the
[Zoom round trip](../../architecture/tooling/canvas-contract-map.md#zoom-round-trip).
Record [running-app evidence](../../../PROGRESS/evidence.md#ui-acceptance)
before claiming exact restoration. Use the same path for the other checks.
Keep [open choices](../../architecture/decision-queue.md) out of release claims.
