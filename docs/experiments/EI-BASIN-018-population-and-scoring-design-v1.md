# EI-BASIN-018 eight-context compression population/scoring design v1

Status: **DESIGN ONLY / NO FRESH OUTCOME OPENED**

EI-BASIN-017 is formally closed as NO-SUPPORT.

EI-BASIN-018 validates the already-fixed next larger nested compression subset:

    **B8 = [15,10,2,0,13,1,4,12]**

This subset was fixed and passed spent development before EI-BASIN-017 fresh
outcomes were observed.

EI-BASIN-017 outcomes are not used to alter B8, the frozen model, or the
non-inferiority margin.

## Population basis

EI-BASIN-017 fresh primary counts by block:

- 52 / 64
- 43 / 64
- 55 / 64
- 46 / 64

Worst observed block yield:

    **43 / 64 = 0.671875**

Exact one-sided 90% Clopper-Pearson lower bound:

    **0.5855038466**

## Fixed fresh population

Open exactly:

    **72 worlds/block = 288 worlds total**

No staged accrual and no extra roots.

Primary common-subset gate remains:

- at least **144** primary states total;
- at least **30** primary states in every block.

At p=0.5855038466:

- P(single 72-world block has >=30 primary states) = **0.998655**;
- approximate four-block joint probability = **0.994632**.

Sample-size design uses eligibility yield only, not EI-BASIN-017 predictive
effect sizes.

## Frozen predictor family

Use the same frozen EI-BASIN-016 model artifact without refitting.

Reference:

    B16 = all 16 calibration contexts

Compressed candidate:

    B8 = contexts [15,10,2,0,13,1,4,12]

Both use the exact same frozen boundary-model feature slot, means/scales,
intercept, coefficients and probability transform.

## Formal primary A: B8 superiority over q50

State contrast:

    D_8Q = logloss(q50) - logloss(B8)

Require:

- mean D_8Q > 0;
- block-stratified paired bootstrap one-sided lower95 > 0.

## Formal primary B: B8 non-inferiority vs B16

Frozen margin remains:

    **0.01 mean state log-loss units**

State degradation:

    D_8_16 = logloss(B8) - logloss(B16)

Require:

    one-sided bootstrap upper95(D_8_16) < 0.01

## Formal verdict

- SUPPORT iff population gate and both predictive conditions pass;
- NO-SUPPORT if population gate passes but either predictive condition fails;
- INCONCLUSIVE if population gate fails.

## Interpretation

SUPPORT would validate a **50% calibration-context compression** under the
same frozen predictor and fresh proper-scoring criteria.

It would not repair or reinterpret EI-BASIN-017, which remains NO-SUPPORT.