# Animation

Animation covers 2D and 3D clips, skeletal and sprite rigs, blend graphs, procedural tracks, events, root motion, and preview/scrubbing. Runtime playback state is separate from reusable animation assets, and evaluation is scheduled with explicit handoff points to physics, gameplay, and rendering.

Keep interchange formats and reusable runtimes behind an Ichor-owned animation model. Expose graph state, parameters, pose and events through headless typed tools so agents can inspect, test and debug animation without a GUI.

See [animation subsystem research](../../research/subsystems/presentation/animation.md) for prior art, implementation options, tradeoffs, Blood gates, and open questions.
