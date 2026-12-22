# Can a preview claim the wrong settings?

[How to inspect](../../architecture/presentation/presets/inspection.md) · [Change rules](../../architecture/presentation/presets/changes.md)

**Proposed tests.** Start with two views of one world. Observe both
through the CLI and editor at the same watermark after each operation.
Log the incoming request, prior and new plan IDs and first presented
frame. Compare structured fields and reasons, including failures.

| Perturbation | Required observation |
| --- | --- |
| Give Balanced a platform shadow size of 512 px, session 1024 and first view 2048. Clear in reverse order. | First view shows 2048, 1024, 512. Second sees 1024 then 512. Clearing the platform layer in a new test profile exposes the preset. |
| Remove optional temporal support. Then remove its declared spatial alternative too. | First obtain a valid configured fallback and diagnostic under [RENDER-AA-002](../../architecture/presentation/rendering-design.md#testable-contracts). Then reject the request. |
| Force unsupported diffusion explicitly, send a negative byte limit, or request an unavailable floodgate mirror alongside a valid hair edit. | In each case reject the whole change. Identify the field, requirement and cause. No partial hair change. |
| Request Final with an active [field override](../../architecture/presentation/presets/resolution.md#resolve-settings-in-this-order), unknown required format, wrong host, stale recipe or missing product. | No match. Distinguish conflict, unproven capability, unsupported host, revision mismatch and missing build. Rebuild and revalidate where possible. |
| Supply the exact package, then change just one shader digest. | Match the intact configuration. Block the modified one. An explicit target policy transition must match the package and be visible in both tools. |
| Permit the package's exact optional fallback, then force the same substitution outside its declared conditions. | Report the first branch and trigger. Block the second. A missed frame budget alone cannot authorize the switch. |
| Lose a required capability after activation or revoke visibility while a replacement waits. | Withdraw any invalid match before the next capture. No stale protected frame. Require fresh validation before resuming. |

Pair a live rate change with a startup-only adapter change. Neither
takes effect before explicit restart. Cancel once, then restart under
changed capabilities. Require a new probe before either field applies.

Open a second close-up with a higher guide minimum. For compatible
views require one shared update satisfying both. Exceed the first
view's exact Final cap or deny the second view access to the subject.
Reject the conflict or exclude the denied subject before ranking.
Check the original plan, clock and permission-filtered histories.

Retry with the same scoped key and payload after losing a reply. Require
one publication. Change the payload under that key and require rejection.
Submit a new request with stale expected revisions. Require a conflict.
Drop a notification and recover by snapshot. Keep the other view,
game save, edit history and editor focus unchanged by view-only edits.
A synthetic capability table can test decisions only.

[Next · Compare gameplay](replay.md)
