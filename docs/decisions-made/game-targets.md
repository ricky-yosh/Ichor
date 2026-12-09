# Build a general-purpose game engine

**Design goal.** Ichor is a full, general-purpose 2D/3D engine built in Blood. Its code-first, composable architecture takes inspiration from Bevy. Humans and AI agents are first-class game developers. A 3D third-person shooter and a 2D roguelike are two concrete games the engine should support. Other genres belong within scope.

Use both games when reviewing engine decisions. For example, trace how a movement command changes the character's position and how that change appears on screen in each game. This lets us check assumptions about cameras, coordinates, and timing before committing to an interface.

Use reference scenes to validate proposed designs. Product scope comes from the [full engine capability map](../architecture/README.md).
