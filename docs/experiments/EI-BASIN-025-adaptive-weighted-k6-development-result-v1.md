# EI-BASIN-025 adaptive weighted k=6 budget-frontier development result v1

Status: **GO-CANDIDATE / DEVELOPMENT ONLY**

This stage was designed in:

`b53e1c7 Design EI-BASIN-025 k6 budget frontier`

Implementation freeze:

`059b3d0 Implement EI-BASIN-025 k6 geometry development`

Reporting-only k=8 comparator-key fix:

`efca902 Fix EI-BASIN-025 k8 reference lookup`

The comparator-key fix changed no candidate calculation, gate threshold,
selector, weight rule, state population, or B6w result.

## Question

Can the EI-BASIN-024 adaptive weighted quadrature idea retain enough full-B16
reconstruction quality when the owner-boundary evaluation budget is reduced
from 8 to **6**?

This stage is outcome-independent.

It uses only the already-spent pre-EI-BASIN-024 N6/N8/N10 geometry
populations and explicitly does not read EI-BASIN-024 outcomes.

## Frozen k=6 candidate

For each state:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,6)=8008` six-context subsets;
3. select the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast mean and the full-16 fast mean;
4. solve nonnegative sum-to-one convex weights on the selected six fasts to
   minimize weighted-fast barycenter distance to the full-16 fast mean;
5. apply those weights to the six cached owner-boundary values;
6. define the compressed coordinate `B6w`.

No future outcome, re-expression rate/count, rollout, outcome log loss, outcome
Brier score, or EI-BASIN-024 outcome is used.

Raw development artifact records:

`outcomes_read = false`

`ei_basin024_outcomes_read = false`

## Population

- N6: **172**
- N8: **216**
- N10: **203**
- total: **591**

## Predeclared GO gate

The gate was frozen before execution.

The k=6 candidate had to be no worse than the prior geometry-only fixed-eight
B8G baseline on all four reconstruction criteria:

1. worst-regime coordinate nRMSE <= **0.135998**
2. mean-regime coordinate nRMSE <= **0.134041**
3. worst regime×block probability RMSE <= **0.039451**
4. mean regime×block probability RMSE <= **0.033304**

Any failure would have produced `DEVELOPMENT-NO-GO` and no fresh k=6 test.

## Coordinate reconstruction result

Per regime:

### N6

- nRMSE: **0.132273**
- RMSE: **0.006834**
- MAE: **0.004910**
- bias: **-0.000935**
- Spearman(B6w,B16): **0.987100**

### N8

- nRMSE: **0.124066**
- RMSE: **0.006887**
- MAE: **0.005082**
- bias: **-0.000148**
- Spearman(B6w,B16): **0.989329**

### N10

- nRMSE: **0.126637**
- RMSE: **0.007596**
- MAE: **0.005429**
- bias: **-0.000920**
- Spearman(B6w,B16): **0.990133**

Aggregate:

- worst-regime nRMSE: **0.132273**
- mean-regime nRMSE: **0.127659**

Gate checks:

- worst-regime: **PASS**
- mean-regime: **PASS**

## Frozen-probability reconstruction result

Across the 12 regime×block cells:

- worst-cell RMSE: **0.038396**
- mean-cell RMSE: **0.029142**

Gate checks:

- worst-cell <= 0.039451: **PASS**
- mean-cell <= 0.033304: **PASS**

The worst cell is N8 block 3 at **0.038396**, close to but still below the
predeclared ceiling.

## Weight / support behavior

The six-context weights remain non-degenerate:

- effective sample size mean: **5.768**
- median: **5.793**
- q10: **5.583**
- minimum: **4.395**

Maximum single weight:

- mean: **0.2177**
- median: **0.2134**
- q90: **0.2489**
- maximum: **0.3464**

Fast-barycenter error:

- uniform mean: **0.041219**
- weighted mean: **0.037978**
- mean weighted/uniform ratio: **0.9219**

State adaptivity:

- unique selected subsets: **565 / 591 states**
- most frequent individual subset: **2 states**
- context inclusion fractions remain broadly distributed across all 16
  proposals.

Thus k=6 does not collapse to a hidden fixed subset and does not rely on one or
two dominant weighted contexts.

## Comparison to adaptive weighted k=8

EI-BASIN-023 weighted k=8 reference:

- worst-regime coordinate nRMSE: **0.099985**
- mean-regime nRMSE: **0.096641**
- worst probability cell RMSE: **0.031494**
- mean probability cell RMSE: **0.024527**

k=6 is measurably less faithful than k=8, as expected, but it remains inside
the predeclared credibility envelope that justified a fresh test.

This is exactly the desired budget-frontier tradeoff: reconstruction quality
degrades, but not enough to fail the predeclared development gate.

## Formal development verdict

All four frozen GO checks pass.

Therefore:

# **EI-BASIN-025 = GO-CANDIDATE**

This does **not** establish k=6 predictive transfer.

It establishes only that the frozen outcome-independent k=6 estimator is
credible enough to justify a fresh preregistered transfer experiment.

## Next action

Design a new fresh confirmatory experiment, preferably under a new formal
experiment number, testing the frozen k=6 candidate across N6/N8/N10.

The fresh contract should preserve the EI-BASIN-024 comparison structure:

- Primary A: B6w superiority over frozen q50;
- Primary B: B6w non-inferiority to full B16 under the same delta=0.01 margin;
- per-regime population gates;
- overall SUPPORT only if N6, N8 and N10 all support.

No EI-BASIN-024 or EI-BASIN-025 future outcome may be used to tune the k=6
candidate before that experiment.
