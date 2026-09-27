# EI-BASIN-022 adaptive fast-quadrature post-freeze spent sanity v1

Status: **SPENT SANITY ONLY / NO FRESH CLAIM**

The adaptive selector was frozen before this outcome inspection.

Selector freeze commit:

`7744203 Develop adaptive B8 fast quadrature`

No selector rule, model coefficient, context budget, tie-break, or aggregation
rule was changed after opening spent outcomes.

## Frozen candidate

For each state:

- generate the frozen 16 calibration-fast proposals;
- choose the 8-of-16 subset whose fast-vector mean is closest to the full
  16-fast mean;
- compute owner-boundary distance only on those eight contexts;
- use the simple unweighted eight-value mean as the compressed boundary
  coordinate.

Boundary-evaluation budget remains exactly 8.

## Sanity contract

This is not a new formal test.

For comparison with the historical EI-BASIN-018/019 transfer contract, inspect
already-spent N6/N8/N10 outcomes and ask whether the frozen adaptive estimator
has the old transfer shape:

1. adaptive B8 superior to q50:
   `mean(logloss_q50 - logloss_adaptive) > 0` and one-sided lower95 > 0;
2. adaptive B8 non-inferior to B16 under the historical margin:
   one-sided upper95 of `logloss_adaptive - logloss_B16` < **0.01**.

Bootstrap:

- 100000 paired state-level replicates;
- resampling within block;
- descriptive sanity only.

## N6

Mean log loss:

- q50: **0.564303**
- adaptive B8: **0.488418**
- B16: **0.488375**

Adaptive over q50:

- mean: **+0.075885**
- one-sided lower95: **+0.038043**

Adaptive minus B16:

- mean: **+0.000043**
- one-sided upper95: **+0.005355**

Spent old-transfer shape: **PASS**.

## N8

Mean log loss:

- q50: **0.604269**
- adaptive B8: **0.501242**
- B16: **0.502089**

Adaptive over q50:

- mean: **+0.103027**
- one-sided lower95: **+0.049761**

Adaptive minus B16:

- mean: **-0.000847**
- one-sided upper95: **+0.003383**

Spent old-transfer shape: **PASS**.

## N10

Mean log loss:

- q50: **0.527217**
- adaptive B8: **0.484275**
- B16: **0.477445**

Adaptive over q50:

- mean: **+0.042943**
- one-sided lower95: **-0.008271**

Adaptive minus B16:

- mean: **+0.006829**
- one-sided upper95: **+0.011214**

Spent old-transfer shape: **FAIL**.

Both historical-style checks miss:

- q50 superiority lower95 remains below zero;
- B16 non-inferiority upper95 is slightly above the frozen 0.01 margin.

## Comparison with B8P spent sanity

The adaptive geometry rule materially narrows the N10 compression gap.

B8P N10:

- mean log loss: **0.489165**
- mean B8P-minus-B16: **+0.011720**
- one-sided upper95: **+0.018128**

Adaptive N10:

- mean log loss: **0.484275**
- mean adaptive-minus-B16: **+0.006829**
- one-sided upper95: **+0.011214**

Thus state-dependent fast-geometry selection recovers a substantial fraction
of the lost calibrated prediction quality, but the simple unweighted eight-
context mean is still not robust enough to claim transfer under the old
contract.

## Interpretation

This sanity result supports two statements simultaneously:

1. **fixed-position context composition was a real part of the transfer
   problem** — adaptive fast-geometry selection improves N10 materially;
2. **context selection alone is not sufficient** — the frozen eight-context
   simple mean still misses the old N10 transfer gate.

Do not tune the frozen EI-BASIN-022 selector from these spent outcomes.

The next outcome-independent direction should change the estimator class rather
than search another subset against N10 outcomes. A natural next probe is a
weighted quadrature rule whose weights are determined only by calibration-fast
geometry and are chosen to make the selected fast barycenter approximate the
full sixteen-fast barycenter.

Any such rule must be developed under a new experiment name and require a new
fresh validation before supporting a formal transfer claim.

## Files

Sanity runner:

`experiments/ei_basin022_adaptive_spent_outcome_sanity.py`

Raw sanity result:

`runs/ei-basin022-adaptive-fast-quadrature-spent-sanity-v1.json`
