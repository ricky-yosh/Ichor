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

For beta development run targeted regressions and periodic end-to-end smoke
tests. Keep automated coverage for core behavior, data integrity, permissions
and player privacy. Use independent Luna review for significant architectural
changes and high-risk work. Routine changes need no extra review round.
Keep [edit atomicity and stale revisions](docs/architecture/tooling/scene-edit-verification.md)
as the model pilot. Run longer exploration and qualification on demand.
Defer physical displays, power loss, device-specific qualification and
extensive benchmarks to manual QA. Record these checks as outstanding.
Retain original and minimized actions, replay token or engine-specific
witness, exact command and pinned tool versions in the
[evidence workflow](PROGRESS/evidence.md#evidence-record). Report missing
coverage, skipped tests and replay drift explicitly.
