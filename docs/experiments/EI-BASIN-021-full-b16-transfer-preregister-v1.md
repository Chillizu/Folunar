# EI-BASIN-021 full-B16 pool-size transfer preregistration v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-019 remains formally closed as NO-SUPPORT.

EI-BASIN-020 remains development-only and does not alter this contract.

## Research question

Does the frozen full sixteen-context owner-boundary observational predictor
(B16) transfer from the historical N8 / 64-handle regime to both:

- N6 / 48 handles
- N10 / 80 handles

when evaluated on new fresh roots and outcomes?

Compression is excluded from the formal question.

## Frozen model artifact

Use exactly:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Relevant frozen models:

- q50
- boundary (B16)

No refitting is permitted.

No feature mean, scale, transform, coefficient, intercept, clipping rule or
feature order may change.

## Fresh population

Each regime:

    64 worlds/block x 4 blocks = 256 worlds

No staged accrual.

No extra roots.

## N6 roots

Block bases:

- block 0: **2100295354**
- block 1: **2110450140**
- block 2: **2120133810**
- block 3: **2130551253**

Root:

    block_base + 1000 * seed_index

for seed_index 0..63.

## N10 roots

Block bases:

- block 0: **2200886274**
- block 1: **2210172386**
- block 2: **2220498089**
- block 3: **2230854893**

Root:

    block_base + 1000 * seed_index

for seed_index 0..63.

## N6 namespaces

- discovery: **5710998093**
- calibration: **5817951663**
- future: **5928849798**
- bootstrap: **782793188**

## N10 namespaces

- discovery: **5701524326**
- calibration: **5810792913**
- future: **5917589851**
- bootstrap: **1688640528**

These literals had no repository matches before preregistration.

## Seed formulas

For each regime independently:

Discovery:

    root + discovery_namespace + pair*100 + branch*40 + step

with pair 0..3, branch 0..1, step 0..15.

Calibration:

    root + calibration_namespace + context_index*20

with context_index 0..15.

Outcome:

    root + future_namespace + environment*20 + step

with environment 0..15 and step 0..3.

## Seed integrity audit

For each regime:

- roots: **256**
- discovery seeds: **32768**
- calibration seeds: **4096**
- outcome seeds: **16384**
- internal discovery/calibration overlap: **0**
- internal discovery/outcome overlap: **0**
- internal calibration/outcome overlap: **0**

Across N6 and N10:

- all nine cross-space overlap checks: **0**

Exact pre-preregistration audit against **40** checked prior
historical/development seed spaces from EI-BASIN-004..019:

- N6 discovery/calibration/outcome collisions: **0 / 0 / 0**
- N10 discovery/calibration/outcome collisions: **0 / 0 / 0**

EI-BASIN-020 used no fresh seed namespace.

## Regime lifetime construction

Experiment-only alternative lifetime builder.

For owner_count N:

- instantiate worlds root+0 through root+(N-1)
- preserve the same acquisition chapter semantics
- wash after each acquisition using root+30+owner_index
- form one pool from all N worlds
- preserve exact handle->owner mapping

No modification to `src/folunar/ei008.py` is allowed.

## Natural dormant discovery

Reuse the established process:

- 4 candidate pairs
- 16 discovery steps
- genuine prior owner-decision divergence required
- slow separation >1e-12
- exact owner agreement at the shared fast midpoint
- earliest candidate per pair
- earliest pair candidate per world
- tie-break by lowest pair index

## q50

Use the unchanged canonical shared-context q50 definition on the
regime-specific pool.

Primary eligibility requires finite positive q50.

## Full B16

Use all sixteen frozen calibration contexts.

For each context e:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

Pair boundary safety:

    B(S,e) = min(D_old, D_new)

Full coordinate:

    B16 = mean_e B(S,e)

Primary eligibility requires finite B16.

No compressed subset is used.

## Population freeze

For each regime, compute all 256 discovery/eligibility rows first.

Primary state requires:

- natural dormant state found
- finite positive q50
- finite B16

Per-regime gate:

- at least **128** primary states total
- at least **24** primary states in every block

If either regime fails its gate:

    EI-BASIN-021 = INCONCLUSIVE

and no formal overall transfer verdict is issued.

No extra roots or relaxed gates are allowed.

## Outcome isolation

The outcome bank for a regime may be opened only after all 256 eligibility rows
for that regime are frozen and its population gate passes.

Untreated outcome:

- original dormant slow pair
- shared fast midpoint
- shared wash within pair
- ordinary same-owner chapters
- first exact owner divergence = re-expression
- 16 future environments
- horizon 4

## Frozen prediction

Apply the serialized EI-BASIN-016 q50 and boundary models exactly.

For B16 model, baseline features remain:

- log(slow_separation)
- discovery step
- prior owner-divergent step count

plus:

- full B16

No refitting.

## Primary score

For state i:

    L_i(m)
      = -[k_i log p_im + (16-k_i) log(1-p_im)] / 16

Primary contrast:

    D_16Q_i = L_i(q50) - L_i(B16)

Positive means B16 is better.

## Primary inference

For each regime independently:

- 100000 paired state-level bootstrap replicates
- resample with replacement within block
- preserve observed block sizes

Frozen RNG seeds:

- N6: **782793188**
- N10: **1688640528**

Compute:

    mean_D_16Q
    lower95 = one-sided 5th percentile

Per-regime verdict:

**FULL-TRANSFER-SUPPORT** iff:

- population gate passes
- mean_D_16Q > 0
- lower95 > 0

**FULL-TRANSFER-NO-SUPPORT** iff:

- population gate passes
- either predictive condition fails

## Overall verdict

- **SUPPORT** iff N6 and N10 are both FULL-TRANSFER-SUPPORT
- **NO-SUPPORT** iff both population gates pass and at least one regime is
  FULL-TRANSFER-NO-SUPPORT
- **INCONCLUSIVE** iff either population gate fails

No secondary analysis can rescue the formal verdict.

## Secondary diagnostics

Report only:

- Brier B16-vs-q50 contrast
- Spearman(B16, future re-expression)
- block-level log loss
- predicted probability means
- observed re-expression rate
- calibration bias
- feature distribution shift relative to N8
- optional post-hoc intercept/slope calibration diagnostics

## Integrity checks

Before and after fresh execution verify:

- EI-008 frozen candidate unchanged from `9e8ce7c`
- this preregistration unchanged from its freeze commit
- frozen model artifact hash unchanged
- fresh N6/N10 spaces mutually disjoint
- fresh spaces disjoint from all checked historical/development spaces
- no compressed B8/B8G/B8P feature enters the primary score
- no outcome is opened before population freeze
- no model parameter is refit

## Interpretation

SUPPORT:

> the full local owner-boundary observational predictor transfers across both
> moderate pool contraction and expansion.

NO-SUPPORT caused by N10:

> the larger-pool problem is not solely compression; the frozen full predictor
> itself fails the fresh transfer superiority contract.

Either result leaves EI-BASIN-019 unchanged.
