# Prior art for engine architecture decisions

These comparisons describe project-documented behavior. Integration with Blood and performance on Ichor targets remain untested.

| Prior art | Practice to evaluate for Ichor |
| --- | --- |
| Bevy Remote | Inspect and mutate registered world data, discover methods, and install transport independently. Compare reflecting opt-in fields with explicit, versioned command schemas. Each serves a different compatibility promise. [Remote protocol](https://docs.rs/bevy/latest/bevy/remote/index.html) · [Reflection](https://docs.rs/bevy/latest/bevy/reflect/index.html) |
| Origin Engine | Its project docs describe generating bindings, TypeScript declarations, and API documentation from interface definitions, with a drift check. A separate command specification supplies CLI help and MCP schemas. Try extending one operation and checking all its published surfaces. [Repository](https://github.com/originai-game/origin-engine) · [Design](https://github.com/originai-game/origin-engine/blob/778a176c817b43c1742ec4ee7fa091b3b4fdc0e9/docs/design.md) |
| Headless simulation and replay | Bevy separates plugin sets and supports externally controlled time. GGRS asks a game to save, restore, and advance from supplied input. Compare snapshot playback with resimulation from a checkpoint and tick-indexed inputs. Resimulation needs controlled clocks, RNG, ordering, external inputs, and compatible subsystem behavior. [Bevy plugins](https://bevy.org/learn/quick-start/getting-started/plugins/) · [Time control](https://docs.rs/bevy/latest/bevy/time/enum.TimeUpdateStrategy.html) · [GGRS](https://docs.rs/ggrs/latest/ggrs/) |
| Reusable backends | Compare Rapier’s 2D/3D physics with a specialist such as Box2D. A graphics abstraction such as wgpu still leaves material and scene design to Ichor. Audio libraries range from device I/O to game playback. Verify a library’s callbacks, ownership, target packaging, and headless behavior before adopting it. [Rapier](https://www.rapier.rs/docs/) · [Box2D](https://box2d.org/documentation/md_questions.html) · [wgpu](https://docs.rs/wgpu/latest/wgpu/) · [Kira](https://docs.rs/kira/latest/kira/) |

**Design implication.** Identity and type exposure feed every tool. Clock and restore contracts feed simulation testing. These can be specified before choosing a library, schema generator, or Blood binding.
