# Agent guidance

## Blood

For Blood work, start with the [toolchain setup](docs/research/blood-setup.md)
and read the installed skill at `~/.blood/default/share/skill/SKILL.md`.
Use `blood guide` for offline help.

## Model-based testing

[Anomaly Tear](https://github.com/anomalyco/tear) is the intended model-based
testing tool. Keep it in development and CI, out of the shipped runtime.
Plan headless tests against the real CLI or JSON-RPC; verify the runner once the
Blood toolchain is available rather than assuming native bindings. Once the
harness is verified, run the relevant Tear tests for changes to covered stateful
workflows and save the shrunk action sequence, replay token, and tool versions
for regressions.
Start with CLI edit atomicity and stale-revision handling. Record the results in
the [progress evidence workflow](PROGRESS/evidence.md).
