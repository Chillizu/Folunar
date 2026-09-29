# EI-BASIN-026 weighted adaptive k=6 transfer result v1

Status: **NO-SUPPORT**

Per-regime statuses:

- N6 / 6 owners: **WEIGHTED-B6-TRANSFER-NO-SUPPORT**
- N8 / 8 owners: **WEIGHTED-B6-TRANSFER-SUPPORT**
- N10 / 10 owners: **WEIGHTED-B6-TRANSFER-NO-SUPPORT**

EI-BASIN-024 remains formally **SUPPORT**.
EI-BASIN-025 remains **GO-CANDIDATE / DEVELOPMENT ONLY**.

## Purpose

EI-BASIN-026 prospectively tested whether the outcome-independent adaptive
weighted k=6 compressor developed in EI-BASIN-025 could reduce the expensive
owner-boundary evaluation budget from 8 to 6 while preserving transfer across
fresh N6/N8/N10 populations.

The candidate was frozen before any EI-BASIN-026 formal world or outcome was
opened:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,6)=8008` six-context subsets;
3. choose the lexicographically first subset minimizing the distance between
   its unweighted fast barycenter and the full-16 fast barycenter;
4. solve nonnegative sum-to-one convex weights on the selected six fasts;
5. evaluate owner-boundary distance on exactly those six contexts;
6. form the weighted coordinate `B6w`;
7. map `B6w` through the unchanged frozen EI-BASIN-016 boundary model.

No EI-BASIN-024 outcome and no EI-BASIN-026 outcome was used to tune the
candidate.

## Frozen lineage

- EI-BASIN-025 design:
  `b53e1c7 Design EI-BASIN-025 k6 budget frontier`
- EI-BASIN-025 implementation:
  `059b3d0 Implement EI-BASIN-025 k6 geometry development`
- reporting-only k=8 comparator-key fix:
  `efca902 Fix EI-BASIN-025 k8 reference lookup`
- EI-BASIN-025 development GO:
  `da4a05c Record EI-BASIN-025 k6 development go`
- EI-BASIN-026 design:
  `fb5a173 Design EI-BASIN-026 k6 transfer`
- EI-BASIN-026 preregistration:
  `21f8250 Preregister EI-BASIN-026 k6 transfer`
- EI-BASIN-026 implementation freeze:
  `0246fb5 Implement EI-BASIN-026 k6 transfer`

Frozen EI-BASIN-025 candidate SHA-256:

`46e254020bdff60feafb17e84c6471384130b283c7996576b20fcd67fa4b9adb`

Frozen EI-BASIN-016 observational-model SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Frozen EI-BASIN-026 preregistration SHA-256:

`025f93d0c0e49bed8a590327ea895461ac66b056f99ba0ab9a98db5fa3f71cac`

## Pre-outcome integrity

Recovery before formal execution re-ran the focused EI-BASIN-025/026 suite:

- **10 / 10 PASS**

Arithmetic seed audit:

- zero discovery/calibration/outcome overlap within each regime;
- zero cross-regime overlap;
- all fresh generated seeds lie above the conservative prior upper numeric
  band.

The formal execution opened eligibility first, froze all three regime batches,
and only then opened outcome banks after all population gates passed.

Canonical eligibility SHA-256:

`24ff802f5288ff7dea380e5ced5ea69b75d570503cbb90c3c899f2e779f1780c`

Canonical outcome SHA-256:

`f8ff2bc9efd5a04a2174fb6dd10d53b248b7c27a12ebd47e3f275f9c1b02410a`

Post-result tracked deterministic regression:

- **310 / 310 PASS**

## Fresh population

Each regime used exactly:

- 64 worlds/block;
- 4 blocks;
- 256 worlds total;
- no staged accrual;
- no extra roots.

Frozen population gate per regime:

- >=128 primary states total;
- >=24 primary states in every block.

### N6

- worlds: **256**
- primary states: **173**
- blocks: **44 / 42 / 43 / 44**
- exclusions: **83** no natural dormant state
- gate: **PASS**

### N8

- worlds: **256**
- primary states: **198**
- blocks: **51 / 50 / 51 / 46**
- exclusions: **58** no natural dormant state
- gate: **PASS**

### N10

- worlds: **256**
- primary states: **205**
- blocks: **51 / 52 / 50 / 52**
- exclusions: **51** no natural dormant state
- gate: **PASS**

## Primary contract

### Primary A — B6w superiority over q50

Per state:

`D_6Q = logloss(q50) - logloss(B6w)`

Pass iff:

- mean > 0;
- one-sided block-stratified bootstrap lower95 > 0.

### Primary B — B6w non-inferiority to B16

Per state:

`D_616 = logloss(B6w) - logloss(B16)`

Frozen non-inferiority margin:

`delta = 0.01`

Pass iff:

- one-sided block-stratified bootstrap upper95 < 0.01.

Each inference uses **100000** paired state-level bootstrap replicates with the
preregistered regime-specific seed.

Per-regime SUPPORT requires population gate + Primary A + Primary B.
Overall SUPPORT requires all three regimes to SUPPORT.

## N6 result

Mean log loss:

- q50: **0.560562**
- B6w: **0.478254**
- B16: **0.471971**

Primary A:

- mean advantage: **+0.082308**
- one-sided lower95: **+0.050112**
- two-sided95: **[+0.044080, +0.121593]**
- **PASS**

Primary B:

- mean B6w-minus-B16 degradation: **+0.006283**
- one-sided upper95: **+0.011217**
- frozen margin: **0.010000**
- **FAIL**

Coordinate reconstruction:

- RMSE: **0.006307**
- MAE: **0.004719**
- bias: **+0.000390**
- Spearman(B6w,B16): **0.991819**

Probability reconstruction RMSE:

- **0.028506**

Weight behavior:

- mean effective sample size: **5.786**
- minimum effective sample size: **5.167**
- mean max weight: **0.2169**
- maximum single weight: **0.3062**
- unique selected subsets: **172 / 173**

Therefore:

# **N6 = WEIGHTED-B6-TRANSFER-NO-SUPPORT**

## N8 result

Mean log loss:

- q50: **0.550497**
- B6w: **0.473512**
- B16: **0.472998**

Primary A:

- mean advantage: **+0.076985**
- one-sided lower95: **+0.042462**
- two-sided95: **[+0.035493, +0.116100]**
- **PASS**

Primary B:

- mean B6w-minus-B16 degradation: **+0.000514**
- one-sided upper95: **+0.004335 < 0.01**
- two-sided95: **[-0.004048, +0.005074]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.008466**
- MAE: **0.005451**
- bias: **-0.001135**
- Spearman(B6w,B16): **0.989552**

Probability reconstruction RMSE:

- **0.027783**

Weight behavior:

- mean effective sample size: **5.760**
- minimum effective sample size: **5.119**
- mean max weight: **0.2185**
- maximum single weight: **0.2950**
- unique selected subsets: **194 / 198**

Therefore:

# **N8 = WEIGHTED-B6-TRANSFER-SUPPORT**

## N10 result

Mean log loss:

- q50: **0.539994**
- B6w: **0.463492**
- B16: **0.458117**

Primary A:

- mean advantage: **+0.076502**
- one-sided lower95: **+0.041213**
- two-sided95: **[+0.033377, +0.114498]**
- **PASS**

Primary B:

- mean B6w-minus-B16 degradation: **+0.005375**
- one-sided upper95: **+0.0100062**
- frozen margin: **0.0100000**
- excess over margin: approximately **6.18e-06**
- two-sided95: **[+0.000207, +0.010945]**
- **FAIL**

The N10 miss is numerically extremely close to the frozen boundary, but the
preregistered criterion is strict `upper95 < 0.01`. It therefore remains a
formal failure and cannot be rescued by rounding, secondary metrics, or
post-result reinterpretation.

Coordinate reconstruction:

- RMSE: **0.007125**
- MAE: **0.005303**
- bias: **-0.001310**
- Spearman(B6w,B16): **0.990268**

Probability reconstruction RMSE:

- **0.029143**

Weight behavior:

- mean effective sample size: **5.772**
- minimum effective sample size: **4.762**
- mean max weight: **0.2161**
- maximum single weight: **0.3329**
- unique selected subsets: **200 / 205**

Therefore:

# **N10 = WEIGHTED-B6-TRANSFER-NO-SUPPORT**

## Overall verdict

All three population gates passed.

All three regimes passed Primary A: B6w remains prospectively more informative
than frozen q50 under the tested model family.

Primary B passed only in N8.

N6 failed the frozen 0.01 non-inferiority margin, and N10 also failed it by a
very small amount.

Therefore the preregistered overall verdict is:

# **EI-BASIN-026 = NO-SUPPORT**

## Scientific interpretation

The compression frontier is now bounded more sharply.

The evidence chain is:

```text
full B16
    -> fresh transfer SUPPORT across tested N6/N8/N10

adaptive weighted B8
    -> fresh transfer SUPPORT across tested N6/N8/N10

adaptive weighted B6
    -> beats q50 in N6/N8/N10
    -> non-inferior to B16 in N8
    -> misses frozen non-inferiority in N6
    -> misses frozen non-inferiority in N10
    -> overall NO-SUPPORT
```

The strongest defensible reading is:

> Reducing from eight to six expensive owner-boundary evaluations retains a
> strong boundary signal, but under the frozen 0.01 non-inferiority contract
> six evaluations are not sufficient for robust transfer across all tested
> N6/N8/N10 regimes.

This is not evidence that the k=6 coordinate is useless. It prospectively
beats q50 in every regime and preserves very high rank agreement with B16.
The failure is specifically the stronger claim that six evaluations preserve
the full-B16 predictive performance within the preregistered margin across all
three regimes.

The result also leaves a narrow frontier rather than a binary collapse:
adaptive B8 is supported, while adaptive B6 is not supported under the current
contract.

## What this does not prove

EI-BASIN-026 does **not** prove:

- that 8 is globally minimal;
- that every k=7 design would transfer;
- that no different outcome-independent k=6 estimator could transfer;
- that the 0.01 non-inferiority margin is a natural constant;
- that the 16 calibration-fast proposal budget is optimal;
- that the exhaustive subset search is necessary;
- transfer outside N6/N8/N10;
- semantic interest, desire, curiosity, awareness, or prospective utility.

The failed result must not be used to retune this frozen k=6 candidate and then
relabel the same evidence as confirmatory.

## Next high-information directions

Without outcome-tuning EI-BASIN-026:

1. treat k=6 as a formal NO-SUPPORT boundary for this frozen algorithm;
2. consider an outcome-independent k=7 development test if the scientific goal
   is to localize the minimum tested boundary-evaluation budget;
3. separately investigate the 16-proposal cost frontier;
4. separately replace exhaustive subset enumeration with a cheaper
   deterministic acquisition approximation;
5. reserve any fresh transfer claim for a newly preregistered candidate and
   fresh seed namespace.

Raw frozen execution:

`runs/ei-basin026-weighted-adaptive-k6-transfer-v1/`
