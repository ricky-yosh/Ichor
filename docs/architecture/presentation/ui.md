# UI

Ichor needs player-facing UI and developer-facing tools, backed by shared text, layout, rendering, and input foundations where practical. Game UI must support localization, accessibility, focus/navigation, and multiple input devices. Editor UI adds inspectors, asset tools, timelines, logs, and session controls; see the proposed [reactive canvas](../tooling/reactive-canvas.md) for how these tools appear without permanently populated panels. Game UI and personal developer layouts remain separate responsibilities.

The engine session remains authoritative; GUI and agents operate it through the same typed services. Every UI tree, property, semantic action, and testable state should be discoverable and operable headlessly. Visual editing is optional for building and operating a game.

See [UI subsystem research](../../research/subsystems/presentation/ui.md) for prior art, implementation options, tradeoffs, Blood gates, and open questions.
