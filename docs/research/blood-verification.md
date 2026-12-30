# What Blood can verify

Use [Blood 0.0.26](blood-setup.md) with the matching, test-only
[`pkg/verify`](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/verify).
The [scene pilot](../../verification/README.md) and [integration checks](../../integration/README.md)
exercise the actual service. See the [runner decision](#does-tear-add-a-required-observation)
for the earlier Tear comparison.

## What the release actually does

| Question | Released mechanism | Limit that changes the test |
| --- | --- | --- |
| Can generated input break an invariant or disagree with a reference? | Seeded `std.Tape` tests, [property checks](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/pbt.blood) and [differential comparison](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/compare.blood) shrink failures. | Sampling needs accepted trials and the required cases. [Reachability checks](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/reach.blood) can expose a never-exercised branch. |
| Which sequences fail? | [Campaigns and walks](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/model_judge.blood) sample transitions. [Breadth-first exploration](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/space.blood) finds shortest prefixes in a finite graph. [Liveness](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/liveness.blood) checks temporal properties under stated fairness. | Specify invariants, offered actions, initial states, deadlock policy and bounds. A walk treats a refused generated step as a fault. Model an expected typed refusal as a checked outcome or test it separately. |
| Does code implement the model? | [Conformance](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/conform.blood#L788-L815) resets and replays one shortest prefix per source state plus each offered edge, including explicit illegal actions. `refine_out` checks outputs on accepted transitions with a restorable implementation. | [Sut](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/conform.blood#L3-L29) has no process effect. `Refused` alone cannot distinguish error payloads. A single prefix can miss hidden state reached by another history. |
| Is an observed concurrent history consistent? | [Linearizability](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/linear.blood#L3-L30) searches serial orders respecting real time and client order, including indeterminate calls. | Include responses and preserve coupled state such as a shared project revision. A possible ordering cannot establish durability or resolve a lost acknowledgement. |
| Can an interleaving break a protocol? | Model each enabled actor as one action. [Exact exploration](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/space.blood) keeps the shortest violating prefix. | Include actor order in the state when the order matters. Replay relevant traces on the real pool. Model coverage depends on what the actions expose. |

[Verdicts](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/model.blood#L672-L682)
separate proof from bounds, sampling, violations and uncertainty.
[EXE-CONCUR-001](../../engine/schedule/publication_tests.blood) requires an
exhausted graph of seven states and six edges. It checks the shortest
`[1, 0, 2]` counterexample against an arrival-order fault and forces both
legal orders on the actual executor. [B-04](../../tools/qualification/checks/schedule_tests.blood)
checks the independent thread, barrier and cancellation controls.

## Reproduce the checks

Blood 0.0.26 separates discovery from execution. Run `blood test --list --json`
without `--engine`. Each listed choice has zero cases and no observation.
[CI](../../tools/ci/native/main.blood) checks the names against a separate native run
and requires all eight default seeds (0–7) for each registered seeded test
and one case for each ordinary test.

A [seeded test](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/testing.md#tests-and-assertions)
with a trailing `mut t: std.Tape` and no other inputs besides the seed can
run natively. Use the VM to shrink and replay taped failures. The
[B-01 probe](../../tools/qualification/runner/) checks the clean native run,
the planted failure on seed zero and the refusal of native taped replay.
It replays both original and reduced witnesses in the VM before and after
the fix. Follow [CI reproduction](../../tools/ci/README.md#reproduce-locally)
for B-01 through B-08. Keep the [0.0.23 results](../../PROGRESS/blood-runs.md#blood-0023-on-linux)
separate from runs on this pin.

Run the following from Ichor after fetching the locked packages.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood test engine/schedule/ -k EXE-CONCUR-001 --engine native --show-output
blood test dev/live/model_tests.blood --engine native
```

The [clock regression](../../dev/live/model_tests.blood) keeps campaign seed
15015 and asserts the separate [trial seed](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/verify/pbt.blood#L255-L268)
carried by each token. Replay the original and minimized cases against the
planted fault and clean control. Retain the recorded queue-before-Step case
even when the generated sequence changes.

## Crossing a process boundary

The [native harness](../../verification/pilot_tests.blood) feeds each proposal from
[`std.tape.ShrinkCursor`](https://github.com/anomalyco/blood/blob/v0.0.26/std/tape/shrink.blood#L94-L148)
to fresh clients and a fresh project. It accepts only the same first divergence.
Reproduce with [the pilot](../../verification/README.md#replay) and keep
[separate witnesses](../../PROGRESS/evidence.md#reproduce-a-failure).
The [earlier Mac runner counts and refusals](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-verification.md#reproduce-the-checks)
and [subprocess experiment](blood-process-probe.md) describe the earlier release.

## Does Tear add a required observation?

We reviewed [Tear v0.4.0](https://github.com/anomalyco/tear/releases/tag/v0.4.0)
at `5826b5cf4a0fd8bbbca91c3977c6ddde7ec1e434` from source. Its
[system engine](https://github.com/anomalyco/tear/blob/v0.4.0/crates/tear-mbt-core/src/system/mod.rs)
can control delivery and virtual time across participating hosts and
shrink the recorded scheduling streams as well as actions. Its
[process driver](https://github.com/anomalyco/tear/blob/v0.4.0/crates/tear-run/src/system/mod.rs)
speaks a separate protocol and can reuse warm hosts. The [documented
adapters](https://github.com/anomalyco/tear/blob/v0.4.0/web/book/src/content/docs/mbt/systems.mdx)
depend on routing the relevant effects through participating hosts. Neither a fresh
backend per trial nor control of arbitrary Blood processes follows from
starting the runner. We found no released Blood host in that tree and
did not run Tear against Ichor.

The [scene trial](../architecture/tooling/scene-edit-verification.md)
orders visible CLI calls. It needs independent reads, stream checks
and a witnessed backend fault. The ordinary harness
must supply these even with Tear. Restart, duplicate delivery, disconnect
and recovery can likewise be exercised at real boundaries with controlled
peers and barriers. No current fixture requires joint control of hidden
schedulers. The [original guidance](https://github.com/ricky-yosh/Ichor/pull/3)
and [pilot](https://github.com/ricky-yosh/Ichor/pull/4) proposed Tear.
The audited tree had no implemented Tear tests to migrate.
[PR #16](https://github.com/ricky-yosh/Ichor/pull/16) (`14c5001`)
adopted Blood for model testing. The Blood pilot retained the required
observations and retired the adapter plan and CI command.

Reconsider only for a named failure that depends, for example, on varying
a real peer's internal task order together with link delivery and timers.
First show the missing observation with Blood and ordinary integration.
Then demonstrate on the actual hosts that Tear uniquely reaches, shrinks
and repeats it with the same oracle, clean reset and a passing control.
Record the hosts, versions, overhead and removal condition. Keep only that
case in development and CI if justified. A simulated peer cannot qualify a
real external service.
