# Animation

Animation covers 2D and 3D clips, skeletal and sprite rigs, blend graphs, procedural tracks, events, root motion, and preview/scrubbing. Runtime playback state is separate from reusable animation assets, and evaluation is scheduled with explicit handoff points to physics, gameplay, and rendering.

Keep interchange formats and reusable runtimes behind an Ichor-owned animation model. Expose graph state, parameters, pose and events through headless typed tools so agents can inspect, test and debug animation without a GUI.

[Sprite editing](../tooling/authoring/sprite.md#exchange-and-publish)
publishes timed frames with an atlas. [Cinematic sequencing](../tooling/authoring/cinematics.md#play-and-scrub)
places clips and camera keys on the fixed clock. Check the pose owner at
each handoff, including a cut or interrupted shot.

The [3D hair motion proposal](../simulation/hair/README.md) consumes the final pose and exposes guide and follower diagnostics through those same tools.

See [animation subsystem research](../../research/subsystems/presentation/animation.md) for prior art, implementation options, tradeoffs, Blood gates, and open questions.
