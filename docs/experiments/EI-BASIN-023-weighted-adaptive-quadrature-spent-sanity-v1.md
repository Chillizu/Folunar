# EI-BASIN-023 weighted adaptive quadrature post-freeze spent sanity v1

Status: **SPENT SANITY ONLY / NO FRESH CLAIM**

The weighted adaptive rule was frozen before any outcome inspection.

Weight-rule freeze commit:

`d835efc Develop weighted adaptive B8 quadrature`

EI-BASIN-022 selector remains unchanged. No selector, weight objective, model
coefficient, context budget, non-inferiority margin, or aggregation rule was
altered after opening spent outcomes.

## Frozen candidate

Per state:

1. use the frozen EI-BASIN-022 fast-geometry rule to select 8 of 16 calibration contexts;
2. solve nonnegative, sum-to-one weights minimizing the selected-fast
   barycenter distance to the full sixteen-fast barycenter;
3. apply those same weights to the eight evaluated owner-boundary distances.

Boundary-evaluation budget remains exactly 8.

## Descriptive sanity contract

This is not a new formal test.

For comparison to the historical EI-BASIN-018/019 transfer shape, inspect
already-spent N6/N8/N10 outcomes with 100000 block-stratified paired bootstrap
replicates.

Historical-style checks:

- superiority over q50:
  mean `logloss(q50)-logloss(weighted8)` > 0 and one-sided lower95 > 0;
- non-inferiority to B16:
  one-sided upper95 of `logloss(weighted8)-logloss(B16)` < 0.01.

## N6

Mean log loss:

- q50: **0.564303**
- weighted adaptive B8: **0.489191**
- B16: **0.488375**

Weighted adaptive over q50:

- mean: **+0.075112**
- one-sided lower95: **+0.037038**

Weighted adaptive minus B16:

- mean: **+0.000816**
- one-sided upper95: **+0.005761**

Spent old-transfer shape: **PASS**.

## N8

Mean log loss:

- q50: **0.604269**
- weighted adaptive B8: **0.502154**
- B16: **0.502089**

Weighted adaptive over q50:

- mean: **+0.102115**
- one-sided lower95: **+0.048119**

Weighted adaptive minus B16:

- mean: **+0.000065**
- one-sided upper95: **+0.003895**

Spent old-transfer shape: **PASS**.

## N10

Mean log loss:

- q50: **0.527217**
- weighted adaptive B8: **0.483832**
- B16: **0.477445**

Weighted adaptive over q50:

- mean: **+0.043385**
- one-sided lower95: **-0.008466**

Weighted adaptive minus B16:

- mean: **+0.006387**
- one-sided upper95: **+0.010474**

Spent old-transfer shape: **FAIL**.

The candidate misses both historical-style N10 checks, although the
non-inferiority miss is small.

## Progress relative to EI-BASIN-022 and B8P

N10 mean compressed-minus-B16 log-loss gap:

- B8P: **+0.011720**
- EI-BASIN-022 adaptive uniform: **+0.006829**
- EI-BASIN-023 adaptive weighted: **+0.006387**

N10 one-sided upper95 for the same contrast:

- B8P: **+0.018128**
- EI-BASIN-022 adaptive uniform: **+0.011214**
- EI-BASIN-023 adaptive weighted: **+0.010474**

Thus both state-adaptive support selection and geometry-only convex weighting
recover substantial calibrated prediction quality relative to the fixed B8
candidate, but EI-BASIN-023 still does not cross the historical 0.01
non-inferiority boundary on this spent N10 population.

## Important unresolved diagnostic

The N10 superiority-over-q50 failure cannot yet be attributed entirely to
compression.

This spent N10 population was originally opened under EI-BASIN-019, where the
formal object was fixed-B8 transfer. Before interpreting the weighted8 q50
lower bound, a separate post-result diagnostic must compute the **oracle full
B16 versus q50 bootstrap on exactly the same spent N10 states**.

If full B16 itself lacks a positive one-sided lower95 on this spent population,
then this dataset cannot certify q50 superiority for even a perfect B16
compressor; that component of the EI-BASIN-023 spent sanity should be treated
as population/inference limited rather than as evidence against compression.

This oracle diagnostic must not change the frozen EI-BASIN-023 rule.

## Interpretation

Current outcome-independent evidence remains positive:

- weighted adaptive B8 has substantially smaller B16 geometry error than all
  fixed-subset candidates tested so far;
- frozen-probability reconstruction is also materially improved;
- weights remain non-degenerate.

Current spent outcome evidence is **promising but insufficient**:

- N6 passes the historical transfer shape;
- N8 passes;
- N10 remains just outside the B16 non-inferiority margin and has an uncertain
  superiority-over-q50 lower bound.

Do not tune EI-BASIN-023 from these outcomes.

## Files

Sanity runner:

`experiments/ei_basin023_weighted_spent_outcome_sanity.py`

Raw result:

`runs/ei-basin023-weighted-adaptive-quadrature-spent-sanity-v1.json`
