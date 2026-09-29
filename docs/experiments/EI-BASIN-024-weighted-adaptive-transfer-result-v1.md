# EI-BASIN-024 weighted adaptive B8 transfer result v1

Status: **SUPPORT**

Per-regime statuses:

- N6 / 6 owners / 48 handles: **WEIGHTED-B8-TRANSFER-SUPPORT**
- N8 / 8 owners / 64 handles: **WEIGHTED-B8-TRANSFER-SUPPORT**
- N10 / 10 owners / 80 handles: **WEIGHTED-B8-TRANSFER-SUPPORT**

EI-BASIN-019 remains formally **NO-SUPPORT**.
EI-BASIN-021 remains formally **SUPPORT**.

## Purpose

EI-BASIN-024 prospectively tested whether the frozen state-adaptive,
geometry-weighted eight-context compressor developed in EI-BASIN-022/023 can
transfer across N6/N8/N10 while retaining the historical eight-boundary-
evaluation budget.

The candidate was frozen before this fresh experiment:

1. generate the same 16 calibration-fast proposals;
2. select 8 contexts by minimizing distance between the selected-eight
   unweighted fast mean and the full-sixteen fast mean;
3. solve nonnegative sum-to-one convex weights minimizing selected-fast
   barycenter error to the full-sixteen fast barycenter;
4. evaluate owner-boundary distance on exactly those 8 selected contexts;
5. compute the weighted coordinate `B8w`;
6. map `B8w` through the unchanged frozen EI-BASIN-016 boundary model.

No future outcome is used to select contexts or weights.

## Frozen lineage

- EI-BASIN-022 selector freeze: `7744203 Develop adaptive B8 fast quadrature`
- EI-BASIN-023 weight freeze: `d835efc Develop weighted adaptive B8 quadrature`
- EI-BASIN-024 design: `3887b53 Design EI-BASIN-024 adaptive transfer`
- EI-BASIN-024 preregistration: `dd39f86 Preregister EI-BASIN-024 adaptive transfer`
- EI-BASIN-024 implementation freeze:
  `b8b2d7e Implement EI-BASIN-024 weighted adaptive transfer`

Frozen observational model SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Frozen EI-BASIN-024 preregistration SHA-256:

`799463d58b63ce50c6b0045f2b9defdd0ab737e484c0500b690fc48341ce24c2`

Frozen EI-BASIN-022 algorithm SHA-256:

`72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc`

Frozen EI-BASIN-023 algorithm SHA-256:

`90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885`

## Pre-outcome implementation gates

Before formal outcome opening:

- EI-008 diff against historical freeze: empty;
- EI-BASIN-024 preregistration diff from `dd39f86`: empty;
- arithmetic seed audit: PASS;
- original tracked deterministic regression: **294 / 294 PASS**;
- six new 022/023/024 algorithm/contract tests: **6 / 6 PASS**;
- combined implementation-freeze regression: **300 / 300 PASS**.

The new tests explicitly cover:

- adaptive 8-of-16 selector objective and lexicographic tie-break;
- deterministic convex weights;
- nonnegative weights summing to one;
- weighted fast-barycenter residual not worse than uniform;
- frozen artifact hash guards;
- EI-BASIN-024 seed-space contract;
- EI-BASIN-024 population gate semantics.

## Fresh population

Each regime used exactly:

- 64 worlds/block;
- 4 blocks;
- 256 worlds total;
- no staged accrual;
- no extra roots.

Population gate per regime:

- >=128 primary states total;
- >=24 primary states in every block.

### N6

- worlds: **256**
- natural dormant / primary states: **184**
- blocks: **44 / 50 / 43 / 47**
- population gate: **PASS**
- exclusions: **72** no natural dormant state

### N8

- worlds: **256**
- natural dormant / primary states: **182**
- blocks: **47 / 44 / 41 / 50**
- population gate: **PASS**
- exclusions: **74** no natural dormant state

### N10

- worlds: **256**
- natural dormant / primary states: **201**
- blocks: **50 / 50 / 45 / 56**
- population gate: **PASS**
- exclusions: **55** no natural dormant state

Canonical eligibility SHA-256:

`316a4aec60daa93d4464b70b5d18f670f7899c2a70279490bae06b769875564a`

## Primary contract

### Primary A — superiority over q50

Per state:

`D_8Q = logloss(q50) - logloss(B8w)`

Pass iff:

- mean > 0;
- one-sided block-stratified bootstrap lower95 > 0.

### Primary B — non-inferiority to B16

Per state:

`D_816 = logloss(B8w) - logloss(B16)`

Frozen non-inferiority margin:

`delta = 0.01`

Pass iff:

- one-sided block-stratified bootstrap upper95 < 0.01.

Each inference uses **100000** paired state-level bootstrap replicates and the
preregistered regime-specific seed.

Per-regime SUPPORT requires population gate + A + B.
Overall SUPPORT requires all three regimes to SUPPORT.

## N6 result

Mean log loss:

- q50: **0.566416**
- B8w: **0.471981**
- B16: **0.469609**

Primary A, B8w over q50:

- mean advantage: **+0.094435**
- one-sided lower95: **+0.061889**
- two-sided95: **[+0.055285, +0.132405]**
- **PASS**

Primary B, B8w minus B16:

- mean degradation: **+0.002372**
- one-sided upper95: **+0.007412 < 0.01**
- two-sided95: **[-0.003256, +0.008449]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.006431**
- MAE: **0.004388**
- bias: **+0.000145**
- Spearman(B8w,B16): **0.990975**

B8w outcome Spearman:

- **-0.623677**

Weight behavior:

- mean effective sample size: **7.606**
- minimum effective sample size: **6.220**
- mean max weight: **0.1742**
- maximum single weight: **0.2832**
- unique selected subsets: **183 / 184 states**

Therefore:

# **N6 = WEIGHTED-B8-TRANSFER-SUPPORT**

## N8 result

Mean log loss:

- q50: **0.550405**
- B8w: **0.471381**
- B16: **0.472825**

Primary A:

- mean advantage: **+0.079024**
- one-sided lower95: **+0.044015**
- two-sided95: **[+0.037417, +0.122283]**
- **PASS**

Primary B:

- mean B8w-minus-B16: **-0.001443**
- one-sided upper95: **+0.002465 < 0.01**
- two-sided95: **[-0.005957, +0.003272]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.006636**
- MAE: **0.004715**
- bias: **+0.000709**
- Spearman(B8w,B16): **0.990194**

B8w outcome Spearman:

- **-0.696884**

Weight behavior:

- mean effective sample size: **7.594**
- minimum effective sample size: **6.002**
- mean max weight: **0.1738**
- maximum single weight: **0.2522**
- unique selected subsets: **180 / 182 states**

Therefore:

# **N8 = WEIGHTED-B8-TRANSFER-SUPPORT**

## N10 result

This is the critical transfer regime because fixed B8 compression failed here
in EI-BASIN-019.

Mean log loss:

- q50: **0.554482**
- B8w: **0.461416**
- B16: **0.458437**

Primary A:

- mean advantage: **+0.093067**
- one-sided lower95: **+0.058007**
- two-sided95: **[+0.051133, +0.133932]**
- **PASS**

Primary B:

- mean B8w-minus-B16 degradation: **+0.002979**
- one-sided upper95: **+0.006966 < 0.01**
- two-sided95: **[-0.001559, +0.007776]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.005262**
- MAE: **0.003852**
- bias: **+0.000392**
- Spearman(B8w,B16): **0.993177**

B8w outcome Spearman:

- **-0.692055**

Weight behavior:

- mean effective sample size: **7.646**
- minimum effective sample size: **6.935**
- mean max weight: **0.1695**
- maximum single weight: **0.2402**
- unique selected subsets: **201 / 201 states**

Therefore:

# **N10 = WEIGHTED-B8-TRANSFER-SUPPORT**

## Overall verdict

All population gates passed.

All three regimes passed Primary A.

All three regimes passed Primary B.

Therefore the frozen preregistered verdict is:

# **EI-BASIN-024 = SUPPORT**

## Scientific interpretation

EI-BASIN-024 closes the specific compression-transfer failure exposed by
EI-BASIN-019 under the tested N6/N8/N10 contracts.

The evidence chain is now:

```text
full B16 owner-boundary coordinate
    -> prospective SUPPORT in N8 (EI-BASIN-016)
    -> fresh full-coordinate transfer SUPPORT in N6/N10 (EI-BASIN-021)

fixed-position B8
    -> SUPPORT in N8 (EI-BASIN-018)
    -> N6 transfer SUPPORT
    -> N10 transfer NO-SUPPORT (EI-BASIN-019)

state-adaptive support + geometry-only convex weights
    -> fresh N6 SUPPORT
    -> fresh N8 SUPPORT
    -> fresh N10 SUPPORT (EI-BASIN-024)
```

The strongest defensible reading is therefore:

> eight boundary evaluations are sufficient under the tested regimes, but
> one globally fixed eight-context subset is not. The missing ingredient was
> state-dependent quadrature support and aggregation derived from pre-outcome
> calibration-fast geometry.

This is stronger than saying that another fixed subset happened to work.

The candidate uses almost all eight selected contexts in practice: effective
sample size remains around 7.6, so the gain is not produced by collapsing the
weight vector onto one or two contexts.

The result also supports the local low-dimensional / quadrature interpretation
of the owner-boundary coordinate: a state-specific eight-point weighted
barycentric approximation preserves enough of the sixteen-context coordinate
to retain calibrated predictive transfer across the tested pool-size range.

## What this does not prove

EI-BASIN-024 does **not** prove:

- universal transfer to owner counts outside N6/N8/N10;
- that 8 is the globally minimal boundary-evaluation budget;
- that 16 calibration-fast proposals are free;
- that the same quadrature works under different world generators;
- that the boundary coordinate is a universal sufficient statistic;
- semantic interest, desire, curiosity, awareness, or prospective utility.

The compute contract remains:

- 16 cheap calibration-fast proposals;
- 8 owner-boundary evaluations;
- exhaustive 8-of-16 support search;
- one 8-variable convex weight solve.

Thus the result halves **boundary-evaluation count**, not necessarily total
wall-clock cost.

## Execution recovery / reproducibility note

MioDesk imposes a 600-second outer execution limit.

Two all-regime eligibility invocations were terminated by that wrapper before
the stock runner wrote its all-at-once eligibility file.

No outcome had been opened.

Recovery therefore re-executed the same committed deterministic
`_eligibility_world` function from implementation commit `b8b2d7e` on the
same preregistered roots and namespaces separately for N6, N8 and N10.
Each complete 256-row regime batch was frozen and hashed, then concatenated in
the preregistered regime order.

Batch eligibility SHA-256:

- N6:
  `df7ec5928e12a8df07fbc0b8a5aa81c1c84cbfec09e423f0236cf8a0911df64a`
- N8:
  `da335d2bd0085ea78c9b63c4a8adccc0c366c3a5c53663b6df9364d254020678`
- N10:
  `ef91968428cd071a16625c0d41126d0e714915da2a4bbdc05449e78540980de7`

The stock outcome-phase wrapper also exposed a non-scientific serialization
bug: JSON converts integer `primary_by_block` keys to strings, while the
stock function compared the deserialized gate directly with a freshly computed
integer-key gate.

No threshold, population, selector, weight rule, model, seed, or outcome
function was changed.

The recovery wrapper normalized only these serialized key types, verified the
frozen canonical eligibility SHA-256, then called the same committed
`_outcome_world` and `_score_regime` functions.

To avoid another 600-second wrapper failure, outcomes were executed by regime
and frozen separately before canonical concatenation.

Batch outcome SHA-256:

- N6:
  `4a1ce78187cb3abb95edaf00617e91fd433a2670130ed09047523a50c29e6fc2`
- N8:
  `d4e5d595b8cea4795c403335d73e2ea50933f0978689fb93ae64dc3f1742df46`
- N10:
  `f1cb517c685f2bb72c24653d825920bbc49df38748a376d8cedd02eae50ecff1`

Canonical outcome SHA-256:

`a1836a43b2eee77161ef5a0683a9e0d1a271b34fb89c26473efe82bbf7f9e9cb`

This recovery changed execution orchestration only:

`scientific_algorithm_changed = false`

## Post-result integrity

After outcome scoring:

- EI-008 frozen candidate diff remains empty;
- EI-BASIN-024 preregistration diff remains empty;
- EI-BASIN-016 model hash unchanged;
- EI-BASIN-022 algorithm hash unchanged;
- EI-BASIN-023 algorithm hash unchanged;
- exact fresh seed spaces remain internally and cross-regime disjoint;
- unique tracked regression: **300 / 300 PASS**.

## Raw result

`runs/ei-basin024-weighted-adaptive-transfer-heldout-v1/`

Canonical files include:

- `eligibility_rows.jsonl`
- `eligibility_phase.json`
- `outcome_rows.jsonl`
- `summary.json`

## Next research direction

Do not retune EI-BASIN-024 from these outcomes.

The main question has shifted.

The immediate compression question is no longer:

> can eight contexts transfer at all?

Under the tested contract, the answer is now yes.

Higher-information next probes are:

1. **budget frontier** — prospectively test whether adaptive weighted k=6 or
   k=4 can retain transfer, with candidate selection remaining outcome-free;
2. **proposal-cost frontier** — reduce the 16 calibration-fast proposals rather
   than only boundary evaluations;
3. **algorithmic approximation** — replace exhaustive C(16,8) search with a
   cheaper deterministic acquisition rule and test equivalence;
4. **regime extrapolation** — only after a new preregistration, test owner
   counts outside N6/N8/N10;
5. **mechanistic compression error** — characterize which local geometry makes
   B8w diverge from B16 without using future outcome to tune the estimator.

EI-BASIN-019 must remain NO-SUPPORT.
EI-BASIN-021 remains the full-coordinate transfer result.
EI-BASIN-024 is the first fresh evidence that **state-adaptive weighted
eight-context compression restores transfer across N6/N8/N10**.
