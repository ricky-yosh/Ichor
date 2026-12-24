# What Blood can verify

**Runner comparison · 22 December 2026.** The macOS arm64 experiments
below led to [Blood for model testing](../../AGENTS.md#model-based-testing)
and retirement of the [Tear proposal](#does-tear-add-a-required-observation).
Use the [two-client harness](../../verification/README.md) for Ichor scene
edits and [process checks](../../integration/README.md) for integration.
The examples below reproduce the original tool experiments.

## What the release actually does

We inspected [Blood v0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19)
at `2d107f137191b2c89b36998034017627a48fbf34`. The compiler includes
`blood test`. Use the matching source for [pkg/verify](https://github.com/anomalyco/blood/tree/v0.0.19/pkg/verify)
in the test workspace. Keep it outside the release dependency graph.

| Question | Released mechanism | Limit that changes the test |
| --- | --- | --- |
| Can generated input break an invariant or disagree with a reference? | Seeded `std.Tape` tests, [property checks](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/pbt.blood) and [differential comparison](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/compare.blood) shrink failures. | Sampling needs accepted trials and the required cases. [Reachability checks](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/reach.blood) can expose a never-exercised branch. |
| Which sequences fail? | [Campaigns and walks](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/model_judge.blood) sample transitions. [Breadth-first exploration](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/space.blood) finds shortest prefixes in a finite graph. [Liveness](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/liveness.blood) checks temporal properties under stated fairness. | Specify invariants, offered actions, initial states, deadlock policy and bounds. A walk treats a refused generated step as a fault. Model an expected typed refusal as a checked outcome or test it separately. |
| Does code implement the model? | [Conformance](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conform.blood#L264-L305) resets and replays one shortest prefix per source state plus each offered edge, including explicit illegal actions. `refine_out` checks outputs on accepted transitions with a restorable implementation. | [Sut](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conform.blood#L3-L29) has no process effect. `Refused` alone cannot distinguish error payloads. A single prefix can miss hidden state reached by another history. |
| Is an observed concurrent history consistent? | [Linearizability](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/linear.blood#L3-L30) searches serial orders respecting real time and client order, including indeterminate calls. | Include responses and preserve coupled state such as a shared project revision. A possible ordering cannot establish durability or resolve a lost acknowledgement. |
| Can an interleaving break a protocol? | [DFS and dynamic partial-order reduction](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conc.blood#L1-L13) replay deterministic choices. [SimHost](https://github.com/anomalyco/blood/blob/v0.0.19/std/sim/env.blood) supplies a virtual clock, network and disk faults. | Missing [conflicts or pending steps](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conc.blood#L550-L567) can hide bugs. Simulation uses a test process service. Actual threads, process loss and device behavior need their own runs. |

[Blood's verdict types](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/model.blood#L674-L704)
distinguish proof, sampling, a bound, a violation and uncertainty.
[Assertions](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/assert.blood#L45-L65)
decide which results can pass. Schedule exploration has its own
[verdict](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conc.blood#L121-L130)
and [choice reduction](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conc.blood#L796-L813).
Use a test-specific suite name instead of sharing library defaults.
A [tape token](https://github.com/anomalyco/blood/blob/v0.0.19/std/tape.blood#L459-L501)
encodes suite, seed and draws. Keep the code, inputs and replay API
alongside it as specified in the [ledger](../../PROGRESS/evidence.md#reproduce-a-failure).

## Reproduce the checks

We used an Apple M1, macOS 27.3.1, Apple Clang 21.0.0 and
`blood 0.0.19 (#54f5e63e, store vintage #c0ae8ad1)`. After the
[pinned setup](blood-setup.md), use its source checkout and a fresh store.

```sh
cd "$work/blood"
export BLOOD_NO_VERDICT_CACHE=1
blood test pkg/verify/ --all-reaching
blood test pkg/verify/ --all-reaching --engine native
blood test std/sim/ --all-reaching
```

Both verify runs selected and passed 330 tests each, with zero skips or
refusals. This includes a [correct and deliberately broken implementation](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/model_tests.blood#L519-L539)
and [concurrency models](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/conc_models_tests.blood).
The simulation run passed 131 and reported one [upstream skip](https://github.com/anomalyco/blood/blob/v0.0.19/std/sim/env_tests.blood#L852)
for concurrent tape access. Keep that gap visible.

Create a disposable package outside the Blood source tree.

```sh
cd "$work"
blood new probe
cd probe
```

Append this test to `main.blood`.

```blood
test "all rows fit" (seed: u64, mut random: std.Tape) {
    let rows = random.pick(1000)
    assert (rows / 25) * 25 >= rows
}
```

Run each command separately in `probe`. Expected failures exit 1.

```sh
blood test -k 'all rows fit' --seed 0
blood test --replay 'bt1_18_probe.all rows fit_0_535' --engine vm
blood test --replay 'bt1_18_probe.all rows fit_0_1' --engine vm
```

Seed 0 failed at 535 rows and shrank to 1. The printed rerun command
selected the original token. Explicit replay reproduced both failures.
After replacing `(rows / 25) * 25` with `((rows + 24) / 25) * 25` for
this bounded domain, the reduced replay and
`blood test -k 'all rows fit' --seeds 0:100` passed. An unexpected pass
against unchanged failing code needs investigation.

## Crossing a process boundary

[Runner selection](https://github.com/anomalyco/blood/blob/v0.0.19/compiler/runner/selected_test_exec.blood#L167-L192)
explains two observed refusals (exit 2). The tape parameter requires
the VM, so `blood test -k 'all rows fit' --seed 0 --engine native`
was refused. Real host effects require native execution. A test with
both a tape parameter and a `std.sys.run_bytes` call to `/bin/echo`
was also refused. A plain native test ran the same child successfully.

We also ran a disposable native test using
[the pull-based shrinker](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/verify/shrink.blood#L157-L174)
and [bounded child output](https://github.com/anomalyco/blood/blob/v0.0.19/std/sys/process/spawn.blood#L48-L82).
The [reproducer](blood-process-probe.md) launched a fresh shell for each
valid candidate. It reduced six actions to plan, write, apply and replayed the
planted stale acceptance from `bt1_7_process_0_3_1_2_3`. The control passed.
The test decoded the token itself. It demonstrated reduction across a
process boundary. Later [Ichor runs](../../PROGRESS/work.md#scene-edit-pilot)
exercised reset, two-client observation and fault isolation on the local
transport. See [continuous builds](../../PROGRESS/work.md#continuous-builds)
for the subsequent CI replay.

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
