# Assets, platforms, and delivery

Follow a project from authored files to a playable build. Each operation should be observable from a headless session.

| Capability | Scope |
| --- | --- |
| [Assets](assets.md) | Source identity, dependency tracking, import, reimport, and runtime handles |
| [Platforms](platforms.md) | Device capabilities, backend adapters, and target-specific limitations |
| [Build, export, and distribution](distribution.md) | Reproducible jobs, target packages, diagnostics, and release checks |

[Content lifecycle deep dive](content-design.md) · [Platform qualification](qualification-design.md)

[End-to-end asset workflow](asset-workflow.md) · [Build, package and update a game](release-trace.md)

**Integration question.** Changing one texture should identify its dependent assets, rebuild the affected output, and produce a package with a traceable content version.
