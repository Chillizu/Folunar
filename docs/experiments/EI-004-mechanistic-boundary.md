# EI-004 Mechanistic Boundary Note

Status: **NO-GO — single-disposition consolidation is not multi-disposition capacity**

Date: 2026-09-19

EI-003 repaired the EI-002 completed-isotropic interference failure.

EI-004 shows that this repair is not sufficient for multiple simultaneous
long-lived dispositions.

The decisive observation is role-symmetric:

- whichever disposition is newest after consolidation remains strong;
- the older disposition returns to chance;
- revising the older disposition makes it strong again;
- the previously newer but untouched disposition then returns to chance.

Fast directional residue was explicitly washed to near numerical zero before
the capacity probes.

Therefore the failure resides in the slow consolidation dynamics.

The cause is analytically transparent.

With alpha=0.02 and 256 quiet ticks, the old slow-state retention factor is:

0.98^256 = 0.005673817693396577

So each structured consolidation phase globally rewrites approximately 99.43%
of the slow state toward the newest anisotropic structure.

This changes the active research frontier again.

The problem is not:

> how to make one preference survive ordinary life?

EI-003 answered that positively.

The problem is now:

> how can multiple long-lived dispositions superpose in one shared state, and
> how can one be revised without identity-based routing or catastrophic global
> overwrite?

Any next repair should be tested first against EI-004 unchanged.
