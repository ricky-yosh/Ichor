# Debug one authored frame or scene tick

Use a disposable development server with an explicitly trusted source directory.
The project owner must build and activate a development profile first.
Use `ichor-debug --endpoint "$session/debug.grant" --json` for these commands.
The debug grant works only on this local development server.

1. Call `debug.source.status` with `{"project_id":"p-demo"}`. Copy the returned
   `source_digest`, `build_digest` and numeric `source_id` for `src/game.blood`.
2. Call `debug.source.breakpoint` with the project ID, both digests, the source ID
   and `"line":4` to stop inside the starter's `game.advance`. A new binding
   replaces the previous breakpoint. Binding requires an exact executable line.
3. Call `debug.source.run` with the project ID, both digests,
   `"frame":{"tick":0,"x":0,"y":0,"action":1}` and
   `"actions":["inspect","step","continue"]`.
   The first stop is the launch breakpoint. Up to eight following actions run
   in that same child. Step advances a source line. It leaves world ticks and
   ordinary replay untouched. A paused result is a snapshot. Each run closes
   its child before returning, including when the plan ends at a pause.
4. Call `debug.source.clear` with the project ID. Status retains the last 64
   debug events for the same writer and profile without retaining locals or frame inputs.

For a Scene@2 project, bind a line inside a registered system. Pass the
`authored.game` object from your authorized run snapshot as `game` and a
numeric input such as `"code":1`. Omit `frame`. The debugger checks the scene,
state schema, and input against the selected descriptor. Each debug child
receives a private copy on standard input. Its proposed effects are discarded.
A mismatched API returns `debug.input_version`. Never give the debugger
another player's private state.

The local host needs `/usr/bin/lldb` with its Python API and permission to launch
its own child. Each request uses a private LLDB debugger and its listener, so
the LLDB command-line event thread cannot consume the same process stops.
Keep startup files, symbol-file scripts and inherited child environment disabled.

A sandboxed macOS probe on this host returned `debug.launch_failed`.
The authorized native check bound, stopped, inspected the stack, stepped and
continued successfully. Missing tools return `debug.unavailable`. A launch
rejected by the platform can return `debug.launch_denied`. No host security
settings need to change for the API to handle these outcomes.

Each stop reports up to eight Blood stack locations and eight numeric or
boolean locals when the compiler provides their typed debug records. Blood
0.0.19 on the tested macOS arm64 starter produced line records without local
variable records, so `locals_status` was `unavailable`. An unavailable value
with an emitted scalar record can report `optimized_out`. Release profiles
are refused as `debug.optimized`.

Run the focused server smoke check with `ICHOR_BIN_DIR` pointing to the four
server and CLI binaries. The test repeats the launch on the same binding and
compares the complete stop sequence and source stack. Full CI sets
`ICHOR_REQUIRE_SOURCE_DEBUG=1` so an unavailable or denied host fails the check.

```sh
ICHOR_BIN_DIR=build ICHOR_REQUIRE_SOURCE_DEBUG=1 python3 tests/source_debug/check.py -v
```
