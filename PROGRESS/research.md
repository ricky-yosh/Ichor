# Progress research: engine milestones and qualification

**Status: proposal and evidence notes only (9 December 2026).** This page does
not claim that Ichor, Blood, or any candidate backend is implemented. The
upstream references below were fetched through the GitHub connector. The SHA
shown for each file is the Git *blob* SHA returned by the connector; it is not a
commit SHA and must not be used as a revision of the whole repository.

## What mature projects make observable

The useful comparison is not feature-count marketing. A project is ready for a
small, supportable release when a user can reproduce the complete path from
source to a running game, and the project can prove that path on its declared
targets.

| Capability | Bevy | Godot | Fyrox | O3DE | Ichor consequence |
|---|---|---|---|---|---|
| 2D/3D runtime scope | README states a complete 2D/3D feature goal, while explicitly warning it remains early-stage | README describes a feature-packed cross-platform 2D/3D engine | README calls it a production-ready general-purpose 2D/3D engine | README describes a multi-platform 3D engine | Keep Ichor’s general 2D/3D goal, but make support a qualified profile rather than a slogan |
| Authoring path | Rust API, examples, Quick Start, generated docs | Unified editor, class reference, demos, binary exports | Scene editor, book, browser demos | Project/editor/game launcher and asset processor | First vertical slice needs a CLI/code-first project and one inspectable sample; GUI parity can follow |
| Build and target evidence | CI workflow runs metadata checks, build/test matrix on Windows/Linux/macOS, lint and Miri jobs | Public README points to per-platform build instructions and export templates | CI runs workspace tests on Windows/Linux/macOS, wasm build, format, clippy, docs and project-template lanes | README gives CMake, package cache, registration, project and editor/game build commands | Record commands, toolchain, target and artifacts; do not call an unrun target supported |
| Extensibility | Modular Cargo features and plugins are explicit design goals | Engine/editor and project workflows are documented, but this README is not an API contract | Cargo features/backends and project template are tested in CI | Engine/project split and asset processor are explicit in setup | Specify one stable engine boundary first; defer ABI/dynamic plugins until Blood evidence exists |
| Release/community signals | Open-source license, migration guides and regular breaking releases; warning remains material | Long-running open-source project, export templates, docs and demos | CI/docs/book plus production-ready claim | Roadmap, project tracking and source build setup | A release lane needs migration, provenance and retained CI evidence, not just a version number |

### Retrieved primary sources

* Bevy [`README.md`](https://github.com/bevyengine/bevy/blob/main/README.md), blob `f7642983953bc5028424231fb75f182637bcd4ee`; and [`.github/workflows/ci.yml`](https://github.com/bevyengine/bevy/blob/main/.github/workflows/ci.yml), blob `2387357bd24c8ca0024deba4586896c50ac75e00`.
* Godot [`README.md`](https://github.com/godotengine/godot/blob/master/README.md), blob `aa4bc5f484dbf486a2bd7f1773fdc7ec97f210e1`; and the [Godot Improvement Proposals README](https://github.com/godotengine/godot-proposals/blob/master/README.md), blob `82d278a852e94334263c527085f22f068be522f7`. The guessed Godot engine workflow path was not found, so no CI claim is attributed to it.
* Fyrox [`README.md`](https://github.com/FyroxEngine/Fyrox/blob/master/README.md), blob `6c3432536d3f2d2d220c4aeb02b249e5b24dd2e6`; and [`.github/workflows/ci.yml`](https://github.com/FyroxEngine/Fyrox/blob/master/.github/workflows/ci.yml), blob `0c326bf23dbb98e66e3dba0f1332c4cb679e3ec6`.
* O3DE [`README.md`](https://github.com/o3de/o3de/blob/development/README.md), blob `8950cc837f81b19b5a7c15f3ec86e761dbfd5f4b`. Its README links the public roadmap/project tracker; the guessed workflow path was not found, so setup and roadmap claims are limited to that fetched README.

## Large-project and evidence precedents

| Retrieved primary source | Useful pattern / limit |
| --- | --- |
| [Kubernetes KEP process](https://github.com/kubernetes/enhancements/blob/master/keps/README.md) (blob `8b58e1eae2fee910a6807c45e87881e48fd12b08`) and [KEP template](https://github.com/kubernetes/enhancements/blob/master/keps/NNNN-kep-template/README.md) (blob `d7d230223518a9982a6d8f717b285d3e76a2c45b`) | Structured enhancement record, reviewers, test plan and graduation criteria; adopting its full governance would be unnecessary overhead for Ichor. |
| [MADR minimal template](https://github.com/adr/madr/blob/develop/template/adr-template-minimal.md) (blob `33b1636f3fc2bb09c3d3f6ae0dc825b701f8e9bd`) | Scoped problem, alternatives, chosen outcome and consequences. Ichor already has decision records; link them rather than fork an ADR system. |
| [pytest JUnit XML output](https://github.com/pytest-dev/pytest/blob/main/doc/en/how-to/output.rst) (blob `7ea5091fe34f873535da54547c3ca9b16b0866ec`) | Machine-readable test output for CI, including test timing conventions; standard report alone does not bind fixture/profile, artifact hashes or acceptance criterion provenance. |
| [GitHub Actions artifact retention](https://github.com/github/docs/blob/main/content/actions/how-tos/manage-workflow-runs/download-workflow-artifacts.md) (blob `26506226c3ead75483bddb8e7b768f4d1bfa6842`) | Logs/artifacts may expire; retain release evidence outside transient job URLs when needed. No requirement to choose this CI platform. |

A requirements traceability matrix establishes which acceptance definitions cover a requirement, not whether those definitions ran. A profile/capability matrix adds the environment and supported/optional/excluded lanes. A dependency DAG exposes blocked work and critical prerequisites; it cannot prove a passing assertion. ADRs capture why a choice was accepted, while automated reports establish what actually happened. Keep these concerns connected by IDs rather than duplicating their prose.

## Milestones and tracking alternatives

The upstream projects demonstrate complementary tracking patterns: Bevy’s
README points to news and plans while its CI turns checks into machine results;
Godot’s proposal repository separates ideas, detailed proposal issues, and
maintainer evaluation; O3DE’s README links a roadmap and a project tracker.
These are process precedents, not claims that any one project has the same
requirements as Ichor.

Three ways to track Ichor progress were compared:

1. **Issue board/manual roadmap.** Easy to start and good for ownership, but
   status becomes prose and cannot prove that every capability has evidence.
2. **Requirements plus ADR registry.** Better traceability from decision to
   contract and review, but still requires manual synchronization with runs and
   artifacts.
3. **Generated evidence/profile matrix with a dependency DAG.** A fixture
   manifest emits status rows, artifact links, prerequisite edges and profile
   summaries. It costs a small schema/runner up front, but prevents “done” from
   meaning merely “ticket closed” and makes unsupported versus incomplete
   visible.

**Recommendation: option 3, with options 1–2 as human-facing views.** The
minimal progress design is a versioned manifest plus a deterministic report
generator. Start with one headless-capable fixture: project manifest → fixed
clock world → one typed entity edit via JSON-RPC → deterministic snapshot →
offscreen frame/checksum → save/reload. Keep each row linked to its owning
contract, prerequisite IDs, exact command, environment fingerprint and retained
artifacts. This recommendation concerns progress tracking only; it does not
select an engine, physics/renderer/audio dependency, ABI, or plugin policy.

The actual proposed sequence is in [milestones](milestones.md). The [capability registry](capabilities.json) is the narrow machine-readable traceability matrix; [evidence](evidence.md) defines the derived profile/readiness view. Neither is a second roadmap or an executable engine.

Milestones are evidence gates, not feature promises. A source link, CI badge, or generated screenshot alone cannot establish a passing cell; the runner must retain exact inputs, environment fingerprint, logs and output digests.
