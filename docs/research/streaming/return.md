# C · Leave a changed cell and come back

[Controls](fixtures.md) · [Save rules](../../architecture/runtime/streaming/persistence.md) · [Costs](costs.md)

**Proposed setup.** Adjoining A=(−1, 0) and B=(0, 0) share a gate.
A has a pickup, a courier and a switch initially off. A sign in B has a
soft reference to the switch. Pin B. Start with a closed crossing.
Use an isolated branch and the [pressure and restart schedule](recovery.md).

1. At tick 10 collect the pickup and open the gate in one gameplay
   transaction. Save revision 1 asynchronously. At 11 request A's
   retirement with a pending edit. At 12 accept revision 2 before
   retirement closes writes. Move the courier to B, turn the switch
   on and update the boundary. B becomes the sole owner. Make removal
   and insertion one save unit.
2. At 14 complete revision 1. Fail the revision 2 write at 15 under
   pressure. Neither event may release A's dirty state. Report the pin
   and block the competing allocation. Retry and commit at 20.
3. Evict A. Require retirement of A's exclusive resources and rejection
   of its old switch handle. The sign reports unloaded. Request A again
   and deliver a stale revision 1 read before revision 2. Return through
   the boundary twice. Repeat after process restart.

## Expected world

In 2D replace the gate tiles and walk through the updated contour.
In 3D lower the drawbridge and cross its collision and navigation link.
Check the matching proxy and both borders. Require the new switch value,
resolved sign, one courier in B, zero copies in A, no pickup and exactly
one cumulative reward. Compare to the never-evicted save semantics.

Repeat cold loads in both orders. Fail a mixed owner pair,
lost acknowledged edit or duplicate effect. With an incompatible base,
retain the original save and require an explicit migration decision.

## Authoring control

Separately edit the unloaded gate in the project through the shared
authoring surface. Reject a competing stale plan. Reopen the project,
rebuild the affected neighbours and start a fresh play world. Require
the accepted change and stable placement IDs. The earlier pickup and
courier changes remain confined to their save branch.

[Next · Interrupt the transfer](recovery.md)
