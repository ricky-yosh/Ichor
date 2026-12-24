# How should game time advance?

[Editor Pause and Step](../../decisions-made/engine-control.md#pausing-a-live-world)
are agreed. Each action in the [terminal examples](../../examples/editable-games.md#controls)
advances one fixed tick. Which clocks should games expose for continuous
motion, turns and animated menus? How should they handle overload and resume?

Imagine the same obstacle crossing the screen on two displays that refresh at different rates. Should it arrive at the same moment? What should happen after a pause?

**Compare** updating by elapsed time each frame with advancing the simulation in fixed steps. Trace the obstacle through a slow frame on paper. Record what each case requires and which timing choices developers need to control. [Game loop basics](../../engine-concepts/game-loop.md)
