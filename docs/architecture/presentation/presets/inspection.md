# What is this view actually using?

[Resolver](resolution.md) · [Candidate catalog entries](../../tooling/agent-discovery.md#example-catalog-entries-for-review) · [Inspection tests](../../../research/presets/negotiation.md)

**Proposed projection.** The editor's preset selector and the normal
agent CLI read the same backend record. Discover available operations
first. An illustrative read, subject to catalog registration, is
`ichor agent presentation inspect --json --workspace w-demo --target world:w4 --view v2`.

Show requested and effective values side by side. Pin observation
watermark, view, request sequence, plan revision, target and adapter,
recipe and capability digests, build and content generation. For each
field expose its type, unit, source, winning constraint, alternative
considered, reason, activation class and first effective tick or frame.
Show active deviations beside the selector and return them as
structured diagnostics. A rejected apply returns an operation error
with the field, reason and available remedies in both tools. Keep
acknowledgement, publication and first display distinct. Report delayed
GPU data with its source frame.

| Example observation | Request | Active view | Explanation |
| --- | --- | --- | --- |
| Frame 80 | Balanced, screen diffusion | Balanced, local shading | Optional intermediate format unavailable. Degraded since frame 12. |
| Frame 81 | Final for Windows | Same Balanced plan | Host lacks the target backend. Unsupported. No Final frame. |
| Frame 82 | Fast Preview | Same Balanced plan | Building the new graph. Show job and remaining dependencies. |
| Frame 90 | Fast Preview | Fast Preview | Complete plan first presented on frame 90. |

Keep desired, pending, active and last rejected requests distinct.
An authorized agent can preview a diff, apply with expected plan and
content revisions and retry with the original scoped key and payload.
Use [session rules](../../tooling/session-design.md#mutations-and-retries)
for conflicts and [resnapshot](../../tooling/session-design.md#events-and-convergence)
on gaps. Keep private drafts and focus intact.

## Workspace selection

Save the requested preset and, for Final, the target identifier in the
user's local application settings outside the project checkout. Key the
preference by [personal profile](../../tooling/canvas-layout.md#personal-independence-and-collaboration-boundaries)
and workspace ID. The editor and CLI use the project ID for the default
workspace. The backend also keys that default by
[project lineage](../../../../engine/delivery/README.md#project-lineage).
Moving the project keeps its preference. Another project with the same
name starts fresh. Older name-only defaults stay on disk and are ignored.
Other explicit workspace IDs remain shareable within a profile.
Only an explicit workspace selection updates the preference.
The backend reloads this shared record after restart and resolves it
against current capabilities for either client. The CLI can inspect it
with the editor closed.

Show the saved choice, [winning request and source](resolution.md#choose-the-preset-first)
and active plan separately in both clients. Live field overrides expire
with their view or session. Neither selecting a preset nor running a
preview changes game saves, project history or shipping configuration.
Editing a shipping recipe requires a separate reviewed project edit.
Filter all diagnostics by permission.

**M3 headless case for [SES-PREVIEW-023](../../tooling/session-design.md#testable-contract-ids).**
Record project history, shipping digest and a second profile's preference.
Have two regular CLI clients read the same preference revision. Set Fast
Preview once. Reject the other client's stale write. Restart the backend
and compare the saved value and revision without a view. Check all three
controls stayed unchanged. A preference read cannot establish rendering support.

## Workspace restart and one-off Final

**M6 case for SES-PREVIEW-023.** Start with a fresh workspace and a
supported shipping target. Confirm Balanced with no saved choice.
Record the project's shipping configuration digest and revision.
Use the same personal profile and workspace throughout.

Use the [editor smoke test](../../../../integration/graphics_tests.blood)
for the review, restart and offscreen CPU frames below. The
[CLI suite](../../../../integration/presets_tests.blood) also checks conflicts,
cancellation and project bytes. Qualify physical presentation separately.

1. Select **Fast Preview** for the workspace in the editor. Wait for
   the preference to be saved. Close the editor and restart the backend.
2. With the editor closed, inspect the same workspace through a fresh
   CLI process without overrides. Require Fast Preview as the saved
   and requested preset, with the workspace as its source. Record the
   preference revision.
3. Select **Final** for the named target in one CLI benchmark without
   field overrides. Require the invocation as the request source and
   a presented frame matching the pinned shipping recipe. The saved
   choice must still be Fast Preview.
4. After the run exits, use a new CLI process without overrides and
   reopen the editor. Both must resolve Fast Preview from the workspace.
   Render the first **Preview scene** frame, try Final once in the panel,
   then move the camera. Require both ordinary frames to use the workspace
   plan (native AA on the CPU fixture). Only the trial sends a preset or
   target override. Check the presented frame as well as the saved choice.
   Check that the preference revision stayed fixed during and after the
   run and the shipping digest and revision stayed fixed throughout.

Repeat step 3 with a session shadow size different from the recipe,
then separately with a view override equal to the recipe size. In both
cases require a conflict naming the field and its source. Inspect the
unchanged plan and override before exit. No Final frame may be published.
Repeat step 4 after each rejection and after cancelling a pending run.
Inspect a second personal profile. Neither profile may inherit or
overwrite the other's preference.

### Layout and graphics isolation

**M6 · GUI-UX-008 and SES-PREVIEW-023.** Start with saved Fast Preview
and a saved [panel layout](../../tooling/canvas-layout.md#personal-independence-and-collaboration-boundaries).
Switch layouts and restore the original. Check from the CLI that the
saved preset and preference revision never changed. Find Balanced in
[command search](../../tooling/reactive-canvas.md#command-bar) and cancel.
Expect no write. Submit it explicitly, then require the same new preference
revision in both clients. Compare the saved layout digest, project history
and shipping configuration before and after the graphics change.
All three must match.

[Next · Test the resolver](../../../research/presets/negotiation.md)
