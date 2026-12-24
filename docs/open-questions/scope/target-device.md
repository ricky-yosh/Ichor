# Where should the first scene run?

For the [first qualification scene](first-game.md), name an intended device,
its input method and how another person would launch it. The
[preset trial machines](../../research/surfaces/devices.md) are candidates.
The [beta build hosts](../../../PROGRESS/implementation.md#remaining-product-work)
establish where to try the examples. Shipping targets still need review.

**Proposed first target.** Try the 8 GB M1 MacBook Air, native arm64,
with keyboard input and a local CLI launch. Check the headless path
before graphical play. It exposes memory pressure early. Neither device
access nor a supported minimum is established.

A keyboard game launched from a desktop and a touch game opened in a browser need different input and distribution paths. Which path would put the first game in a player's hands soonest?

At [M0](../../../PROGRESS/milestones.md#dependency-dag) record the intended
target and launch scenario. Confirm access and build feasibility at M1
through the [Blood platform check](../tooling/platform-access.md).
