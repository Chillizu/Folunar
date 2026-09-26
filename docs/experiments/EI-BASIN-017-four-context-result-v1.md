# EI-BASIN-017 four-context fresh compression result v1

Status: **NO-SUPPORT**

EI-BASIN-016 remains formally closed as SUPPORT.

EI-BASIN-017 prospectively tested the fixed four-context boundary predictor:

    B4 = mean boundary safety over context indices [15,10,2,0]

against:

- the frozen q50 observational model;
- the frozen 16-context boundary reference B16.

No context subset was searched or changed on fresh data.

## Contracts and implementation

Development:

- `b5b2530 Develop EI-BASIN-017 four-context compression`

Population/scoring design:

- `ad3a2ed Design EI-BASIN-017 four-context validation`

Preregistration:

- `be3bc7c Preregister EI-BASIN-017 four-context validation`

Validator:

- `9095ea4 Implement EI-BASIN-017 four-context validator`

Frozen model artifact remained:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

## Execution recovery note

The first long runner invocation completed and persisted the full eligibility
phase, then the connector command hit its external wall-time limit during the
outcome phase.

The frozen eligibility population was not recomputed or changed.

Outcome execution resumed from the already-written `eligibility_rows.jsonl`
inside a tmux session.

No discovery, eligibility decision, context subset, threshold, margin, or
population gate was rerun or altered.

## Fresh population

Exactly 256 fresh worlds:

- 64/block

Natural dormant / primary states:

    **196 / 256**

Block counts:

- block 0: **52**
- block 1: **43**
- block 2: **55**
- block 3: **46**

Frozen gate required:

- >=144 total;
- >=30/block.

Gate:

    **PASS**

Exclusions:

- no natural dormant state: **60**
- q50 ineligible: **0**
- nonfinite boundary values: **0**

## Fresh mean log loss

- q50: **0.550419**
- B4: **0.526041**
- B16: **0.505758**

B4 remains numerically better than q50 on average, but materially worse than
the full 16-context reference.

## Primary A: B4 superiority over q50

Frozen contrast:

    D_4Q = logloss(q50) - logloss(B4)

Observed mean:

    **+0.0243772**

Block-stratified paired bootstrap:

- 100000 replicates;
- frozen seed **3126818930**.

One-sided 95% lower bound:

    **-0.0115968**

Two-sided 95% interval:

    **[-0.0187301, +0.0663219]**

Frozen superiority rule required:

- mean >0;
- lower95 >0.

Result:

    **FAIL**

Thus fresh log-loss evidence does not establish B4 superiority over q50.

## Primary B: B4 non-inferiority vs B16

Frozen contrast:

    D_4_16 = logloss(B4) - logloss(B16)

Frozen non-inferiority margin:

    **0.01**

Observed degradation:

    **+0.0202832**

Block-stratified paired bootstrap:

- 100000 replicates;
- frozen seed **3126818931**.

One-sided 95% upper bound:

    **+0.0317132**

Two-sided 95% interval:

    **[+0.0075732, +0.0341028]**

Frozen non-inferiority rule required:

    upper95 < 0.01

Result:

    **FAIL**

The observed mean degradation itself is already approximately twice the frozen
margin.

## Formal verdict

EI-BASIN-017 required both primary conditions to pass.

Both failed.

Therefore:

# **EI-BASIN-017 = NO-SUPPORT**

This does not alter EI-BASIN-016 SUPPORT.

## Coordinate fidelity

Fresh B4 vs B16 coordinate ranking remains fairly strong:

    Spearman(B4,B16) = **0.93410**

Frozen-model prediction MAE:

    **0.04074**

Thus four contexts retain much of the ordinal risk structure, but lose enough
absolute boundary-safety precision to damage proper-scoring calibration.

## Fresh outcome associations

Descriptive Spearman correlations with untreated re-expression:

- B16: **-0.64032**
- B4: **-0.58879**
- q50: **-0.44275**

B4 therefore remains a meaningful risk-ranking coordinate descriptively.

However rank association cannot rescue the failed preregistered proper-scoring
criteria.

## Block-level log loss

### block 0, n=52

- q50: **0.53804**
- B4: **0.55206**
- B16: **0.53342**

### block 1, n=43

- q50: **0.63256**
- B4: **0.60467**
- B16: **0.56467**

### block 2, n=55

- q50: **0.52250**
- B4: **0.46943**
- B16: **0.46496**

### block 3, n=46

- q50: **0.52100**
- B4: **0.49081**
- B16: **0.46820**

B4 beats q50 in three of four blocks, but its advantage is not sufficiently
stable under the frozen log-loss inference.

B16 beats q50 in all four blocks.

## Secondary Brier score

Mean Brier:

- q50: **0.186713**
- B4: **0.172694**
- B16: **0.164304**

B4-over-q50 Brier improvement:

- mean **+0.014019**
- one-sided lower95 **+0.001544**

B4-minus-B16 Brier degradation:

- mean **+0.008390**
- one-sided upper95 **+0.012216**

Brier is directionally kinder to B4, but is secondary and cannot alter the
formal log-loss verdict.

## Mechanistic interpretation

The fresh failure distinguishes **ordinal boundary information** from
**calibrated boundary magnitude**.

Four fixed contexts preserve much of the B16 ordering:

    rho approximately 0.93

but do not estimate the boundary-safety magnitude precisely enough for the
frozen probability model.

A useful current interpretation is:

> four contexts can still rank many states by natural boundary fragility, but
> are insufficient to preserve the calibrated predictive quality of the
> 16-context coordinate under the frozen model.

This is why rank correlation remains strong while proper-scoring
non-inferiority fails.

## What should not happen next

Do not:

- replace any of the four contexts using EI-BASIN-017 outcomes;
- refit the boundary model on B4;
- widen the 0.01 margin;
- change the log-loss primary rule;
- reinterpret the Brier secondary result as SUPPORT;
- rerun EI-BASIN-017 with extra roots.

EI-BASIN-017 is closed as NO-SUPPORT.

## Next compression candidate

The outcome-independent nested development order already contained the next
larger fixed subset:

    B8 = [15,10,2,0,13,1,4,12]

B8 passed the predeclared spent-development gate before EI-BASIN-017 was run:

- Spearman(B8,B16): **0.98579**;
- spent log-loss degradation vs B16: **+0.00153**;
- frozen B8 advantage over q50 one-sided lower95: **+0.02806**.

A separate fresh experiment may prospectively test this already-fixed B8
candidate on new roots.

EI-BASIN-017 outcomes must not be used to alter the B8 subset.

## Integrity

Post-run checks:

- EI-008 frozen candidate unchanged;
- EI-BASIN-017 preregistration unchanged;
- frozen model artifact hash unchanged;
- tracked deterministic regression: **294 / 294 PASS**;
- fresh discovery / calibration / outcome seeds:
  **32768 / 4096 / 16384**;
- fresh spaces mutually disjoint;
- exact post-run audit against **31** checked prior/development spaces:
  **0 / 0 / 0 collisions**.

Unrelated concurrent workspace files were left untouched.

## Files

- development:
  `docs/experiments/EI-BASIN-016-context-compression-development-v1.md`
- design:
  `docs/experiments/EI-BASIN-017-population-and-scoring-design-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-017-four-context-preregister-v1.md`
- validator:
  `experiments/ei_basin017_four_context_validation.py`
- raw result:
  `runs/ei-basin017-four-context-heldout-v1/`