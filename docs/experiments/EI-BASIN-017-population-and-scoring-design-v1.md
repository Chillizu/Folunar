# EI-BASIN-017 four-context compression population/scoring design v1

Status: **DESIGN ONLY / NO FRESH OUTCOME OPENED**

EI-BASIN-016 is formally closed as SUPPORT.

EI-BASIN-017 validates whether the fixed four-context boundary coordinate
selected in spent development preserves the predictive quality of the
16-context boundary coordinate on a fresh population.

## Fixed compression candidate

Outcome-independent hash order:

    [15,10,2,0,13,1,4,12,6,3,14,8,7,9,5,11]

Frozen four-context subset:

    **[15,10,2,0]**

No context subset search is allowed in EI-BASIN-017.

## Population basis

EI-BASIN-016 fresh natural/common-subset counts by block:

- 51 / 64
- 45 / 64
- 45 / 64
- 54 / 64

Worst observed block yield:

    **45 / 64 = 0.703125**

Exact one-sided 90% Clopper-Pearson lower bound:

    **0.6179493380**

## Fixed fresh population

Open exactly:

    **64 worlds/block = 256 worlds total**

No staged accrual and no extra roots.

Primary common-subset gate:

- at least **144** primary states total;
- at least **30** primary states in every block.

At p=0.6179493380:

- P(single block >=30 of 64) = **0.994587**;
- approximate four-block joint probability = **0.978524**.

## Frozen model artifact

Use the same serialized EI-BASIN-016 model artifact:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Do not refit coefficients, feature scaling, intercepts, transforms, or clipping.

## Boundary coordinates

For every untreated natural dormant state compute all 16 frozen calibration
context boundary values exactly as in EI-BASIN-016.

Reference:

    B16 = mean over all 16 context values

Compressed candidate:

    B4 = mean over context indices [15,10,2,0]

Both are inserted into the **same frozen boundary-model feature slot**.

## Primary question A: B4 vs q50

Per-state primary contrast:

    D_4Q = logloss(q50 model) - logloss(B4 model)

Positive means B4 is better.

Use a block-stratified paired state bootstrap with exactly **100000**
replicates.

B4 superiority requires:

- population gate passes;
- observed mean D_4Q >0;
- one-sided bootstrap 95% lower percentile bound >0.

## Primary question B: B4 non-inferiority vs B16

Frozen development non-inferiority margin:

    **0.01 mean state log-loss units**

Per-state degradation:

    D_4_16 = logloss(B4 model) - logloss(B16 model)

Positive means B4 is worse.

Using a separate deterministic block-stratified bootstrap substream, compute
the one-sided **95% upper percentile bound** of mean D_4_16.

B4 is non-inferior iff:

    upper95(D_4_16) < **0.01**

## Formal EI-BASIN-017 verdict

- **SUPPORT** iff population gate passes, B4 superiority over q50 passes,
  and B4 non-inferiority vs B16 passes;
- **NO-SUPPORT** if the population gate passes but either predictive condition
  fails;
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue the formal verdict.

## Secondary analyses

Report but do not use for verdict:

- Spearman(B4,B16);
- Brier-score analogues;
- q50 / B4 / B16 associations with re-expression;
- per-block losses;
- prediction MAE between B4 and B16;
- calibration/sharpness summaries.

## Interpretation boundary

A SUPPORT result would establish that, for this architecture/process and frozen
model family, the four fixed contexts preserve boundary-model superiority over
q50 while remaining within 0.01 fresh log-loss of the 16-context reference.

It would validate a **75% calibration-context compression** for this predictor.

It would not establish that four contexts are universally minimal or optimal.