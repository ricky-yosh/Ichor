# Reactive canvas acceptance and review plan

**Proposal, specified/unimplemented.** The completed Agent CLI design at `42560b6` defines 167 contract IDs (144 prior architecture + 23 agent-interface additions). This GUI proposal adds 38 IDs for 205 total planned checks. The existing [engine audit](../contract-audit.md) and [agent contract map](agent-contract-map.md) remain the owners of domain/wire invariants. A GUI check exercises those same fixture oracles plus an observable presentation invariant, not a second implementation of project semantics.

| New checks | Canonical source | Shared oracle and new GUI observable |
| --- | --- | --- |
| GUI-CMD-001–003 | [Command bar](reactive-canvas.md#interface-acceptance) | SES-DISC/CATALOG/CONFLICT and AG-DISC; every available tool has a manual path, search opens/reviews without mutation, plugin removal produces recoverable stale view. |
| GUI-UX-001–008 | [Experience](canvas-experience.md#measurement-plan-and-proposed-contract-checks) | SVC-UI, AG-UX and SES; calm first launch, copy-only onboarding, explicit draft review, focus and accessibility, presets and mode parity. |
| GUI-LAYOUT-001–013 | [Layout](canvas-layout.md#proposed-contract-checks) | SES projection checks and local layout fixture; tree validity, independent view/window IDs, pin/persistence, focus, monitor recovery, profile/preset isolation and diagnostics. |
| GUI-EVENT-001–014 | [Events](canvas-events.md#contract-checks) | SES event/observation streams, VER and AG-JOB/DISC; ordered projection, separate cursors, stale/revoked/pending states, bounded auto-reveal, history and render feedback. |

## Fixture and metric registration

Register fixture ID/version, project/content/profile/catalog identity, capability and authorization projection, event and mutation scripts including tick/safe-point/stream identities, deterministic presentation clock for automated checks, window/work-area/DPI data, expected semantic tree/focus/geometry and backend event/revision predicates. Preserve raw event trace, GUI policy trace, snapshot hashes, and screenshot/layout artifact references. Missing target capability or baseline is incomplete/unsupported, not pass. A negative test may pass only by producing its prescribed rejection and unchanged-state oracle.

| Fixture hypothesis | Script and oracle |
| --- | --- |
| First launch / onboarding | Fresh local profile, disconnected, blank canvas with command affordance and copy prompts only. Copy/paste fixture compares pre-shown bytes, checks no secret/hidden context and zero network/process/engine mutation. Open an existing authorized project by three explicit actions; no permanent run strip/panels. |
| Reactive burst | Connected Follow preference, 100 accepted edits, 1,000 supersedable observations and five job outcomes over 10 s virtual presentation time. Compare backend oracle and authorized projection; check reveal/pulse/toast budgets, no focus steal, held draft/pin geometry unchanged. |
| Human and agent conflict | Two concurrent clients and a selected object. GUI reads, types draft, CLI commits, GUI submits old revision; conflict, no effect and draft preserved. Reread and explicitly reapply; verify resulting event and caller-scoped undo with dependent reference conditions. |
| Reconnect / permission change | Duplicate, malformed duplicate, gapped transaction and observation streams, session reset, auth revocation mid-queue, cursor expiry. No hidden details or fabricated state; catch-up/resnapshot then converge. No auto-reveal burst from history. |
| Personal layout | Two profiles on same project, duplicate overview/detail cameras, dock/tab/pin and detach preview to monitor B. Toggle Follow/quiet, lose B, change DPI, close last window with pending edit, reopen. Assert local state isolation, recoverable view and focus, unchanged engine revisions (except explicit edits), no silent retry. |
| Run / artifact | Headless test + offscreen capture, job terminal then concurrent edit. Visible stale artifact labels, actual failure/unsupported status and trace reference; command bar can open results without rerun. |

Provisional experience metrics (not measured): fixed 30 supported runs per task/profile for initial study; 95% means at least 29/30, 98% means 30/30; report exact counts, input method and uncertainty. Evaluate keyboard-only, pointer, screen reader/semantic navigation, high contrast, font scaling and reduced motion separately. Define short alias and interaction timing boundaries before command-bar latency assertions. GUI frontend budgets concern presentation, not engine throughput; use [performance](../performance-design.md) for end-to-end measured engine timing.

## Review record

Parallel Luna research covered concepts/onboarding, layout/windows, typed events, primary sources and static mockups. Independent reviews challenged layout/authority, event ordering and authorization, focus/undo semantics, source-link provenance, and the mockup interaction language. Confirmed gaps were revised: copy-only onboarding (no external launch or implicit GUI approval), local layout ownership and monitor recovery, event stream separation/revocation and bounded Follow mode, caller-scoped undo, command bar action review, and original static visuals showing separate windows. Source claims remain bounded to retrieved documentation; no toolkit or Blood binding is selected. A fresh final Luna review found two remaining wording/measurement ambiguities (default preset and first-launch action count); these were clarified in the experience proposal. It found no other material consistency issue.

The [end-to-end audit](../end-to-end-audit.md) routes the 205 baseline contracts through representative product workflows and adds integration checks only for residual gaps. The historical baseline count here is unchanged.

These checks define design readiness for review, not implementation readiness; all remain unrun.
