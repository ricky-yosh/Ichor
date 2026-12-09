# How should game time advance?

Which clocks should the engine expose, and who decides when a game world advances? Consider continuous motion, turns, and a paused world with animated menus.

Imagine the same obstacle crossing the screen on two displays that refresh at different rates. Should it arrive at the same moment? What should happen after a pause?

**Compare** updating by elapsed time each frame with advancing the simulation in fixed steps. Trace the obstacle through a slow frame on paper. Record what each case requires and which timing choices developers need to control. [Game loop basics](../../engine-concepts/game-loop.md)
