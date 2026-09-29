# EI-BASIN-027 adaptive weighted k=7 development result v1

Status: **DEVELOPMENT-NO-GO**

This stage was designed in:

`34b5509 Design EI-BASIN-027 k7 budget frontier`

Implementation freeze:

`1466767 Implement EI-BASIN-027 k7 geometry development`

## Question

Can the same outcome-independent calibration-fast geometry produce a credible
seven-boundary-evaluation approximation to full B16, localizing the tested
frontier between supported adaptive B8 and unsupported adaptive B6?

## Development source and contamination boundary

The experiment used only the same already-spent pre-EI-BASIN-024 geometry
population as EI-BASIN-025:

- N6: **172**
- N8: **216**
- N10: **203**
- total: **591**

The artifact explicitly records:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`

No future outcome, re-expression count/rate, outcome log loss/Brier, or future
owner identity entered candidate construction or evaluation.

## Frozen k=7 rule

For each state:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,7)=11440` seven-context subsets;
3. choose the lexicographically first subset minimizing unweighted fast-
   barycenter distance to the full-16 fast barycenter;
4. solve nonnegative sum-to-one convex weights on those seven fasts;
5. apply the weights to the cached owner-boundary values;
6. define the compressed coordinate `B7w`.

The solver remains SLSQP with uniform 1/7 initialization, [0,1] bounds, exact
sum-to-one, ftol 1e-14, maxiter 300, and no learned or regime-specific
correction.

## Frozen development gate

Because k=6 passed the older B8G credibility gate but later failed fresh
transfer, EI-BASIN-027 required k=7 to be no worse than the **EI-BASIN-025
development geometry** on all four aggregate reconstruction metrics.

Frozen thresholds:

- worst-regime coordinate nRMSE <= **0.132273**
- mean-regime coordinate nRMSE <= **0.127659**
- worst regime×block probability RMSE <= **0.038396**
- mean regime×block probability RMSE <= **0.029142**

These thresholds were frozen before EI-BASIN-027 execution and do not use
EI-BASIN-026 outcome magnitudes.

## Coordinate reconstruction

### N6

- nRMSE: **0.113527**
- RMSE: **0.005865**
- MAE: **0.004469**
- bias: **-0.000329**
- Spearman(B7w,B16): **0.992250**

### N8

- nRMSE: **0.116226**
- RMSE: **0.006452**
- MAE: **0.004630**
- bias: **-0.000295**
- Spearman(B7w,B16): **0.990376**

### N10

- nRMSE: **0.111101**
- RMSE: **0.006664**
- MAE: **0.004885**
- bias: **-0.000204**
- Spearman(B7w,B16): **0.988251**

Aggregate:

- worst-regime nRMSE: **0.116226**
- mean-regime nRMSE: **0.113618**

Both coordinate gates **PASS** and improve substantially over k=6 development.

## Frozen-probability reconstruction

Across the 12 regime×block cells:

- mean-cell RMSE: **0.027408** — **PASS**
- worst-cell RMSE: **0.038814** — **FAIL**

The failing cell is:

- **N8 block 3: 0.0388136**

The frozen ceiling is:

- **0.038396**

Excess:

- approximately **0.0004177**
- approximately **1.09%** above the frozen ceiling

The previous k=6 development worst cell was also N8 block 3:

- k=6 N8 block 3: **0.0383959**

Thus k=7 improves the aggregate coordinate metrics and mean probability
reconstruction, but its independently re-selected seven-context support makes
the worst downstream probability cell slightly worse rather than monotonic.

## Weight / support behavior

The k=7 weights remain non-degenerate:

- mean effective sample size: **6.713**
- median: **6.746**
- q10: **6.499**
- minimum: **5.718**

Maximum single weight:

- mean: **0.1906**
- median: **0.1871**
- q90: **0.2168**
- maximum: **0.2816**

Fast-barycenter error:

- uniform mean: **0.035780**
- weighted mean: **0.032612**
- weighted/uniform mean ratio: **0.9110**

Support remains strongly state-dependent:

- unique selected subsets: **576 / 591**
- most frequent subset: **2 states**

The NO-GO is therefore not caused by a degenerate one-context weighting
collapse.

## Formal development verdict

Frozen checks:

- worst coordinate nRMSE: **PASS**
- mean coordinate nRMSE: **PASS**
- worst probability cell RMSE: **FAIL**
- mean probability cell RMSE: **PASS**

Therefore:

# **EI-BASIN-027 = DEVELOPMENT-NO-GO**

No fresh k=7 transfer bank may be opened for this candidate.

The failed worst-cell gate must not be rounded away or relaxed after seeing the
result.

## Scientific interpretation

The direct independently optimized k-of-16 selector is **not budget-monotonic**
with respect to the downstream frozen probability reconstruction.

Going from k=6 to k=7:

- improves coordinate reconstruction strongly;
- improves mean downstream probability reconstruction;
- but slightly worsens the single worst regime×block cell.

That is mechanistically plausible because each k value independently chooses a
different subset by an unweighted fast-barycenter objective before convex
reweighting. The k=7 support is not constrained to contain the k=6 support or
to descend from the supported k=8 support.

This suggests that the next useful question is not simply "try another k=7
threshold", but whether a **nested support construction** restores a monotonic
budget frontier while remaining strictly outcome-independent.

## What this does not prove

EI-BASIN-027 does not prove:

- that all k=7 estimators fail;
- that k=7 cannot transfer;
- that k=8 is globally minimal;
- that the 0.038396 cell ceiling is a natural constant;
- that N8 block 3 is intrinsically special outside this spent development
  population;
- that outcome-informed retuning of this candidate would be legitimate
  confirmatory evidence.

## Next action

Before designing a new fresh test:

1. run an outcome-independent diagnostic on the spent development rows,
   especially N8 block 3;
2. quantify k6/k7 support overlap, state-level error changes, and whether the
   k=7 regression is concentrated in a few states;
3. if supported mechanistically, develop a **nested k7** candidate derived from
   the frozen k6 or k8 fast-geometry support rather than independently solving
   a new 7-of-16 subset;
4. use a new development number and freeze its gate before execution.

Raw development artifacts:

`runs/ei-basin027-adaptive-weighted-k7-dev-v1/`
