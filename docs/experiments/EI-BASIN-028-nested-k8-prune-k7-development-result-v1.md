# EI-BASIN-028 nested k8-prune weighted k=7 development result v1

Status: **DEVELOPMENT-NO-GO**

Design freeze:

`5b7d20d Design EI-BASIN-028 nested k7 development`

Implementation freeze:

`0d2199e Implement EI-BASIN-028 nested k7 development`

## Purpose

EI-BASIN-028 tested whether support nesting could repair the budget
non-monotonicity exposed by EI-BASIN-027.

Instead of independently solving a global 7-of-16 subset, the candidate:

1. obtains the frozen EI-BASIN-022 adaptive k=8 support;
2. enumerates only its eight possible seven-context children;
3. re-solves convex fast-barycenter weights for each child;
4. chooses the lexicographically tie-broken child with minimum weighted-fast
   residual;
5. evaluates owner-boundary values only on that seven-context child.

Thus every k=7 support is a strict child of the already-supported adaptive k=8
support.

## Contamination boundary

The development used only the same 591 pre-EI-BASIN-024 spent geometry states.

The artifact records:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`

No future outcome or re-expression statistic entered support selection,
weighting, or development scoring.

## Frozen gate

EI-BASIN-028 reused exactly the same four gates frozen before EI-BASIN-027:

- worst-regime coordinate nRMSE <= **0.132273**
- mean-regime coordinate nRMSE <= **0.127659**
- worst regime×block probability RMSE <= **0.038396**
- mean regime×block probability RMSE <= **0.029142**

No threshold changed after the EI-BASIN-027 result.

## Coordinate reconstruction

### N6

- nRMSE: **0.110925**
- RMSE: **0.005731**
- MAE: **0.004258**
- bias: **-0.000708**
- Spearman(B7n,B16): **0.992658**

### N8

- nRMSE: **0.110547**
- RMSE: **0.006136**
- MAE: **0.004464**
- bias: **-0.000119**
- Spearman(B7n,B16): **0.989309**

### N10

- nRMSE: **0.112633**
- RMSE: **0.006756**
- MAE: **0.004826**
- bias: **+0.000842**
- Spearman(B7n,B16): **0.988847**

Aggregate:

- worst-regime nRMSE: **0.112633** — **PASS**
- mean-regime nRMSE: **0.111368** — **PASS**

Both are comfortably inside the frozen thresholds and slightly improve the
direct-k7 aggregate coordinate reconstruction.

## Frozen-probability reconstruction

Across 12 regime×block cells:

- mean-cell RMSE: **0.026762** — **PASS**
- worst-cell RMSE: **0.038751** — **FAIL**

Failing cell:

- **N10 block 1: 0.0387510**

Frozen ceiling:

- **0.038396**

Excess:

- approximately **0.0003550**
- approximately **0.92%** above the ceiling

Notably, the direct-k7 failure cell from EI-BASIN-027 was repaired:

- direct k7 N8:b3: **0.038814**
- nested k7 N8:b3: **0.030222**

But a different cell deteriorated:

- direct k7 N10:b1: **0.032672**
- nested k7 N10:b1: **0.038751**

Therefore support nesting changes where the worst-case error appears rather
than eliminating worst-cell instability.

## Weight / child behavior

The nested candidate remains non-degenerate:

- mean effective sample size: **6.547**
- median: **6.577**
- q10: **6.248**
- minimum: **4.851**

Maximum single weight:

- mean: **0.2066**
- median: **0.2037**
- q90: **0.2405**
- maximum: **0.3735**

Child diversity:

- unique seven-context children: **568 / 591**
- most frequent child: **2 states**

Weighted-fast residual:

- mean: **0.032524**
- median: **0.031593**

## Formal verdict

Frozen checks:

- worst coordinate nRMSE: **PASS**
- mean coordinate nRMSE: **PASS**
- worst probability-cell RMSE: **FAIL**
- mean probability-cell RMSE: **PASS**

Therefore:

# **EI-BASIN-028 = DEVELOPMENT-NO-GO**

No fresh nested-k7 transfer experiment may be opened for this candidate.

## Scientific interpretation

EI-BASIN-027 showed that independent k=7 support selection could improve the
fast surrogate while slightly worsening the downstream worst probability cell.

EI-BASIN-028 shows that hard support nesting is not sufficient to remove that
problem:

```text
direct global k7
    -> excellent aggregate geometry
    -> worst cell fails at N8:b3

nested child of supported k8
    -> excellent aggregate geometry
    -> N8:b3 repaired
    -> worst cell shifts to N10:b1
    -> still DEVELOPMENT-NO-GO
```

The strongest current interpretation is therefore:

> The remaining k=7 instability is not explained solely by support
> discontinuity. The calibration-fast barycenter is an informative surrogate,
> but improving it does not guarantee monotonic improvement in every
> downstream owner-boundary/probability cell.

This makes further small k=7 selector tweaks progressively less informative.

## Research decision

Do **not** open a fresh k=7 outcome bank.

Do **not** relax the worst-cell threshold.

Do **not** create a third near-identical k=7 selector merely to chase the
failing cell.

The higher-information next frontier is to retain the formally supported
adaptive weighted k=8 mechanism and attack a different cost axis:

1. reduce the **16 calibration-fast proposal** budget while preserving eight
   boundary evaluations;
2. or replace exhaustive combinatorial support search with a cheaper
   deterministic acquisition approximation;
3. later revisit boundary-evaluation budget only with a materially different
   surrogate/model, not another minor selector variant.

Raw development artifacts:

`runs/ei-basin028-nested-k8-prune-k7-dev-v1/`
