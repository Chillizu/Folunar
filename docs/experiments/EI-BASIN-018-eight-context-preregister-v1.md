# EI-BASIN-018 eight-context fresh compression contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-017 remains formally closed as NO-SUPPORT.

EI-BASIN-018 prospectively validates the already-fixed eight-context boundary
predictor:

    **B8 = [15,10,2,0,13,1,4,12]**

The subset was fixed in outcome-independent nested development before
EI-BASIN-017 fresh outcomes were observed.

No EI-BASIN-017 outcome is used to alter the subset, frozen model, margin or
scoring rule.

## Frozen model artifact

Use exactly:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Do not refit.

## Fresh roots

Exactly 72 worlds/block:

- block 0: **1700240826**
- block 1: **1710706532**
- block 2: **1720326810**
- block 3: **1730465780**

Root = block_base + 1000*seed_index, seed_index 0..71.

Total fresh worlds:

    **288**

## Fresh namespaces

Discovery:

    **4471052489**

Calibration:

    **4562299046**

Outcome:

    **4656302960**

Bootstrap seed:

    **1724675623**

Non-inferiority bootstrap substream:

    **1724675624**

## Discovery

Reuse the established four-pair x sixteen-step natural dormant-state
discovery contract unchanged.

## Calibration

Generate exactly 16 calibration contexts per natural state.

Define branch and pair boundary safety exactly as EI-BASIN-016/017.

Compressed predictor:

    B8 = mean over indices [15,10,2,0,13,1,4,12]

Reference:

    B16 = mean over all 16 contexts

The additional eight contexts are used only for the B16 reference.

The B8 predictor itself reads only its fixed eight contexts.

## Population freeze

Primary state requires:

- natural dormant state;
- finite positive q50;
- finite B8;
- finite B16.

Frozen gate:

- at least **144** total primary states;
- at least **30** primary states per block.

If gate fails: **INCONCLUSIVE**, and outcome must not be opened.

No extra roots or relaxed eligibility.

## Outcome

Only after population freeze, use 16 untreated future environments, H=4,
under the fresh outcome namespace.

## Seed integrity

Over 288 fresh roots:

- discovery: **36864** seeds;
- calibration: **4608** seeds;
- outcome: **18432** seeds;
- fresh spaces mutually disjoint.

Pre-preregistration audit against **34** checked prior/development spaces:

- discovery collisions: **0**;
- calibration collisions: **0**;
- outcome collisions: **0**.

## Frozen predictions

q50:

- frozen EI-BASIN-016 q50 model.

B8:

- same frozen EI-BASIN-016 boundary model, with boundary feature = B8.

B16:

- same frozen boundary model, with boundary feature = B16.

No coefficient, mean, scale, intercept or transform may change.

## Primary A: B8 superiority over q50

    D_8Q = logloss(q50) - logloss(B8)

Use exactly 100000 block-stratified paired state bootstraps with seed
**1724675623**.

Pass iff:

- observed mean D_8Q >0;
- one-sided lower95 >0.

## Primary B: B8 non-inferiority vs B16

Frozen margin:

    **0.01 mean state log-loss units**

    D_8_16 = logloss(B8) - logloss(B16)

Use exactly 100000 block-stratified paired bootstraps with seed
**1724675624**.

Pass iff:

    one-sided upper95(D_8_16) < 0.01

## Formal verdict

- SUPPORT iff population gate + Primary A + Primary B all pass;
- NO-SUPPORT if population gate passes but either primary predictive condition
  fails;
- INCONCLUSIVE if population gate fails.

## Secondary

Report Spearman(B8,B16), prediction MAE, Brier analogues, outcome associations,
and block-level losses. None may rescue formal verdict.

## Interpretation

SUPPORT would prospectively validate a **50% calibration-context compression**
for this frozen boundary predictor while preserving both superiority over q50
and predictive non-inferiority to B16.

It would not reinterpret EI-BASIN-017, which remains NO-SUPPORT.