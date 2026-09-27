# EI-BASIN-023 weighted adaptive quadrature development v1

Status: **DEVELOPMENT / CANDIDATE FROZEN BEFORE OUTCOME INSPECTION**

This stage follows EI-BASIN-022.

EI-BASIN-022 established that state-adaptive fast-geometry context selection
substantially improves eight-context reconstruction of B16, but its
post-freeze spent N10 outcome sanity still missed the historical transfer gate.

EI-BASIN-023 does **not** search a new context subset from outcomes.

It keeps the frozen EI-BASIN-022 per-state subset rule and changes only the
pre-outcome quadrature weights.

## Frozen inherited selector

For each state, EI-BASIN-022 already selects the eight calibration-fast
contexts whose unweighted fast-vector mean is closest to the full sixteen-fast
mean.

That selector remains unchanged.

## New weighted quadrature rule

Let the selected fast vectors be (f_i, i\in S), (|S|=8), and let

[
\bar f_{16}=\frac1{16}\sum_{j=1}^{16} f_j.
]

Choose weights by the convex geometry-only problem

[
w^*
=
\arg\min_w
\left\|
\sum_{i\in S}w_i f_i-\bar f_{16}
\right\|_2^2
]

subject to

[
w_i\ge0,\qquad \sum_i w_i=1.
]

Then estimate full B16 by

[
\hat B_{8,w}
=
\sum_{i\in S} w_i B(f_i).
]

No learned hyperparameter, shrinkage coefficient, regime parameter, or outcome
quantity appears in the rule.

The convex problem is solved deterministically with SLSQP from the uniform
initial weights.

## Outcome independence

Development reads:

- EI-BASIN-022 frozen development artifact;
- already-spent eligibility rows;
- reconstructed calibration-fast proposals;
- cached boundary geometry only for **post-selection reconstruction
  evaluation**;
- frozen EI-BASIN-016 probability model only as a deterministic mapping for
  B-estimator reconstruction scoring.

It does not read:

- re-expression count/rate;
- future rollout;
- outcome log loss;
- outcome Brier score;
- future owner identity.

The output records:

    outcomes_read = false
    selector_refit = false
    hyperparameters_tuned = false

## Population

Same spent geometry population as EI-BASIN-022:

- N6: **172**
- N8: **216**
- N10: **203**
- total: **591**

## Coordinate reconstruction

### EI-BASIN-022 adaptive uniform B8

- N6 nRMSE: 0.107917
- N8 nRMSE: 0.100121
- N10 nRMSE: 0.106951
- worst: **0.107917**
- mean: **0.104996**

### EI-BASIN-023 adaptive weighted B8

- N6 nRMSE: **0.099985**
- N8 nRMSE: **0.097245**
- N10 nRMSE: **0.092695**
- worst: **0.099985**
- mean: **0.096641**

The weighted rule improves both worst- and mean-regime reconstruction over the
already-strong EI-BASIN-022 adaptive estimator.

## Frozen-probability reconstruction

### EI-BASIN-022 adaptive uniform B8

- worst regime×block RMSE: **0.035126**
- mean cell RMSE: **0.026811**

### EI-BASIN-023 adaptive weighted B8

- worst regime×block RMSE: **0.031494**
- mean cell RMSE: **0.024527**

The largest weighted cell is N10 block 1 at 0.031494.

## Weight stability

Weights remain close to an eight-context ensemble rather than collapsing onto
one or two contexts.

Effective sample size (1/\sum_i w_i^2):

- mean: **7.626**
- median: **7.657**
- q10: **7.377**
- minimum: **6.324**

Maximum single weight:

- mean: **0.1716**
- median: **0.1694**
- q90: **0.1978**
- maximum: **0.2894**

Fast-barycenter error:

- uniform mean error: **0.032440**
- weighted mean error: **0.028853**
- mean weighted/uniform ratio: **0.88865**

Thus the gain is produced by moderate geometry-aware reweighting, not by a
degenerate sparse solution.

## Interpretation

This development supports the hypothesis that the full owner-boundary
coordinate is sufficiently low-dimensional locally that an eight-context
quadrature can preserve more of B16 when both:

1. context support is chosen from state-specific calibration-fast geometry;
2. aggregation weights preserve the full fast barycenter as closely as
   possible.

This remains a geometry/reconstruction result only.

It does not establish predictive transfer on future outcomes.

## Compute contract

Frozen budget:

- 16 calibration-fast proposals;
- 8 owner-boundary evaluations;
- one deterministic 8-variable convex weight solve.

As with EI-BASIN-022, this is an eight **boundary-evaluation** budget, not an
eight-proposal budget.

Any future formal validation must report proposal-generation, subset-selection,
weight-solve, and boundary-evaluation costs separately.

## Freeze boundary

At the commit containing this document, freeze:

- EI-BASIN-022 subset selector unchanged;
- exactly 8 selected contexts;
- convex nonnegative weights;
- exact sum-to-one constraint;
- Euclidean fast-barycenter objective;
- no regularizer;
- no shrinkage;
- no outcome-dependent correction;
- no regime-specific parameter.

Only after this freeze may spent outcomes be inspected.

If spent outcome sanity is weak, do not tune weights or the selector from those
outcomes. Any further estimator class must receive a new experiment name and
fresh formal validation before claim.

## Files

Runner:

`experiments/ei_basin023_weighted_adaptive_quadrature_dev.py`

Raw result:

`runs/ei-basin023-weighted-adaptive-quadrature-dev-v1.json`
