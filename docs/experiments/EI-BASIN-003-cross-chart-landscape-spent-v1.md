# EI-BASIN-003 cross-chart local-landscape audit — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This audit follows the stronger cross-chart top-score match. It asks how much
of the local score landscape can be held fixed while retaining opposite
max-identity charts, and whether doing so removes the H=8 divergence.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**. No fresh
formal roots, threshold, or rescue criterion were opened.

## Construction

The slow state has dimension **49**. Each world has **64 handles**.

The starting cross-chart construction already imposes three independent linear
constraints:

1. equal perturbation norm through orthogonality to the boundary displacement;
2. equal actual selected-owner pool maximum;
3. equal actual strongest-other pool maximum.

Additional non-active handles are ordered by their score deficit from their own
pool maximum at the chart boundary. For the nearest k handles, each handle's
score is also matched across the pair. Because the corresponding pool maximum
is already matched, this also matches that handle's local margin to its pool
maximum.

The active crossing handles themselves cannot all be individually score-matched
across both states without annihilating the crossing direction; their relative
ordering is what defines opposite charts.

Raw geometry:
runs/ei-basin003-cross-chart-landscape-spent-v2/

## Dimensionality result

All **114 / 114** d-norm-eligible worlds remain feasible through **k=45**
additional matched handle scores.

At k=45:

- constraint rank is **48 / 49** in every eligible world;
- all 114 opposite-chart pairs remain feasible;
- all use the same 1% slow-norm half-separation as earlier probes;
- the maximum perturbation/slow locality profile is unchanged;
- the maximum extra-score residual remains below **1.61e-13**.

At **k=46**, the constraint rank becomes **49 / 49** in every eligible world
and the projected crossing direction collapses to numerical zero
(~1e-15 relative scale). Feasibility becomes **0 / 114**.

This is an algebraic saturation point, not a behavioral threshold: once all 49
slow-state dimensions are constrained, no independent direction remains with
which to cross the max-identity boundary.

Selected projection-ratio medians:

- k=0: **0.841**
- k=32: **0.133**
- k=40: **0.0757**
- k=44: **0.0232**
- k=45: **0.0105**
- k=46: numerical zero.

## H=8 trajectory compression

Because k=40 still leaves six unconstrained slow-state dimensions and has a
well-resolved crossing projection in all worlds, it was used as the first
trajectory checkpoint. k=44 and k=45 were then inspected to see whether the
remaining divergence continued to collapse near the dimensional limit.

Previous stronger top-score probe (equivalent to the k=0 constraint family):

- capture abs diff: **0.33991 / 8**
- occupancy abs diff: **0.41009 / 8**
- first-owner diff: **14.69%**
- owner-sequence Hamming: **14.47%**

k=40:

- capture abs diff: **0.07237 / 8**, 95% **[0.02193, 0.13377]**
- occupancy abs diff: **0.06579 / 8**
- first-owner diff: **1.75%**
- owner-sequence Hamming: **2.85%**

k=44:

- capture abs diff: **0.04386 / 8**, 95% **[0.00219, 0.09649]**
- occupancy abs diff: **0.03070 / 8**
- first-owner diff: **0.66%**
- owner-sequence Hamming: **1.29%**

k=45:

- capture abs diff: **0.04386 / 8**, 95% **[0.00219, 0.09649]**
- occupancy abs diff: **0.02632 / 8**
- first-owner diff: **0.44%**
- owner-sequence Hamming: **1.21%**

Thus matching a broad local score landscape removes most of the earlier
cross-chart trajectory divergence. The capture difference falls by roughly an
order of magnitude from the top-score-only probe and then plateaus between
k=44 and k=45.

Raw trajectories:

- runs/ei-basin003-cross-chart-landscape-k40-trajectory-spent-v1/
- runs/ei-basin003-cross-chart-landscape-k44-trajectory-spent-v1/
- runs/ei-basin003-cross-chart-landscape-k45-trajectory-spent-v1/

## Residual forensic audit

The k=45 probe has only **4 / 456** matched future environments with a nonzero
capture difference. Those four cases are highly local (maximum
perturbation/slow approximately 1.0% to 2.3%) and their crossing projections
are not the globally near-degenerate cases.

At the first owner divergence in all four capture-residual futures, both
winning handles are members of the active crossing set.

Across all 11 k=45 future environments with any owner-sequence divergence:

- **9** first diverge as crossing-active -> crossing-active;
- **1** first diverges as matched-extra -> crossing-active;
- **1** first diverges as unmatched-extra -> unmatched-extra.

Therefore the rare residual capture differences are not primarily explained by
the 16 far-tail handles that remain unmatched at k=45.

Raw forensic output:
runs/ei-basin003-cross-chart-landscape-k45-residual-spent-v1/

## Interpretation

The broad local score landscape explains most of the previously observed
cross-chart H=8 divergence. This substantially narrows the earlier conclusion:
chart identity alone should not be treated as the main explanation for the
large top-score-only effect.

After nearly saturating the 49-dimensional slow state, a small residual remains.
That residual is concentrated at the active chart-crossing handles and persists
in very local pairs.

The strongest defensible current statement is:

> A broad local score landscape is close to sufficient for cross-chart H=8
> behavior on these spent roots. The remaining rare divergence is concentrated
> in the one-dimensional max-identity crossing coordinate that cannot be
> matched away while preserving opposite charts.

This is still exploratory. It does not prove that a discrete chart identity is
an independently causal state variable. The crossing coordinate, its sign,
its local gradient change, and subsequent nonlinear amplification are coupled
by construction.

## Next question

Do not add another broad matching constraint: k=46 already exhausts the
49-dimensional slow state.

The next high-information step is a targeted **crossing-coordinate dynamics
audit** on the spent roots:

- quantify the signed crossing margin at t=0 and after each matched wash;
- track when the two states first separate in active-handle ordering;
- test whether the rare k=45 residual futures are predictable from crossing
  margin evolution before the first owner divergence;
- keep the 45 matched local-landscape controls fixed.

This should be diagnostic only until a prospective variable and threshold can
be specified without using the residual outcomes themselves.
