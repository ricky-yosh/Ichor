# Subsystem dependency map

Read each row left to right. Dependencies are contracts a subsystem consumes
for the selected profile. Scope the device paths using the
[presentation modes](presentation/rendering.md#presentation-modes),
[audio service checks](service-contracts.md) and
[player UI checks](presentation/ui.md#evidence-by-profile).

| Subsystem | Depends on | Provides |
| --- | --- | --- |
| World / ECS | Scoped identity, component type descriptions | Entity lifetime, component queries, validated mutations |
| Scheduling | World access declarations, clocks, job execution | Ordered phases, ticks, safe points for edits |
| Extensibility | Module lifecycle and dependency declarations | Registration of types, systems, importers, and tool operations |
| Serialization | Type schemas, persistent IDs, migrations | Scene and save data, reference remapping |
| Platforms | Host capabilities and target SDKs | Files, windows, timers, devices, jobs, sockets |
| Assets | Platform I/O, format handlers, asset identity | Loaded handles, dependency graph, cooked content |
| Input | Platform events or test input, clocks | Actions and timestamped input for UI and simulation |
| Physics | World transforms, fixed-step schedule, collision assets | Contacts, queries, updated body poses |
| Animation | Clips, rigs, clocks, world properties | Sampled poses, root motion, events |
| Rendering | Presentation mode, assets, extracted scene and poses as needed, GPU or qualified software path for offscreen capture | Mode diagnostics, 2D/3D frames and captures where supported |
| Audio | World events, decoded or streamed assets and sample timing for mixing, device clock for live output | Command diagnostics, offline mix or device output |
| UI | Input and logical controls, layout, fonts, images and rendering for visual output | Interaction, focus and accessibility semantics, draw data for visual profiles |
| Networking | Transport, tick policy, identity mapping, serialization | Replication and reconciliation |
| Scripting | Type and operation contracts, module lifecycle, schedule | Game-defined behavior and extension hooks |
| Tooling | Discoverable schemas, session authority, revisions, scheduler | Headless authoring, tests, diagnostics, synchronized GUI |
| Distribution | Compiler and target SDK, assets, plugin manifest, build settings | Validated target packages and build reports |

**Two boundaries worth tracing.** Animation can drive a kinematic body while physics drives a ragdoll. The schedule needs an explicit transform owner in each phase. Tooling can register plugin-defined commands while plugins contribute new commands to discovery. A minimal registration interface breaks that dependency cycle during startup.

[Cross-subsystem boundary contracts](service-contracts.md) · [Subsystem architecture](README.md) · [Decision order](design-sequence.md)
