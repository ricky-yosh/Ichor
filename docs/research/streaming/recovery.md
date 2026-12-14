# C · Cold recovery and bounded eviction

[Return test](return.md) · [Ownership rule](../../architecture/runtime/streaming/persistence.md)

**Synthetic pressure.** Use explicit room demand. Keep the observer
well inside B. Close the link into A while it is unloaded. No active
traveller, hard dependency or predictive request requires A.

| Tick | Expected state in a 128 MiB test pool |
| --- | --- |
| 12 | B and shared products 48, A exclusive 48, dirty records and save scratch 16. |
| 13–19 | A competing 48 MiB request would reach 160. Queue it. Neither an old acknowledgement nor a failed write clears the pin. |
| 20–24 | Release the 16 after durable revision 2. Even 144 cannot fit. Retire A after its last reader at 24, then admit the competitor. Expect 96. |
| 25–32 | Release competing storage at 25. Reserve A at 26. Discard revision 1 at 27. Activate revision 2 at 32. |

Fail early reuse, active links into absent A, readiness on the old
revision, or a missing transition at its stated tick. Restore the link
and send a test actor B → A → B twice after 32. Check the courier stays
in B. Require both crossings to observe the open state.

## Interrupt the owner change

Start each interruption from a fresh copy with revision 1 durable.
Stop after staging each of the two cell changes and owner change, just
before the commit record becomes durable, then separately just after
commit but before acknowledgement. Reopen without runtime caches.

- Before commit recover revision 1, courier in A and switch off.
- After commit recover revision 2, courier in B and switch on.
- In both cases load A first, then repeat with B first. Require no actor
  until its committed owner is active, exactly one afterwards and one
  cumulative pickup credit. After a lost acknowledgement retry the same
  committed transaction ID and require the original outcome.

In a separate conflict run stage A → B and A → C from the same owner
revision. Commit C first, then release B. Require one owner, one move
effect and a stale-owner rejection. Replay an older save completion.
Reload all three cells and require the courier only in C.

These are proposed recovery semantics. Qualify durable publication on
each target filesystem independently of process-only interruption.

[Next · Price the three routes](costs.md)
