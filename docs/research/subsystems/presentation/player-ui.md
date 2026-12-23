# Player UI comparisons

**Research only.** We inspected upstream source and runnable examples without
executing them. No toolkit, dependency or platform support is approved.
Use [one press, one intended action](../../../architecture/presentation/ui.md#one-press-one-intended-action)
for every candidate. Change the Use label and navigation order, inspect the
result headlessly, then reuse the same definition on the terminal.

| Evaluation order | Upstream evidence | What Ichor would test |
| --- | --- | --- |
| 1. Embed RmlUi 6.3 | [Inventory documents](https://github.com/mikke89/RmlUi/tree/6.3/Samples/basic/drag), [bindings](https://github.com/mikke89/RmlUi/blob/6.3/Samples/basic/data_binding/src/main.cpp) and [arrow navigation](https://github.com/mikke89/RmlUi/blob/6.3/Tests/Source/UnitTests/Navigation.cpp) exercise separate pieces. | Bind document controls to game data, map controller actions and supply drawing through the C++ host interface. Prefer the next option if accessibility requires rebuilding a second widget hierarchy. |
| 2. Own controls and borrow components | [Bevy's grid](https://github.com/bevyengine/bevy/blob/v0.17.2/examples/ui/directional_navigation.rs) maps controller and keyboard selection to clicks. [Yoga](https://github.com/facebook/yoga/blob/main/yoga/YGNode.h) exposes layout and measurement through C. [HarfBuzz](https://github.com/harfbuzz/harfbuzz) shapes text. | Author controls in code and measure selected fallback fonts. Budget for localization, bidirectional layout, focus behavior and integration of separate native libraries. |
| 3. Compare immediate-mode egui 0.38 | [Semantic widget tests](https://github.com/emilk/egui/blob/0.38.0/docs/accessibility.md) query roles and labels. [UI evaluation can repeat](https://github.com/emilk/egui/blob/0.38.0/crates/egui/src/context.rs#L951-L978). | Generate buttons from item IDs and force a second pass during activation. Compare focus retention, controller mapping and Rust integration costs. |

[Godot's global input state](https://github.com/godotengine/godot/blob/4.5/doc/classes/Input.xml#L8)
can bypass event consumption. Its [3D panel demo](https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd1495acf1dfa1461d632b9b18abeab0e/viewport/gui_in_3d/gui_3d.gd#L45-L94)
shows planar hit conversion. Neither guarantees gameplay isolation or correct
occlusion in Ichor.

The [AccessKit C sample](https://github.com/AccessKit/accesskit-c/blob/0.24.0/examples/sdl/hello_world.c#L536-L564)
routes keyboard and accessibility actions to a shared handler. Its Rust
adapters need platform tests. In particular, [macOS list selection](https://github.com/AccessKit/accesskit/issues/520)
may go unannounced. Check the potion with VoiceOver.

[A separate Rust embedding API](https://github.com/anomalyco/rune/blob/6463342f71b2b5f75c8eb97df742371567d0577d/crates/rune-embed/src/lib.rs)
supports patches and headless inspection. This is a design reference.
The [native editor toolkit](../../../decisions-made/native-storage-and-ui.md#editor)
is independent of the game's player UI. Verify packaging, callbacks,
ownership, thread affinity, schemas and graphics interop on each target.
