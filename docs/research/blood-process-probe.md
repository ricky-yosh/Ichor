# Can Blood shrink a failure in another process?

**Historical tool experiment for [Blood v0.0.19](blood-verification.md#crossing-a-process-boundary).**
For Ichor regressions use the [two-client harness](../../verification/README.md)
and [replay instructions](../../verification/README.md#replay).

This small check uses a native test with an explicit tape. A fresh
`/bin/sh` child processes each valid sequence. The parent predicts the
revision independently. In the faulty child, applying a stale plan advances
the revision. The control leaves it alone.

The original run used the [archived setup](https://github.com/ricky-yosh/Ichor/blob/d891aebac6355c15b54fa027db44e7ffa3582dac/docs/research/blood-setup.md)
and copied those sources to a temporary workspace outside Ichor. The
example below uses the earlier cursor API. For the current API see
[process verification](blood-verification.md#crossing-a-process-boundary).

```sh
scratch=$(mktemp -d)
cd "$scratch"
mkdir pkg probe
cp -R "$work/blood/std" .
cp -R "$work/blood/pkg/verify" pkg/
echo 'Workspace { members: ["std", "pkg/verify", "probe"] }' > workspace.blood
echo 'Package { name: "probe", deps: [Dep { name: "verify" }] }' > probe/package.blood
```

Save this as `probe/process_tests.blood`. The first draw is a length.
The remaining values encode no-op (0), plan (1), write (2) and apply (3).
The sequence is deliberately fixed to test reduction and replay.

```blood
namespace probe

test "process reduction" {
    provide { std.sys.Host } {
        let cursor = verify.ShrinkCursor.new(std.Tape.replaying_strict([6, 0, 1, 0, 2, 0, 3]), 128)
        let replay = false
        let control = false
        loop {
            let next = cursor.next_candidate()
            let draws: Vec<u64> = []
            if next is .Some(cand) {
                draws = cand.draws.clone()
            } else {
                let tok = std.tape.replay_token("process", 0, cursor.best().draws)
                assert tok == "bt1_7_process_0_3_1_2_3"
                let saved = std.tape.decode_token(tok)?
                assert saved.suite == "process" && saved.seed == 0
                draws = saved.draws.clone()
                control = replay
                replay = true
            }
            let tape = std.Tape.replaying_strict(draws)
            tape.set_draw_limit(7)
            let cmd = std.sys.command("/bin/sh")
            std.sys.timeout(mut cmd, 2000000000)
            std.sys.arg(mut cmd, "-c")
            std.sys.arg(mut cmd, r"rev=0; plan=-1
for action; do
    case $action in
        1) plan=$rev ;;
        2) rev=$((rev+1)) ;;
        3) if [ $plan -ge 0 ] && [ $plan -lt $rev ]; then
               if [ $0 = bug ]; then rev=$((rev+1)); fi
               break
           fi ;;
    esac
done
echo $rev")
            std.sys.arg(mut cmd, if control { "fixed" } else { "bug" })
            let n = tape.pick(7)
            let expected: u64 = 0
            let plan: Option<u64> = .None
            let stale = false
            for i in 0..n {
                let at = tape.at
                let a = tape.pick(4)
                tape.mark(0, at)
                if !stale {
                    if a == 1 { plan = .Some(expected) }
                    if a == 2 { expected += 1 }
                    if a == 3 && plan is .Some(v) && v < expected { stale = true }
                }
                std.sys.arg(mut cmd, "$a")
            }
            if tape.rejected || tape.draw_limit_triggered || tape.bad is .Some(_) || tape.at != draws.len() {
                assert !replay
                cursor.record_reject()
                continue
            }
            let out = std.sys.run_bytes(cmd, 256)?
            assert out.status is .Code { code: 0 }
            assert !out.timed_out && !out.truncated && out.stderr.len() == 0
            let msg = std.text.from_utf8(out.stdout)?
            if control { assert stale && msg == "$expected\n"; break () }
            let hit = stale && msg == "${expected + 1}\n"
            if replay { assert hit; continue }
            if hit {
                let _ = cursor.record_tape(move tape)
            } else {
                assert msg == "$expected\n"
                cursor.record_reject()
            }
        }
        assert cursor.stats().accepted > 0
    }
}
```

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test probe/ --engine native
blood check probe/
blood lint probe/
```

One test passed on macOS arm64. It requires the reduced tape
`[3, 1, 2, 3]` and replays its token against both children. The faulty
child returns revision 2 and the control returns 1.

We changed one condition at a time to check the test itself. Removing
the fault prevented reduction. Applying the fault to both children
failed the control. Changing the suite failed the token comparison.
Expecting the wrong revision delta failed the state comparison.
Each returned exit 1. Restoring the example passed `blood test`,
`blood check` and `blood lint`.

This probe checks a single final value. The [Ichor fixture](../architecture/tooling/scene-edit-verification.md)
requires independent observations after every operation.
