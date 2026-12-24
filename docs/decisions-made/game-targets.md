# Build a general-purpose game engine

**Design goal.** Ichor is a full, general-purpose 2D/3D engine built in Blood. Its code-first, composable architecture takes inspiration from Bevy. Humans and AI agents are first-class game developers. A 3D third-person shooter and a 2D roguelike are two concrete games the engine should support. Other genres belong within scope.

Use both games when reviewing engine decisions. For example, trace how a movement command changes the character's position and how that change appears on screen in each game. This lets us check assumptions about cameras, coordinates, and timing before committing to an interface.

Keep [rendering](../architecture/presentation/rendering-design.md) and
[simulation](../architecture/simulation/README.md) modular. Games rely on
Ichor's declared capabilities and data contracts. A replaceable pass or
[physics adapter](physics-backends.md) must satisfy the selected profile.
The [module map](../architecture/dependencies.md) proposes the boundaries.
This direction selects no particular solver, GPU backend or learning library.

[Asset authoring](asset-authoring.md) extends both games from editing
sources to observing the published result in play.

Use reference scenes to validate proposed designs. Product scope comes from the [full engine capability map](../architecture/README.md).
