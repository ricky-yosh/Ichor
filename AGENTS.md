# Agent guidance

## Blood

For Blood work, start with the [toolchain setup](docs/research/blood-setup.md)
and read the installed skill at `~/.blood/default/share/skill/SKILL.md`.
Use `blood guide` for offline help.

## Model-based testing

Use `blood test` and the version-matched `pkg/verify` in development and CI.
Keep test dependencies, adapters, faults and traces out of shipped builds.
Use one model per workflow. Keep real CLI/JSON-RPC and external integration
checks wherever the observable behavior crosses a process boundary.
[Choose evidence by claim](docs/architecture/tooling/verification-design.md#choosing-a-test).
No Tear setup is required. See the [comparison](docs/research/blood-verification.md)
before proposing any additional runner.

Start with [edit atomicity and stale revisions](docs/architecture/tooling/scene-edit-verification.md).
Qualify each harness on its actual path. Once qualified, run the relevant
model, regression and integration checks on every covered stateful change.
Retain original and minimized actions, replay token or engine-specific
witness, exact command and pinned tool versions in the
[evidence workflow](PROGRESS/evidence.md#evidence-record). Report missing
coverage, skipped tests and replay drift explicitly.
