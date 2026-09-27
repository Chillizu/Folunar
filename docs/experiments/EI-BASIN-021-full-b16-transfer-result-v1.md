# EI-BASIN-021 full-B16 pool-size transfer result v1

Status: **SUPPORT**

Per-regime statuses:

- N6 / 6 owners / 48 handles: **FULL-TRANSFER-SUPPORT**
- N10 / 10 owners / 80 handles: **FULL-TRANSFER-SUPPORT**

EI-BASIN-019 remains formally closed as **NO-SUPPORT**.

EI-BASIN-020 remains development-only.

## Purpose

EI-BASIN-021 removes compression from the transfer question.

It asks whether the already-frozen full sixteen-context owner-boundary
observational predictor B16 transfers from the historical N8 / 64-handle regime
to both:

- N6 / 48 handles;
- N10 / 80 handles.

No B8, B8G or B8P coordinate enters the formal verdict.

## Frozen artifacts

Design:

- `db7afeb Design EI-BASIN-021 full-B16 transfer`

Preregistration:

- `docs/experiments/EI-BASIN-021-full-b16-transfer-preregister-v1.md`
- `1484553 Preregister EI-BASIN-021 full-B16 transfer`

Validator:

- `experiments/ei_basin021_full_b16_transfer.py`
- `e0fdf34 Implement EI-BASIN-021 full-B16 transfer validator`

Frozen observational model artifact:

- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- SHA-256:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

No model coefficient, scale, feature transform or intercept was refit.

## Fresh populations

Each regime used exactly:

    64 worlds/block x 4 blocks = 256 worlds

### N6

Primary natural states:

- **184 / 256**

Block counts:

- 49 / 46 / 44 / 45

Population gate:

- required >=128 total and >=24/block
- **PASS**

Exclusions:

- no natural dormant state: **72**
- other primary exclusions: **0**

### N10

Primary natural states:

- **213 / 256**

Block counts:

- 53 / 51 / 55 / 54

Population gate:

- **PASS**

Exclusions:

- no natural dormant state: **43**
- other primary exclusions: **0**

## N6 fresh full-B16 transfer

Mean log loss:

- q50: **0.577828**
- B16: **0.512789**

Primary contrast:

    D_16Q = logloss(q50) - logloss(B16)

Observed mean:

    **+0.065040**

Preregistered block-stratified paired bootstrap:

- 100000 replicates
- seed **782793188**

One-sided lower95:

    **+0.011508**

Two-sided95:

    **[-0.000235, +0.120871]**

The preregistered formal rule uses the one-sided lower bound.

Therefore:

# **N6 = FULL-TRANSFER-SUPPORT**

Secondary Brier:

- q50: **0.198221**
- B16: **0.163762**
- mean improvement: **+0.034460**
- one-sided lower95: **+0.019132**

Fresh B16 vs future re-expression:

- Spearman rho: **-0.652098**

Block mean log loss:

- block0: q50 0.57825, B16 0.50120
- block1: q50 0.63329, B16 0.52568
- block2: q50 0.50109, B16 0.56233
- block3: q50 0.59571, B16 0.46379

Three blocks favor B16 strongly; block2 reverses numerically, but the formal
block-stratified aggregate passes.

## N10 fresh full-B16 transfer

Mean log loss:

- q50: **0.572629**
- B16: **0.496614**

Primary contrast observed mean:

    **+0.076015**

Preregistered block-stratified paired bootstrap:

- 100000 replicates
- seed **1688640528**

One-sided lower95:

    **+0.030159**

Two-sided95:

    **[+0.020555, +0.127028]**

Therefore:

# **N10 = FULL-TRANSFER-SUPPORT**

Secondary Brier:

- q50: **0.194363**
- B16: **0.155151**
- mean improvement: **+0.039212**
- one-sided lower95: **+0.025813**

Fresh B16 vs future re-expression:

- Spearman rho: **-0.596719**

Block mean log loss:

- block0: q50 0.61152, B16 0.51447
- block1: q50 0.44787, B16 0.35473
- block2: q50 0.64383, B16 0.53587
- block3: q50 0.57977, B16 0.57312

All four N10 blocks favor B16 numerically.

## Overall formal verdict

The preregistered rule requires both regimes to be FULL-TRANSFER-SUPPORT.

Both pass.

Therefore:

# **EI-BASIN-021 = SUPPORT**

## Mechanistic interpretation

This result sharply localizes the EI-BASIN-019 N10 failure.

EI-BASIN-019 showed:

- frozen compressed B8 transfers to N6;
- frozen compressed B8 fails the transfer contract at N10.

EI-BASIN-021 now shows:

- the full B16 frozen predictor transfers to N6;
- the full B16 frozen predictor also transfers to N10.

Therefore the strongest supported interpretation is:

> the owner-boundary reaction-coordinate/predictor itself transfers across the
> tested pool-size range, while the eight-context compression does not preserve
> that transfer at N10.

In other words, the N10 failure is now localized to **compression**, not to the
existence or utility of the full local owner-boundary coordinate.

This is stronger than the spent EI-BASIN-019 diagnostic alone because B16
transfer has now been demonstrated on new roots and new outcomes under a
preregistered contract.

## Relationship to EI-BASIN-020

EI-BASIN-020 explored outcome-independent eight-context selectors after the
EI-BASIN-019 failure.

Those developments remain useful for understanding compression, but they do not
alter EI-BASIN-021.

EI-BASIN-021 shows that any future compression work should be judged against a
full coordinate that is itself fresh-transfer capable across N6/N10.

## Execution chronology

The original frozen EI-BASIN-021 runner completed and froze all **512**
eligibility rows before the outer MioDesk command wrapper reached its 600-second
limit during outcome execution.

At that point:

- N6 population was frozen;
- N10 population was frozen;
- both population gates had passed;
- all q50/B16 frozen predictions were already fixed.

Outcome phases were then resumed separately from the complete frozen eligibility
file using the same committed `e0fdf34` functions, roots, namespaces,
predictions and bootstrap seeds.

No discovery, eligibility row, model parameter, threshold or population was
regenerated or altered.

Final outcome rows:

- N6: **184**
- N10: **213**
- combined: **397**

## Integrity

Post-run checks:

- EI-008 frozen candidate diff from `9e8ce7c`: empty;
- EI-BASIN-021 preregistration diff from `1484553`: empty;
- frozen EI-BASIN-016 model hash unchanged;
- deterministic tracked regression: **294 / 294 PASS**.

Fresh seeds per regime:

- discovery: **32768**
- calibration: **4096**
- outcome: **16384**

Within each regime:

- discovery/calibration overlap: 0
- discovery/outcome overlap: 0
- calibration/outcome overlap: 0

Across N6/N10:

- all cross-space overlap checks: 0

Pre-preregistration exact audit against **40** checked historical/development
seed spaces:

- N6 collisions: **0 / 0 / 0**
- N10 collisions: **0 / 0 / 0**

## What EI-BASIN-021 establishes

Within the tested architecture/process and pool-size range:

1. full B16 remains prospectively predictive under moderate pool contraction;
2. full B16 remains prospectively predictive under moderate pool expansion;
3. full B16 outperforms frozen q50 under the preregistered fresh proper-scoring
   test in both N6 and N10;
4. the EI-BASIN-019 N10 failure is therefore not a full-coordinate transfer
   failure.

## What it does not establish

It does not establish:

- universal transfer to arbitrary pool sizes;
- that 16 contexts are always necessary;
- a universal compressed context subset;
- transfer to arbitrary memory-generation regimes;
- universal predictive sufficiency;
- consciousness, awareness, desire, curiosity, selfhood or subjective
  salience.

## Next research direction

The compression problem is now cleanly separated from reaction-coordinate
transfer.

The highest-information next target is an **outcome-independent compression
rule that is stable across pool-size regimes**, evaluated against the now
validated transferable B16 reference.

Do not reinterpret EI-BASIN-019 as SUPPORT.

A new compressed fresh contract should only be opened after the compression
selector itself is frozen without using fresh outcomes.

## Raw result

`runs/ei-basin021-full-b16-transfer-heldout-v1/`
