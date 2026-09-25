# EI-BASIN-009 incremental q50 validity — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-008 STATES ARE SPENT**

This development audit defines a minimal incremental-validity test after
EI-BASIN-008 established prospective naturalistic q50 support.

The baseline model is fixed from mechanism-level considerations before using
the spent EI-BASIN-008 outcome for any model selection.

## Question

Does q50 provide prospective predictive information beyond simple
pre-future state/history variables?

## Frozen baseline covariates

The reduced baseline contains exactly:

1. slow-separation magnitude at dormant-state selection;
2. discovery step;
3. count of owner-divergent discovery steps before selection;
4. block fixed effects.

No candidate variable search is performed.

In particular, the following are not allowed into the primary baseline:

- R_ctx;
- R_axis;
- finite-ray quantiles other than q50;
- shell exposure metrics;
- selected pair index;
- future-derived variables;
- owner identity;
- any variable chosen because it improves the spent EI-BASIN-008 fit.

## Rank formulation

To remain aligned with prior Spearman analyses and avoid arbitrary scale
transforms:

- primary outcome Y is average-ranked;
- q50 is average-ranked;
- slow separation is average-ranked;
- discovery step is average-ranked;
- owner-divergent-step count is average-ranked.

The three ranked continuous/ordinal baseline columns may be centered and scaled
for numerical stability. This does not change their column space, fitted
values, residuals, or the incremental statistic.

Block 0 is the reference block and blocks 1..3 enter as fixed-effect indicators.

## Primary incremental statistic

Let Z be the reduced baseline design.

Residualize:

    y_resid = residual(rank(Y) ~ Z)
    q_resid = residual(rank(q50) ~ Z)

Primary statistic:

    r_partial = corr(q_resid, y_resid)

This is a block-adjusted partial-Spearman-style incremental association.

Expected direction:

    r_partial < 0

## Freedman-Lane test

The held-out test will use a one-sided Freedman-Lane residual permutation:

1. fit the reduced model rank(Y) ~ Z;
2. retain reduced fitted values and residuals;
3. permute reduced-model Y residuals **within block**;
4. reconstruct pseudo-outcome:
       y_star = fitted_reduced + permuted_residual
5. residualize y_star on the same Z;
6. correlate that residual with the frozen q50 residual;
7. count permuted statistics <= observed.

This preserves the reduced baseline structure while testing the incremental
q50 association.

The held-out permutation count will be frozen before fresh data.

## Spent EI-BASIN-008 diagnostic

The fixed test form was evaluated once on the 102 now-spent EI-BASIN-008
primary states only to check numerical viability.

Results:

- n: **102**
- reduced design shape: **102 x 7**
- matrix rank: **7 / 7**
- q50 residual-variation fraction: **0.98549**

Thus q50 is not close to being linearly determined by the baseline ranks and
block effects.

For development diagnostics only:

- observed partial rank correlation: **-0.34152**
- 100,000 within-block Freedman-Lane permutations;
- extreme count: **41**
- nominal one-sided p: **0.000419996**

These spent-data values are **not confirmatory evidence** and may not be used
to change the baseline covariates, direction, test statistic, or fresh
population plan.

## Development conclusion

The proposed reduced model is full rank and leaves substantial independent q50
variation.

A fresh held-out EI-BASIN-009 experiment should:

- reuse the exact EI-BASIN-008 naturalistic discovery and prospective-future
  process on a new root family;
- keep the EI-BASIN-008 primary population gate unless changed before fresh
  data for a documented non-outcome reason;
- freeze the reduced baseline above;
- test only the incremental q50 residual association;
- use one-sided within-block Freedman-Lane permutation;
- prohibit secondary rescue.

## File

- development runner:
  `experiments/ei_basin009_incremental_validity_dev.py`
