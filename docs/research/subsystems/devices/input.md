# Input

**Recommendation for review.** Separate device events from game actions. Record the action stream and check that rebinding, device removal, and simulated input produce understandable results.

## Engine capability

Input is a pipeline with separately observable layers: platform/device events, normalized physical controls, per-device state, action evaluation, and timestamped simulation input frames. Games normally consume named actions (digital, scalar, 2D, or 3D values); lower-level events remain available for tools and unusual controls. Support keyboard, pointer/mouse, gamepads, touch, and a capability-based path for sensors and future devices.

Action maps should cover multiple bindings, chords, dead zones, response curves, inversion, sensitivity, rebinding, contexts/layers, device assignment, and per-user preferences. Define edge semantics (pressed/released/repeated), consumption/priority, focus-loss reset, and device disconnect behavior centrally. Treat platform events as nondeterministic observations; record the normalized input frame actually consumed by each simulation tick. This gives replay, automated tests, networking, and bug reports a common boundary without promising cross-platform deterministic physics.

## Reference architectures and candidates

- **SDL3** is a broad native platform layer with event queues, device lifecycle notifications, standardized gamepad controls, and a maintained mapping database/API. It is a credible provider candidate for desktop/native builds; it does not supply Ichor's action maps, input contexts, player assignment, replay contract, or agent API. [SDL events](https://wiki.libsdl.org/SDL3/SDL_Event) · [SDL gamepad API](https://wiki.libsdl.org/SDL3/CategoryGamepad) · [SDL mapping API](https://wiki.libsdl.org/SDL3/SDL_AddGamepadMapping)
- **Gilrs** demonstrates a Rust-oriented gamepad abstraction and event/state model. It can be evaluated if Blood can host Rust or a compatible native boundary, but its documentation explicitly excludes web gamepad support; it is not a complete keyboard/mouse/touch input layer. [Gilrs](https://docs.rs/gilrs/latest/gilrs/)
- **winit**-style window event integration is useful where an engine owns its window lifecycle and wants native keyboard/pointer events without adopting a whole multimedia layer. This couples input collection to the eventual window/platform abstraction and still leaves controller normalization and action semantics to Ichor. [winit](https://docs.rs/winit/latest/winit/)
- Mature engines such as Godot expose action maps as project data and query actions from gameplay code. The useful precedent is that bindings are inspectable/rebindable data, not hard-coded device checks in game systems. [Godot InputMap](https://docs.godotengine.org/en/stable/classes/class_inputmap.html)

These are alternatives at the device-provider boundary, not approved dependencies. Browser Gamepad and Pointer Events, platform-native APIs, Steam Input, accessibility devices, and console SDKs may be additional providers or remapping layers. Keep provider identity and capabilities explicit, and normalize only what has an agreed cross-platform meaning; preserve raw details for vendor-specific controls.

## Agent-native development and testing

The authoritative session should expose typed inspection of connected devices, capabilities, raw event history, current physical state, action-map versions, evaluated actions, focus state, and the input frame for a selected simulation tick. Typed JSON-RPC and the general CLI can query/update project bindings and inspect live state. A **separate development-only debug CLI** can inject virtual-device events or action frames into a named session/tick, with visible provenance and a reset/cleanup path. GUI binding editors and event monitors must use the same schema and state service; the GUI is not required for automation.

Injection belongs at a simulation boundary, not in the operating-system event queue. This supports headless tests, replay, reproduction from bug reports, and agents driving a game without GUI automation. Raw physical events must remain distinguishable from synthetic input. Input recording needs tick index, monotonic timestamp, device/user assignment, mapping version, and enough metadata to explain remaps; decide whether recordings store raw events, evaluated frames, or both.

## Dependencies and performance

Depends on window/platform ownership and focus lifecycle; device identity/capabilities; action-map serialization and version migration; player/session identity; scheduler phases; fixed simulation tick and replay format; and the shared engine-state/RPC/CLI schema. Poll and drain provider events once per platform frame, then evaluate action maps into compact immutable frames. Keep hot game queries local to the runtime; tools inspect snapshots or issue batched changes rather than making per-control RPC calls. Device discovery and mapping database updates are cold-path operations.

## Recommendations to carry forward

- Fix the engine-owned contracts first: event/state/action layers, tick capture semantics, focus/disconnect rules, and tool-visible provenance.
- Keep device providers replaceable and capability-reported. Evaluate SDL3 and native/window backends against the actual target matrix; evaluate Gilrs only if Blood's interop makes its maintenance cost worthwhile.
- Make action maps project/user data with versioned serialization. Keep both action-level and raw-event access; do not expose only a single “input abstraction” that hides device-specific features.
- Provide virtual input and replay as first-class development capabilities, with synthetic input clearly marked.

## Unresolved questions

1. Which targets need first-class support, and which targets provide an engine-owned window/event loop?
2. Are Steam Input or equivalent remapping services providers, optional integrations, or outside core?
3. What stable identity is available for local players, devices, and input recordings when devices reconnect or reorder?
4. Should recording preserve raw events and mapping data, evaluated frames, or both? The answer affects faithful rebinding replay versus robust simulation replay.
5. Which sensors, accessibility devices, and haptics belong in the cross-platform contract?

## Blood gates

The contract and serialization can be designed now. Choosing SDL/Gilrs/native bindings requires Blood's FFI/ABI, event-loop and thread model, target list (especially web/mobile/console), and dependency packaging story. Do not assume all platforms allow arbitrary device access or that device events are deterministic.
