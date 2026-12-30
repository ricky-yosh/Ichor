# Progress and evidence ledger

This page defines how to report progress. The [implementation ledger](implementation.md)
traces code and tests to the [matrix](matrix.md). The [work log](work.md)
and [Blood probes](blood-runs.md) describe local observations within
their stated scope. For editor work, follow [UI acceptance](#ui-acceptance).

A `recorded` mapping points to a test of part or all of an assertion.
A `pending` mapping gives the closest related example and identifies the
missing check. These labels describe references. The [ledger checker](native/implementation.blood)
validates paths and test names without executing a test or assessing its
oracle. Review the source revision and the exact behavior separately.
Never infer implementation of the whole contract, a run outcome or a gate
approval from either label.

## What a status means

Keep three dimensions independent: implementation stage, verification outcome,
and blocker. Do not collapse them into a percentage or pretend that a blocked
check makes the implementation absent.

| Dimension | Values and meaning |
| --- | --- |
| Implementation stage | `planned` means the work is identified, even if no fixture has been registered yet (the current baseline may be only a contract or design). `implemented` means the relevant engine behavior has reviewed implementation code in a named revision. |
| Run outcome | `pass`, `fail`, `incomplete`, `unsupported`, `not_applicable`, or `skipped`. `fail` means the assertion ran and contradicted its oracle; `skipped` means it did not run and is never a pass. |
| Blocker | `none`, or a typed reason such as missing toolchain, capability, input, device, threshold, fixture, or owner decision. A blocker may coexist with `implemented` when verification cannot run. |

The report derives an effective status from these dimensions. For example,
`planned + no fixture + blocker:none` is still planned; `implemented + no run`
is implemented but unverified; `implemented + blocker:missing-device` is
implemented and blocked for verification; and `implemented + pass` is
`verified` only when all mandatory scope fields and every required assertion
pass. A run failure is not relabelled blocked, and a skipped lane is not
silently treated as passing. A broader target, backend, version, or profile
is never qualified by a narrower verified tuple.

| Effective status | Derivation |
| --- | --- |
| planned | No reviewed implementation reference; may have a design or registered fixture. |
| implemented | Reviewed implementation reference exists for the scope; no complete, compatible passing evidence yet. Failed run remains visible as fail. |
| verified | Implemented, all required applicable assertions/repetitions pass for the exact current claim tuple, artifacts retrievable, no unresolved required gate. |
| blocked | A named missing prerequisite prevents implementation or verification; retain underlying planned/implemented stage, blocker owner and next action. Does not hide a recorded failure. |

For a capability or milestone, report required counts and missing/failed/stale/blocked IDs alongside the label. An empty required set cannot qualify a capability; an explicitly excluded capability is shown as excluded/unsupported rather than verified.

The smallest claimable unit is a contract × fixture × profile. The capability registry is deliberately static requirements routing, not a runtime ledger; join it to future fixture manifests and implementation references plus immutable run records. Do not add status cells to the registry. An implementation claim requires a reviewed source revision/path and the contract scope it implements; a fixture or runner alone does not imply the engine behavior exists. A subsystem, release,
or project summary may aggregate only its child records and must retain the
most restrictive result. “All tests pass” is invalid unless the report names
the complete applicable set and proves that set was run.

## Scope is part of the claim

Evidence is valid only for its immutable claim tuple:

`(contract/fixture ID, fixture revision, project/source revision, engine and
toolchain revisions, content/build inputs, target profile, device/driver,
adapter/backend revision, capability declarations, seed/clock policy,
threshold/comparison rule, runner mode)`.

A **profile** names the target and its declared quality/capability envelope:
for example, a particular desktop device and driver, headless server mode, or
native versus remote canvas. It includes required and optional capabilities,
not merely a platform name. A result for one profile cannot qualify another;
an adapter extension cannot establish portable equivalence. If a required
profile field, input, threshold, or measurement lane is missing, the outcome
is `incomplete` (and the item may be `blocked` pending it).

The report must preserve the exact fixture manifest, source/content hashes,
configuration, environment fingerprint, logs, measurements, and artifacts.
Results are reproducible references, not assertions based on the current
checkout or a screenshot with no provenance.

## Optional and unsupported capability

The manifest declares each capability as `required`, `optional`, or
`excluded`. A missing required capability blocks the claim. An optional
capability may produce an explicit fallback and still pass the narrower
profile, but the report must state the fallback and cannot advertise the
optional behavior. `unsupported` means the profile deliberately does not
provide that capability; it is not a successful substitute for a required
test and cannot be used to claim general support. `not_applicable` is allowed
only when the manifest explains why the assertion is outside this profile.

Examples include network correction, streaming, hot reload, native windows,
GPU timing, and visual capture. These are separate lanes until a profile
declares them required and the corresponding evidence exists. A narrower
vertical slice may pass while the full general-purpose claim remains
`planned` or `blocked`.

## Evidence record

For [covered workflows](../AGENTS.md#model-based-testing), declare what
each [test](../docs/architecture/tooling/verification-design.md#choosing-a-test)
can establish before running it. Keep raw verdicts and supporting records
in `artifacts` and counts in `metrics`. A tool result alone cannot
promote a capability.

| Evidence | Required record and interpretation |
| --- | --- |
| Property, differential or stateful sample | Pin input domain, generator, seeds, trial and shrink budgets, accepted, rejected and masked counts, required case hits and executed test IDs. `Sampled` supports only the declared sample. Require nonzero accepted trials, the agreed budget and all mandatory witnesses. |
| Exact model, temporal check or conformance | Record state abstraction, roots, invariants, offered invalid actions, fairness and deadlock rules, bounds, states, edges, depth and concrete projection. Require `Proved` for an exhaustive claim. `assert_ok` also accepts samples, so use `assert_proved` or inspect the verdict. Record separate implementation and model results. |
| Schedule or history | Retain actors, enabled sets, conflicts, scheduling and preemption bounds, schedule/step counts, actual call intervals, client order, replies and indeterminate calls as applicable. Limit a proof to that model or history. |
| Real process | Retain launch arguments, build and adapter identities, fresh fixture digest, peer ordering, restart/fault points, typed responses, exit status and independent observations. Follow the [scene-edit requirements](../docs/architecture/tooling/scene-edit-verification.md#reproduction-and-gates). |

Inspect the return from each `try_*` driver. An ignored verdict can leave
the test green. `Proof.Violated` and `ConcVerdict.Failed` fail the check.
Distinguish a broken harness from a product defect, and report expected
negative controls separately. `Bounded`, `Unknown`, a search without the
required coverage, all-rejected inputs, a refused test or missing evidence
leave the required claim incomplete. Record skips as skipped. A successful
command with missing cases cannot pass the gate. Check actual execution,
including cache use, and force fresh runs for qualification and replay.

### UI acceptance

Before claiming an editor change is complete, check appearance and behavior
separately. Report the backend, CLI and GUI independently. A successful
headless edit cannot establish what a person saw or could do in Rune.

1. **Define the comparison.** Find the exact contract ID in the
   [matrix](matrix.md) and read the owner's assertion and
   [approved scope](../docs/decisions-made/README.md). Follow its
   [design references](matrix.md#design-references) to the relevant
   [PNG or JPEG states and MP4 interactions](../docs/design/README.md), including
   shared clips. Record the IDs, edition, relevant time ranges and
   [approved comparison scope](../docs/design/revisions.md). A shared image
   needs distinct assertions. Keep alternatives out of the expected result.
   Specify what to compare and any allowed differences before the run.
   Flag missing references and exploratory details. A mockup adds no feature
   commitment, acceptance threshold or runtime evidence. For Sea Glass
   use the [five ledger checks](../docs/architecture/tooling/workspace-witnesses.md#ledger-checks)
   and the [later approvals](../docs/decisions-made/editor-workspaces.md#owner-clarifications).
   Treat each numbered comparison and each unillustrated requirement as
   a separate observation. Use a synthetic conflict and crash fixture.
2. **Reproduce each state.** Record the build and launch command, host and
   renderer, fixture and data revision, permissions, window and viewport
   dimensions, display scale, layout, camera, selection, settings and input
   steps. Use disposable data. Capture comparable screenshots of the running
   app at the initial, intermediate and final states, including surrounding
   controls. Record pointer or key, focus and caret, draft, geometry and
   visible feedback at each transition. Separate timestamps for input,
   acceptance and display. Identify
   offscreen captures and any [device checks](../tools/platform/README.md#manual-beta-checks)
   still needed.
3. **Compare and exercise.** Review each expected state beside its actual
   screenshot. Describe differences in layout, content, focus and feedback.
   Explain intentional deviations, link any decisions and keep unresolved
   gaps visible. Run [state and interaction tests](../editor/README.md#verification)
   through the transitions. Check the resulting UI and underlying state
   after success, cancellation, invalid input and failure or recovery as
   applicable. Interrupt an in-flight transition. Test keyboard, pointer
   and assistive input separately. Race a second writer, revoke access
   and reopen. Compare CLI reads, revisions, history and Undo where
   applicable. For local changes require zero game mutations. Verify
   [workspace geometry and focus](../docs/architecture/tooling/workspace-witnesses.md)
   on native windows. A model, offscreen image or semantic tree alone
   cannot prove OS behavior or platform accessibility. Assert what must
   stay unchanged on rejection.
4. **Record the result.** In [work.md](work.md), link the contract and design
   IDs to the run, screenshot comparisons and test results. Include expected
   and observed behavior, deviations, test names and outstanding checks.
   Keep earlier runs bound to their tested scope. Repeat expanded
   assertions on the current target before claiming completion.
   Retain captures, comparisons and test outputs with hashes in authorized
   storage outside Git. Share only redacted references. Exclude grants,
   endpoints, local paths, private project or player data and raw speech
   from shared evidence. For [process loss](../docs/architecture/tooling/draft-recovery.md#kill-and-reopen)
   record the last protected version, kill point, independent service
   outcome and disclosure checks. Never attach a checkpoint or retry key.

For [GUI-UX-009](matrix.md#gui-ux-009), compare the visible target
and scope with [41](../docs/design/README.md#agent-collaboration). Then
[correct the target](creator-workflows.md#point--tell), check the recipient's
view and confirm the instruction survives without a project edit. Deny
microphone access and complete the typed path. The screenshot alone cannot
show those transitions.

### Reproduce a failure

Keep the original and minimized inputs, human-readable action sequence,
test and assertion identity, failure kind, first divergence, seed, exact
command, tool versions and matching fixture/model/build hashes. Preserve
the replay token whenever emitted. Record any reduction limit. Restrict
raw evidence to authorized storage and redact shared reports.

| Witness | How to repeat it |
| --- | --- |
| Seeded runner test | Save original and reduced `bt1_` tokens separately. Use `blood test --replay '<token>'` with the exact test root and supported engine. Verify which witness the printed command selects. |
| Library tape | Save the campaign seed and the trial seed carried by the token separately. Route the token to the producing API. `TrialOptions.replay` runs one token and ignores fresh trials. `regress` runs saved cases before new trials. Use `Spec.replay_trace` for a compatible model, `replay_simulate` for a simulation or `LinearOptions.replay` with the original calls. Recheck the full history after replaying a subset. |
| Graph or schedule | Save the root and trace, edge or lasso (stem and cycle). For [publication schedules](../engine/schedule/publication_tests.blood) save the failure ID, shortest actor trace, enabled sets, conflicts and observed events. Rerun the pinned harness and verify the same failure. These witnesses use their own replay data. |
| Native process test | Save the action tape and token plus actual ordered interactions. Reconstruct on a clean project and backend for every candidate. Require identical failure identity and first divergent state on replay. |
| Engine run | Follow the [tick and checkpoint contract](../docs/architecture/tooling/verification-design.md#replay-and-determinism-contract). Model choices alone cannot reconstruct a game. |

Check the suite and build explicitly. The shared `bt1_` prefix identifies
a format. Use the original compiler for historical tokens. Blood 0.0.26
[compresses consecutive zeros](https://github.com/anomalyco/blood/blob/v0.0.26/std/tape.blood#L479-L542).
When updating a regression, preserve its suite, seed, decoded actions and
failure identity, and record the old and new token separately.
Each driver has its own replay command or API. Reject missing,
incompatible, unconsumed or drifted inputs. Reproduce on the original
build before checking the fix. Keep a failing run even when
a later attempt passes. Re-run the relevant qualified tests on every
covered change.

### Record format

Automation should emit one immutable JSON record per contract/fixture/profile attempt (a runner may emit several records sharing a run ID) and a summary linking them. A fixture manifest must first name the exact contract IDs, definition digests, profile ID/revision and required/optional/excluded lanes, initial/expected state and assertions, dependencies, inputs, runner command and expected artifacts. A release/milestone gate manifest locks its complete required fixture set before execution; do not derive required coverage from which runs happen to exist. No actual fixture manifest is registered here. The following is the minimum shape; additional
tool-specific fields are permitted under `metrics` and `artifacts`.

The [matrix](matrix.md) digest covers extracted owner definitions. It does
not follow links into fixture instructions or hash every prerequisite.
Pin the actual cases, linked procedure revisions and expected outputs in the
fixture manifest. A changed procedure requires review and a new fixture
revision even if the inventory digest is unchanged.

```json
{
  "schema": "ichor.evidence/v1",
  "record_id": "example-only/VER-REPLAY-001/attempt-1",
  "run_id": "example-only",
  "contract_definition_digest": "sha256:...",
  "item_id": "VER-REPLAY-001",
  "item_kind": "contract",
  "gate_manifest_digest": "sha256:...",
  "owner_source": "docs/architecture/tooling/verification-design.md",
  "implementation_ref": {"revision": "git:...", "path": "example-only"},
  "fixture_manifest_digest": "sha256:...",
  "profile_manifest_digest": "sha256:...",
  "attempt": 1,
  "assertions": [{"id": "example-oracle", "outcome": "pass"}],
  "fixture": {"id": "room-v1", "revision": "sha256:..."},
  "implementation_stage": "implemented",
  "blocker": "none",
  "outcome": "pass",
  "claim": {"scope": "headless", "profile": "example-headless", "profile_revision": "sha256:...",
            "required_capabilities": ["fixed_clock"],
            "optional_capabilities": ["offscreen_capture"], "excluded_capabilities": ["native_window"],
            "selected_fallbacks": []},
  "inputs": {"project_revision": "git:...", "engine_revision": "git:...",
             "fixture_revision": "sha256:...", "build_config": "debug-q1",
             "toolchain": "blood:...", "backend": "...", "adapter_revision": "git:...",
             "build_artifact": "sha256:...",
             "content": ["sha256:..."], "seed": 7, "clock": "fixed:60hz"},
  "environment": {"locale": "C", "timezone": "UTC", "device": "...", "driver": "...", "os": "...", "fingerprint": "sha256:..."},
  "comparison": {"rule": "exact semantic events", "threshold": "manifest:..."},
  "runner": {"lock_digest": "sha256:...", "mode": "ci", "job": "...", "command": "...", "started_at": "...", "ended_at": "..."},
  "artifacts": [{"kind": "log", "retention_verified": true, "uri": "...", "sha256": "..."},
                {"kind": "manifest", "retention_verified": true, "uri": "...", "sha256": "..."}],
  "metrics": {},
  "owner": "team-or-handle",
  "supersedes": null,
  "notes": ""
}
```

`verified` is derived only when the record has `outcome: pass`, complete
mandatory provenance (including device/driver where the profile requires it),
and all required assertions pass. A report must retain negative results and
typed diagnostics, including no-change assertions, expected rejections, and
the distinction between `fail` and `skipped`. Never manufacture a pass from a
green process exit code when the runner skipped a required lane. The JSON above
is illustrative schema documentation only; it does not imply that this
automation exists.

## Stale results and historical passes

A historical pass remains useful evidence for the exact tuple that produced
it. Run records are immutable: if source, fixture, toolchain, content, device,
adapter, threshold, or profile inputs change, do not edit the old record. The report derives current or stale (and unavailable when retained artifacts expire or cannot be verified) by
comparing that record's immutable claim tuple with the current manifest. A
stale pass is still a pass for its historical tuple, but it does not satisfy a
current claim. The summary must show both the last verified revision and the current status
(`planned`, `implemented`, `blocked`, or awaiting rerun). A pinned export or
replay may intentionally finish with a stale marker; it must never masquerade
as the current artifact.

## CI and report workflow

The intended automation is:

1. **Register.** Land the versioned manifest before execution: IDs, fixture
   revisions, profiles, capabilities, inputs, thresholds, owner, and expected
   artifacts. Changes to a fixture or threshold create a new revision.
2. **Run.** Resolve the manifest without silently changing seed, quality,
   workload, profile, or fallback. Capture logs and artifacts even on failure.
3. **Validate.** A report checker rejects missing provenance, undeclared
   capabilities, skipped required lanes, mutable artifact references, and
   contradictory statuses. It emits the record schema above.
4. **Publish.** Store records immutably and generate a human-readable report
   grouped by item, scope/profile, outcome, derived freshness, implementation
   stage, and blocker. Link the exact job, manifest, log, and artifact hashes.
5. **Gate.** Required CI checks consume only current records for the declared
   profile. `fail`, `incomplete`, stale evidence, missing thresholds, and
   required `unsupported` cells fail or block that gate. Optional lanes are
   displayed separately and never inflate the pass count.
6. **Refresh.** Run on relevant changes and on a scheduled cadence for
   environment-sensitive evidence. Derive supersession/staleness in the
   report; never rewrite or mutate history. A summary may report “last
   verified” while clearly showing that no current run exists.

This qualification workflow is proposed. [Blood CI](../tools/ci/README.md#when-checks-run)
already runs executable checks. Its [build observations](work.md#continuous-builds)
do not supply an approved gate manifest or a complete record for every
contract, fixture and profile. Apply the [status rules](#what-a-status-means)
only to the scope with retrievable evidence.

## Human and agent maintenance

The owner maintains the manifest and interpretation; humans review scope,
thresholds, blockers, and changes to claims. Agents may generate records,
diagnostics, and summaries through the same schema, but may not promote an
item merely because code was edited, a command exited zero, or a design review
approved it. Every generated record must identify the runner and source
revision. Historical records are append-only: corrections supersede a record
and explain the correction; they do not erase a failure or alter its inputs.

Store authored fixture/profile/milestone-gate manifests with implementation when available; store bulky logs/captures outside Git in a retention-managed evidence location, retaining immutable manifest and content-hash references. Raw JUnit/XML or equivalent reports are inputs, not the complete Ichor evidence record. A missing/expired required artifact makes the current claim incomplete even if an old CI badge was green. For overlapping attempts of the same immutable tuple, keep failures and retries; a later pass can satisfy a predeclared rerun policy but cannot silently erase flakiness or replace a required repetition.

Reviewers should ask: what exact claim passed, on which profile, with which
required capabilities, and can another runner retrieve the evidence? If any
answer is missing, retain `incomplete`/`blocked` rather than implying progress.

## Decisions and probes

Evidence supports a decision; it does not silently make one. Link records to
the relevant question, decision record, contract ID, or decision-queue exit
condition. An accepted decision remains authoritative until a new decision
record supersedes it. A proposed design or a passing third-party comparison
does not select a dependency or backend by implication.

Blood qualification probes `B-01`–`B-08` are their own evidence lane. A probe
may unblock a language/toolchain claim or block an implementation choice, but
conceptual engine contracts do not count as probe results. Record the actual
compiler, ABI, ownership, module, device, and runtime observations with the
same provenance rules. Until those probes and the relevant target evidence
run, keep native reload, ABI/FFI, packaging, concurrency, and platform claims
explicitly `planned` or `blocked`.

This ledger is a reporting contract, not a promise that any optional feature,
platform, backend, or release profile will be supported.

Gate manifests must lock exact candidate dispositions, prerequisite assertion
IDs, the complete required fixture set and required repetition counts. Every
attempt identifies its gate manifest digest, owner/definition digest, reviewed
implementation reference (revision/path), fixture/profile manifest digests,
runner and toolchain lock, environment fingerprint including locale/timezone,
attempt sequence, individual assertion results, artifact hashes and retention
verification. For non-engine evidence distinguish decision, Blood and
qualification records from contract results; never count approval/probe
evidence as an engine contract pass. Missing required assertions, repetitions
or artifacts are incomplete. A gate approval references the exact manifest and
profile digests, reviewer, timestamp and decision; a stale approval cannot pass
a changed gate.
