# EI-BASIN-017 four-context fresh compression contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-016 remains formally closed as SUPPORT.

EI-BASIN-017 prospectively validates the fixed four-context boundary predictor
selected in spent EI-BASIN-016 compression development.

## Frozen compression candidate

Hash-derived context order:

    [15,10,2,0,13,1,4,12,6,3,14,8,7,9,5,11]

Compressed subset:

    **B4 = mean over context indices [15,10,2,0]**

Reference:

    **B16 = mean over all 16 context indices**

No context subset search, substitution, or adaptive context choice is allowed.

## Frozen model artifact

Use exactly:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Frozen SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

The frozen EI-BASIN-016 q50 model and boundary model are reused without any
refitting.

For B4 and B16, the same frozen boundary-model coefficients, feature mean,
feature scale, intercept and logistic transform are used; only the boundary
feature value differs.

## Fresh roots

Exactly 64 worlds/block:

- block 0 base: **1600462256**
- block 1 base: **1610620234**
- block 2 base: **1620429387**
- block 3 base: **1630394135**

Root:

    root = block_base + 1000 * seed_index

with seed_index 0..63.

Total fresh worlds:

    **256**

## Discovery namespace

Frozen namespace:

    **4069280382**

Discovery seed:

    root + 4069280382 + pair*100 + branch*40 + step

with pair 0..3, branch 0..1, step 0..15.

Reuse the established natural dormant-state discovery contract:

- genuine prior owner-decision divergence;
- slow separation >1e-12;
- exact owner agreement under the shared fast midpoint;
- earliest candidate per pair;
- earliest candidate across pairs, tie-broken by lowest pair index.

## Calibration namespace

Frozen namespace:

    **4169703685**

Calibration seed:

    root + 4169703685 + context_index*20

with context_index 0..15.

For every natural dormant state, compute the exact untreated owner-boundary
safety value under all 16 calibration contexts using the EI-BASIN-016
definition:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

    B(S,e) = min(D_old, D_new)

Then define:

    B4  = mean B over [15,10,2,0]
    B16 = mean B over all 16 contexts

The additional 12 contexts are used only for the B16 validation reference.

The compressed predictor itself reads only B4.

## Population freeze before outcome

Primary common-subset state requires:

- natural dormant state found;
- finite positive canonical q50;
- finite B4;
- finite B16.

Population gate:

- at least **144** primary states total;
- at least **30** primary states in every block.

If the gate fails:

    **INCONCLUSIVE**

and the outcome bank must not be opened.

No extra roots, no staged accrual, no altered context subset and no relaxed
eligibility are allowed.

## Fresh outcome namespace

Only after the population is frozen and the gate passes may outcomes be
opened.

Frozen namespace:

    **4258710145**

Outcome seed:

    root + 4258710145 + environment*20 + step

with environment 0..15 and step 0..3.

Untreated natural future:

- restore original dormant pair;
- both branches share the frozen fast midpoint;
- shared wash within the pair;
- ordinary same-owner chapters;
- first exact owner divergence = re-expression;
- 16 future environments;
- horizon 4.

## Fresh seed integrity

Over all 256 roots:

- discovery seeds: **32768**;
- calibration seeds: **4096**;
- outcome seeds: **16384**;
- fresh spaces are mutually disjoint.

Exact pre-preregistration audit against **31** checked EI-BASIN-004..016
spent/development spaces found:

- discovery collisions: **0**;
- calibration collisions: **0**;
- outcome collisions: **0**.

## Frozen prediction rules

q50 prediction:

- use the frozen EI-BASIN-016 q50 model unchanged.

B4 prediction:

- replace the boundary feature with B4;
- use the frozen EI-BASIN-016 boundary model unchanged.

B16 prediction:

- replace the boundary feature with B16;
- use the same frozen EI-BASIN-016 boundary model unchanged.

All predictions use the serialized training means/scales and coefficients.

No fresh refit is permitted.

## Primary question A: B4 superiority over q50

For state i:

    D_4Q_i = L_i(q50) - L_i(B4)

where L is state-mean binomial log loss over the 16 future environments.

Positive D_4Q means B4 is better.

Use exactly **100000** paired state-level bootstrap replicates, resampling
within each block and preserving observed block sizes.

Frozen RNG seed:

    **3126818930**

Compute:

    lower95_4Q = 5th percentile of bootstrap mean D_4Q

B4 superiority passes iff:

- observed mean D_4Q >0;
- lower95_4Q >0.

## Primary question B: B4 non-inferiority vs B16

Frozen non-inferiority margin:

    **0.01 mean state log-loss units**

For state i:

    D_4_16_i = L_i(B4) - L_i(B16)

Positive means B4 is worse.

Use exactly **100000** block-stratified paired bootstrap replicates with a
separate deterministic substream:

    **3126818931**

Compute:

    upper95_4_16 = 95th percentile of bootstrap mean D_4_16

B4 non-inferiority passes iff:

    upper95_4_16 < **0.01**

## Formal EI-BASIN-017 verdict

- **SUPPORT** iff the population gate passes, B4 superiority over q50 passes,
  and B4 non-inferiority vs B16 passes;
- **NO-SUPPORT** if the population gate passes but either predictive condition
  fails;
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue the formal verdict.

## Secondary analyses

Report but do not use for verdict:

- Spearman(B4,B16);
- prediction MAE and correlation between frozen B4 and B16 probabilities;
- Brier-score analogues;
- q50/B4/B16 rank associations with re-expression;
- block-level log loss;
- sharpness/calibration summaries.

## Interpretation boundary

SUPPORT would establish prospective validation of a **75% calibration-context
compression** for the frozen owner-boundary predictor on this architecture and
process:

- four fixed contexts still beat q50;
- four fixed contexts remain within 0.01 log-loss of the 16-context reference.

It would not prove that four contexts are universally minimal, optimal, or
sufficient in unrelated regimes.

EI-BASIN-016 remains SUPPORT regardless of EI-BASIN-017 outcome.