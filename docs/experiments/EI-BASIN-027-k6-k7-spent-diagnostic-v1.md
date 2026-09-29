# EI-BASIN-027 k6/k7 spent-geometry diagnostic v1

Status: **REPORTING-ONLY / SPENT DEVELOPMENT DIAGNOSTIC**

Script:

`experiments/ei_basin027_k6_k7_spent_diagnostic.py`

Raw diagnostic:

`runs/ei-basin027-adaptive-weighted-k7-dev-v1/k6_k7_spent_diagnostic.json`

## Scope

This diagnostic reads only EI-BASIN-025 and EI-BASIN-027 development rows.
It does not read EI-BASIN-024 or EI-BASIN-026 future outcomes.

Its purpose is to explain why direct adaptive k=7 improved aggregate geometry
but failed the frozen worst-cell probability-reconstruction gate.

## Main observation

Across all 12 regime×block cells, the k=7 weighted fast-barycenter surrogate
usually improves strongly relative to k=6, yet downstream frozen probability
reconstruction is not monotonic.

Probability-cell RMSE:

- improved in **7 / 12** cells;
- worsened in **5 / 12** cells.

Worsened cells:

- N6 block 0: +0.002137 RMSE
- N8 block 3: +0.000418 RMSE
- N10 block 1: +0.000980 RMSE
- N10 block 2: +0.004911 RMSE
- N10 block 3: +0.004919 RMSE

The development gate fails specifically at N8 block 3 because its k=7 RMSE
is 0.0388136 versus the frozen 0.038396 ceiling.

## N8 block 3 focus

Population:

- **53** states

Fast-barycenter reconstruction:

- k6 mean weighted-fast error: **0.037937**
- k7 mean weighted-fast error: **0.032438**
- k7 fast error is no worse in **53 / 53** states

Yet downstream absolute probability error:

- k7 improves **26 / 53**
- k7 worsens **27 / 53**

Support continuity is weak:

- mean k6/k7 support overlap: **3.962**
- k7 contains the entire k6 support in only **13 / 53** states
- overlap spans 0 through 6 contexts

The largest positive and negative squared-error contributions nearly cancel.
The five largest positive regressions alone are about 15.9× the tiny net
squared-error increase because substantial state-level improvements offset
them elsewhere.

Thus the failed cell is not explained by a general deterioration of the
fast-geometry objective. The surrogate improves while the downstream boundary
coordinate can move either toward or away from B16.

## Mechanistic interpretation

The current direct k-of-16 selector has two separate non-monotonicities:

1. **support non-nestedness**
   - k=6 and k=7 independently solve different combinatorial subset problems;
   - adding one unit of budget can replace several previously selected
     contexts rather than merely add one;

2. **surrogate mismatch**
   - the selector optimizes calibration-fast barycenter reconstruction;
   - owner-boundary values are related to that geometry but are not the same
     quantity;
   - therefore lower fast-barycenter residual does not mathematically imply
     lower B-coordinate or probability error.

This explains how k=7 can have better fast geometry in every N8 block-3 state
while slightly worse aggregate probability reconstruction.

## Next mechanism probe

The next candidate should test whether imposing **support nesting** improves
budget stability without reading outcomes.

A high-information construction is:

1. compute the already-supported adaptive k=8 fast-geometry support;
2. consider only its eight possible seven-context children;
3. for each child, re-solve the same convex fast-barycenter weights;
4. choose the lexicographically first child with minimum weighted-fast residual;
5. evaluate owner-boundary distance on only the chosen seven contexts.

This would make k=7 a direct child of the supported k=8 support instead of a
new global 7-of-16 support.

Any such candidate must receive a new development number and frozen gate before
execution.
