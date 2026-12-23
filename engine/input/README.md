# Play a private inventory session

Use a running project service and the ordinary CLI. The example uses the
initial demo project. For an existing project take the ID, revision and
content generation from its current snapshot.

```sh
player() {
    build/ichor --endpoint "$session/a.grant" --json "$@"
}
player player.start '{"project_id":"p-demo","expected_revision":0,"content_generation":"cg-1","locale":"en","surface":"inventory"}'
player player.inspect '{"project_id":"p-demo"}'
```

The current writer and profile own one run. Starting again replaces it.
The service discards runs at shutdown. It stores no player history in
project files. A new project revision or content generation requires a new
run. Use `ja` for Japanese and `terminal` for a rotated world panel.

Copy the returned `run_id` into `run`. Each step consumes one tick. Pass the
last observed `tick` as `expected_tick`. Retrying the same last step returns
its existing result. A run accepts up to 2,048 steps.

```sh
player player.step "{\"project_id\":\"p-demo\",\"run_id\":\"$run\",\"expected_tick\":0,\"event\":{\"kind\":\"press\",\"route\":\"keyboard\",\"control\":\"tab\"}}"
player player.step "{\"project_id\":\"p-demo\",\"run_id\":\"$run\",\"expected_tick\":1,\"event\":{\"kind\":\"press\",\"route\":\"controller\",\"control\":\"a\"}}"
player player.replay "{\"project_id\":\"p-demo\",\"run_id\":\"$run\"}"
```

The inventory opens with the potion stack selected. Tab focuses Use.
Confirm spends one potion and restores 25 health. Replay validates each
assigned frame, applies its recorded actions to a fresh game, compares
every outcome and checks the final input state. It leaves play unchanged.

The returned `events` list reports `item.used` or `player.wave` with
its tick, run-local ID and focus before and after the action. After
publishing a linked cue for that event, start a player run on the new
generation. With `audio.status` equal to `offline`, match each
`audio.intents[].event_id` and tick to the event within that run.
The intent gives sample timing. This endpoint sends no sample data
and plays no sound. Inspection, exact retries and replay check access
again without firing the event a second time.

The status is `none` for no event, `disabled` on the initial demo
generation and `unbound` for a missing published binding. If access to a
required asset ends or a cue cannot load, check `audio.error` under
`unavailable`. The confirmed gameplay action still stands.

| Event | Fields and behavior |
| --- | --- |
| `press`, `release` | Use a `route` and `control` from `bindings`. Keyboard Enter or controller A confirms and triggers Wave in gameplay. Escape or B closes. After closing, release confirm before pressing it again. Press `inventory` or `terminal` in gameplay to reopen. |
| `press`, `release` on `pointer` or `touch` | Send `control: "primary"`, current screen `instance`, and integer `x`, `y` inside a visible control's rectangle. Both ends must hit the same enabled control. |
| `activate` | Use `route` of `assistive` or `semantic`, the current screen `instance` and a `control` ID from `controls`. |
| `hide`, `disable`, `show` | Supply the current `instance` and `control` ID. Focus falls back to Close or clears when unavailable. |
| `block`, `unblock` | Send the terminal `instance` to add or remove a nearer opaque wall. |
| `disconnect`, `reconnect`, `blur`, `focus`, `suspend`, `resume` | Supply the virtual `route`. Loss neutralizes gameplay and cancels pointer capture. Held controls rearm after an observed release. |
| `idle` | Advance without a new input. Inspect `held`, `wave_held`, `actions` and `focus`. |

Run `blood test integration/input_tests.blood --engine native` against the
built CLI and server.
These virtual routes exercise semantic behavior. Physical devices,
rendered pointer alignment, text scaling and spoken screen-reader feedback
require separate manual checks.
