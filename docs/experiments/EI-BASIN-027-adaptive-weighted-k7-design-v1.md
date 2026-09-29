# EI-BASIN-027 adaptive weighted k=7 budget-frontier design v1

Status: **DEVELOPMENT DESIGN / OUTCOME-INDEPENDENT**

EI-BASIN-026 formally returned **NO-SUPPORT** for the frozen adaptive weighted
k=6 transfer candidate: B6w beat q50 in N6/N8/N10, but the frozen 0.01
non-inferiority-to-B16 criterion failed in N6 and N10.

This stage does not retune k=6 from those outcomes.

## Question

Does the same pre-outcome calibration-fast geometry produce a credible
**seven-boundary-evaluation** approximation to full B16, thereby localizing the
tested budget frontier between supported adaptive B8 and unsupported adaptive
B6?

## Development source

Use only the same already-spent pre-EI-BASIN-024 geometry populations used by
EI-BASIN-025:

- N6: 172 states;
- N8: 216 states;
- N10: 203 states;
- total: 591 states.

Allowed inputs:

- spent eligibility rows;
- frozen 16-context owner-boundary geometry cache;
- deterministically reconstructed calibration-fast proposals;
- frozen EI-BASIN-016 boundary-model coefficients for B-to-probability
  reconstruction.

Forbidden during development:

- EI-BASIN-024 future outcomes;
- EI-BASIN-026 future outcomes;
- any re-expression count/rate;
- future rollout;
- outcome log loss or Brier score;
- future owner identity;
- regime-specific outcome tuning.

The development artifact must record:

`outcomes_read = false`

`ei_basin024_outcomes_read = false`

`ei_basin026_outcomes_read = false`

## Frozen k=7 candidate class

For each state:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,7)=11440` seven-context subsets;
3. select the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast mean and the full-16 fast mean;
4. solve nonnegative sum-to-one convex weights on the selected seven fasts,
   minimizing weighted-fast barycenter distance to the full-16 fast mean;
5. evaluate the cached owner-boundary values on exactly those seven contexts;
6. define `B7w` as the convex weighted boundary mean.

Weight solve:

- SLSQP;
- uniform 1/7 initialization;
- bounds [0,1];
- exact equality sum(w)=1;
- ftol = 1e-14;
- maxiter = 300;
- no regularizer;
- no learned correction;
- no regime-specific parameter.

## Development gate

Because k=6 already passed the older fixed-B8G credibility gate yet failed
fresh transfer, EI-BASIN-027 uses a stricter outcome-independent monotonicity
gate derived only from the **EI-BASIN-025 development geometry**, not from
EI-BASIN-026 outcomes.

Frozen EI-BASIN-025 k=6 development metrics:

- worst-regime coordinate nRMSE: **0.132273**
- mean-regime coordinate nRMSE: **0.127659**
- worst regime×block frozen-probability RMSE: **0.038396**
- mean regime×block frozen-probability RMSE: **0.029142**

EI-BASIN-027 is **GO-CANDIDATE** only if k=7 is no worse than k=6 on all four
aggregate reconstruction metrics:

1. worst-regime nRMSE(B7w,B16) <= **0.132273**;
2. mean-regime nRMSE(B7w,B16) <= **0.127659**;
3. worst regime×block RMSE(p(B7w)-p(B16)) <= **0.038396**;
4. mean regime×block RMSE(p(B7w)-p(B16)) <= **0.029142**.

This is a development-screening gate only. Passing it does not imply transfer.

If any condition fails:

`DEVELOPMENT-NO-GO`

No threshold may be relaxed after execution.

## Descriptive diagnostics

Report but do not use to rescue a failed gate:

- per-regime RMSE / nRMSE / MAE / bias;
- per-cell frozen-probability RMSE / MAE / bias;
- Spearman(B7w,B16);
- selected-subset diversity;
- context inclusion frequencies;
- weight effective sample size;
- maximum single weight;
- uniform vs weighted fast-barycenter error;
- comparison to adaptive weighted k=6;
- comparison to adaptive weighted k=8.

## Fresh-test boundary

A fresh k=7 transfer experiment may be designed only if this outcome-independent
development gate passes.

Any later transfer test must:

- freeze the k=7 algorithm before opening fresh roots;
- use new seed namespaces;
- preregister population and primary criteria;
- preserve the same strict interpretation of the 0.01 non-inferiority margin;
- never reuse EI-BASIN-026 outcomes as confirmatory evidence.

## Scientific scope

A GO would mean only that k=7 is a credible outcome-independent candidate for a
fresh transfer test.

It would not mean that k=7 transfers, that 7 is minimal, that 8 is minimal, or
that the 16-proposal generation cost has been solved.
