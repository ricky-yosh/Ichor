# Platform qualification and integration gates

**Proposed for review.** See [platform overview](platforms.md), [delivery research](../../research/subsystems/delivery/platforms.md), and [Blood evidence](../../research/blood.md). No platform, SDK, or dependency is approved here. Primary references below are evaluation leads; this research pass could not retrieve external documents afresh.

## Approaches

| Precedent | What to evaluate | Tradeoff |
| --- | --- | --- |
| [SDL platform matrix](https://github.com/libsdl-org/SDL/blob/main/docs/README-platforms.md) | Shared device/window boundary with explicitly tested targets | Reduces integration duplication; coverage and native feature access differ by target |
| [Emscripten porting guide](https://emscripten.org/docs/porting/) | Browser lifecycle, asynchronous I/O, threading and packaging constraints | Portable source does not imply native threading or blocking I/O semantics |
| [WebGPU specification: limits and features](https://www.w3.org/TR/webgpu/#limits) | Query capabilities rather than assume uniform hardware | Portable baseline constrains features; optional tiers increase test combinations |
| [Godot dedicated server export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html) | Headless packages without visual resources | Less memory and storage; target-specific content stripping needs validation |
| [CMake presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html) | Versioned configuration and explicit toolchain selection | Reproducible inputs are necessary, but not sufficient for reproducible binaries |

Prefer a build-time declared capability profile plus actual runtime capability negotiation. Evaluate portable GPU and device abstraction, native adapters, and WebAssembly/browser targets separately. Emerging web graphics capabilities are a qualification opportunity rather than proof of parity. Proprietary console access, certification, signing and storefront requirements need authorized SDK access and hardware; don't infer compatibility from third-party claims.

## Qualification ladder

| Level | Required recorded evidence |
| --- | --- |
| Q0 candidate | Target OS/device class, SDK access, ABI and toolchain availability |
| Q1 compile | Minimal Blood build, link, launch, structured diagnostics and package manifest |
| Q2 service | Window/lifecycle (if applicable), input, file access, clocks, GPU/audio, networking, threading; each required service passes its probe |
| Q3 engine contract | Required adapter contracts, 2D/3D fixtures, headless command path, content import/cook/load, device loss and shutdown |
| Q4 product | Representative hardware performance budgets, install/update/uninstall, suspend/resume where applicable, release packaging, supported driver/OS matrix and documented limitations |

Keep results scoped to a profile revision, toolchain and adapter versions, device/driver, build flags and fixture revision. A headless server profile needn't provide a presentation device; a rendered offscreen test profile needs a working GPU or explicitly qualified software adapter. Required missing capabilities fail before gameplay; optional fallbacks must be declared and observable.

Qualification status is separate from adapter portability: `qualified` means the declared profile passed all required gates; `qualified-single-adapter` means it passed with one adapter and makes no multi-adapter portability claim; `incomplete` means required evidence or a required lane is unavailable; `unsupported` is valid only for a capability explicitly excluded by the profile and must be observable; `failed` means a required check ran and did not pass. A missing comparison must never be converted into a pass.

The Blood prerequisites are the stable probes [B-01–B-08](../../research/blood.md#proposed-qualification-probes). B-01 is required for Q1, B-07 for Q2, and B-02–B-06 plus B-08 are required for the Q3/Q4 claims that depend on ownership, FFI, concurrency, schemas, modules, profiling, or numeric behavior. Record each probe result and artifact in the profile manifest; an `incomplete` prerequisite blocks the dependent qualification claim.

## Future contract tests

| ID | Check |
| --- | --- |
| QUAL-01 | Export fails with an actionable report when a required capability or toolchain is missing; no artifact is claimed qualified. |
| QUAL-02 | Runtime negotiates device capabilities against the package manifest and names the selected optional fallback. |
| QUAL-03 | For a profile with multiple declared adapters, the same portable fixture runs on each and backend-specific capabilities are independently tested. A single-adapter profile may be `qualified-single-adapter` only after the portable fixture passes; it cannot claim adapter portability, and an unavailable comparison is recorded as `incomplete` for any portability claim. |
| QUAL-04 | Headless package executes a fixed-tick test without a display/audio device; source assets excluded by its profile are not demanded. |
| QUAL-05 | Inject a supported device-loss/reset event; verify renderer/audio resources recreate or fail gracefully, report the loss, and never expose stale handles. |
| QUAL-06 | Exercise orderly shutdown and partial-initialization unwind; verify adapters release resources, cancel callbacks, and leave no live service handles. |
| QUAL-07 | Interrupt and resume each supported lifecycle transition; verify resources recreate or fail gracefully without stale handles. |
| QUAL-08 | Build twice from the same recorded inputs and compare a declared normalized runnable artifact/package manifest plus artifact/content hashes. The profile manifest lists the exact permitted nondeterministic fields; any other difference is `failed`, and missing inputs or unverifiable differences are `incomplete`, not pass. |
| QUAL-09 | For a release profile, install, update, rollback/update-failure, and uninstall the artifact; verify launch, retained user data policy, and absence of undeclared files. Record the supported driver/OS matrix and its results. |

**Unresolved:** first target/device class, mobile lifecycle minimums, portable capability baseline, platform adapter ownership, signing and release policy, maintenance budget. See [target-device question](../../open-questions/scope/target-device.md). Advance profiles only when the corresponding Blood gate and tests pass.

For primary excerpts retrieved after drafting and the scope of those checks, see the [architecture evidence register](../../research/architecture-evidence.md).
