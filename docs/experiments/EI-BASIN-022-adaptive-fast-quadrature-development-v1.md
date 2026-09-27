# EI-BASIN-022 adaptive fast-quadrature compression development v1

Status: **DEVELOPMENT / CANDIDATE FROZEN BEFORE OUTCOME INSPECTION**

This development follows EI-BASIN-021, which established that the frozen full
B16 owner-boundary predictor transfers across the tested N6/N8/N10 pool-size
range while fixed B8 compression does not.

Upstream formal verdicts remain unchanged:

- EI-BASIN-018: SUPPORT;
- EI-BASIN-019: NO-SUPPORT;
- EI-BASIN-021: SUPPORT.

## Question

Can the full B16 coordinate be approximated under an exactly eight
**boundary-evaluation** budget by selecting contexts per state from
pre-outcome calibration-fast geometry, rather than using one fixed subset?

The rule is deliberately not another fixed 8-of-16 subset search.

## Frozen selector

For each natural dormant state:

1. generate the same frozen 16 calibration-fast proposals;
2. enumerate all `C(16,8)=12870` eight-context subsets;
3. compute each subset's mean fast vector;
4. select the lexicographically first subset minimizing Euclidean distance
   between the selected-eight fast mean and the full-sixteen fast mean;
5. evaluate owner-boundary distance only for those eight selected contexts;
6. estimate B16 as the unweighted mean of those eight boundary values.

Formally:

[
S^*(F)=
\arg\min_{|S|=8}
\left\|
\frac{1}{8}\sum_{i\in S}f_i
-
\frac{1}{16}\sum_{i=1}^{16}f_i
\right\|_2
]

and

[
\hat B_8 =
\frac{1}{8}\sum_{i\in S^*(F)} B(f_i).
]

No learned weights, shrinkage coefficient, regime label, outcome statistic, or
future rollout enters the selector.

## Outcome-independence boundary

Selector development reads only:

- already-spent N6/N8/N10 eligibility rows;
- the existing cached 16-context boundary geometry for evaluation;
- the frozen EI-BASIN-016 boundary-model artifact;
- reconstructed calibration-fast proposals.

The selector itself receives only the 16 calibration-fast vectors.

It does **not** receive:

- re-expression count/rate;
- future rollout;
- log loss against observed outcomes;
- Brier score against observed outcomes;
- future owner identity;
- spent N10 predictive verdict.

The development output explicitly records:

    outcomes_read = false
    selector_reads_boundary_values = false

The cached boundary values are used only after context selection to quantify
compression error relative to B16.

## Population

Already-spent geometry only:

- N6: **172** primary states;
- N8: **216** primary states;
- N10: **203** primary states;
- total: **591**.

## Geometry reconstruction

Primary descriptive comparison is normalized RMSE to full B16.

### Adaptive fast-mean B8

- N6 nRMSE: **0.107917**
- N8 nRMSE: **0.100121**
- N10 nRMSE: **0.106951**
- worst-regime nRMSE: **0.107917**
- mean-regime nRMSE: **0.104996**

Comparators:

| estimator | worst-regime nRMSE | mean-regime nRMSE |
|---|---:|---:|
| old fixed B8 | 0.176167 | 0.162899 |
| hash-random per-state B8 | 0.158349 | 0.156434 |
| B8P fixed subset | 0.141153 | 0.138444 |
| B8G fixed subset | 0.135998 | 0.134041 |
| **adaptive fast-mean B8** | **0.107917** | **0.104996** |

Thus the adaptive geometry rule improves the worst-regime coordinate nRMSE by:

- **0.028081** versus B8G;
- **0.033236** versus B8P;
- **0.068250** versus the old B8.

## Frozen-probability reconstruction

Using the unchanged frozen EI-BASIN-016 boundary model only as a deterministic
mapping from estimated boundary coordinate to probability:

| estimator | worst regime×block probability RMSE | mean cell RMSE |
|---|---:|---:|
| old fixed B8 | 0.060376 | 0.039527 |
| hash-random per-state B8 | 0.048976 | 0.036923 |
| B8G | 0.039451 | 0.033304 |
| B8P | 0.036415 | 0.032408 |
| **adaptive fast-mean B8** | **0.035126** | **0.026811** |

Adaptive fast-mean B8 improves mean frozen-probability reconstruction
substantially versus both fixed development candidates and also slightly
improves the worst cell versus B8P.

No outcome is involved in this comparison.

## State adaptivity

The selector does not collapse to one preferred context subset.

Across 591 states:

- unique selected subsets: **574**;
- the most frequent individual subset appears only **2** times;
- per-context inclusion fractions range from approximately **47.2%** to
  **53.0%**.

This is consistent with a genuinely state-dependent quadrature rule rather
than a hidden fixed-position preference.

## Interpretation

The positive geometry result supports a more specific hypothesis than
"another B8 subset might work":

> much of the fixed-B8 transfer loss is compatible with context
> representativeness error, and the calibration-fast geometry contains enough
> pre-outcome information to choose a substantially better eight-context
> approximation to B16.

The rule is mechanistically motivated: if local boundary distance is affine or
approximately affine in calibration-fast state, matching the selected-fast
mean to the full-fast mean directly targets the first moment needed by B16.

The result does **not** yet establish predictive transfer on future outcomes.

## Important compute caveat

The budget frozen here is:

- **16 cheap calibration-fast proposals**;
- **8 owner-boundary evaluations**.

This is not equivalent to generating only eight calibration proposals from
scratch. If proposal generation rather than boundary evaluation dominates real
cost, the wall-clock benefit may be smaller than a nominal 2x context reduction.

Any future formal contract must report both proposal cost and boundary
evaluation cost.

## Freeze boundary

At the commit containing this document, freeze:

- exactly 16 calibration-fast proposals;
- exactly 8 boundary evaluations;
- Euclidean fast-mean matching objective;
- exhaustive 8-of-16 search;
- lexicographic tie-break;
- simple unweighted boundary mean;
- no shrinkage / learned correction;
- no regime-specific parameter;
- no outcome-dependent adaptation.

Only after this freeze may already-spent N6/N8/N10 outcomes be inspected as a
post-freeze sanity check.

If spent outcomes are weak, do not tune this selector using those outcomes.
Develop any new estimator under a separately named stage.

## Files

Runner:

`experiments/ei_basin022_adaptive_fast_quadrature_dev.py`

Raw geometry-only result:

`runs/ei-basin022-adaptive-fast-quadrature-dev-v1.json`
