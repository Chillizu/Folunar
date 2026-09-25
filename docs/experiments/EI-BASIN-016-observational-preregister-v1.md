# EI-BASIN-016 fresh observational validation contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-015 remains formally closed as SUPPORT.

EI-BASIN-016 is a fresh, non-interventional validation of the frozen
observational model family developed on spent EI-BASIN-015 data.

## Research questions

Primary question A:

> Does the frozen owner-boundary model achieve lower fresh proper-scoring loss
> than the frozen q50 model?

Secondary confirmatory question B:

> After B_nat is already present, is there detectable fresh incremental
> predictive value from q50 under the frozen combo model?

Question B is not an equivalence test. Failure to detect incremental q50 value
must not be interpreted as proof of universal sufficiency.

## Frozen model artifact

Use exactly:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Frozen SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Source commit:

`69be9c7 Develop natural boundary observational models`

The artifact contains four serialized models:

- baseline;
- baseline + log(q50);
- baseline + B_nat;
- baseline + log(q50) + B_nat.

Absolutely no model coefficient, feature mean, feature scale, transform,
feature order, clipping rule, or intercept may be refit on fresh data.

## Fresh population

Exactly 64 worlds/block:

- block 0 base: **1500581750**
- block 1 base: **1510502719**
- block 2 base: **1520173334**
- block 3 base: **1530435686**

World root:

    root = block_base + 1000 * seed_index

with seed_index 0..63.

Total fresh worlds:

    **256**

These literals had no repository matches before preregistration.

## Discovery namespace

Frozen namespace:

    **3651437933**

Discovery seed:

    root + 3651437933 + pair*100 + branch*40 + step

with:

- pair 0..3;
- branch 0..1;
- step 0..15.

Reuse the established natural dormant-state discovery process.

A natural candidate requires:

- genuine prior owner-decision divergence;
- slow separation >1e-12;
- exact owner agreement under the shared fast midpoint.

Each pair keeps its earliest candidate; each world keeps the earliest candidate
across pairs, tie-broken by lowest pair index.

## Frozen observational coordinates

### q50

Use the unchanged canonical shared-context q50 definition.

Require finite positive q50 for the primary common subset.

### B_nat

Calibration namespace:

    **3757045563**

Calibration contexts per state:

    **16**

Calibration seed:

    root + 3757045563 + context_index*20

with context_index 0..15.

For the original untreated dormant slow pair S and shared calibration context e:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

where o is the dormant state's baseline shared owner.

Pair boundary safety:

    B(S,e) = min(D_old, D_new)

and:

    B_nat = mean_e B(S,e)

No slow-state intervention, rotation, treatment, or branch relabeling is
performed.

Require finite B_nat for the primary common subset.

## Population freeze before outcomes

Run discovery and compute q50/B_nat for all 256 worlds first.

Primary common-subset state requires:

- natural dormant state found;
- finite positive q50;
- finite B_nat.

Frozen population gate:

- at least **144** primary states total;
- at least **30** primary states in every block.

If this gate fails:

    **INCONCLUSIVE**

and the outcome bank must not be opened.

No extra roots, no staged accrual, no relaxed q50 eligibility, and no alternate
B_nat definition are allowed.

## Fresh outcome namespace

Only after the common-subset population is frozen and the gate passes may the
outcome bank be opened.

Frozen outcome namespace:

    **3865065939**

Outcome seed:

    root + 3865065939 + environment*20 + step

with:

- environment 0..15;
- step 0..3.

Untreated natural future:

- restore the original dormant pair;
- set both branches to the shared fast midpoint;
- apply shared wash within the pair;
- ordinary same-owner chapters;
- first exact owner divergence = re-expression;
- 16 future environments;
- horizon 4.

No intervention arm exists in EI-BASIN-016.

## Fresh seed-space integrity

Over the complete 256-world population:

- discovery seeds: **32768**;
- calibration seeds: **4096**;
- outcome seeds: **16384**;
- discovery/calibration overlap: **0**;
- discovery/outcome overlap: **0**;
- calibration/outcome overlap: **0**.

Exact pre-preregistration audit against **28** checked spent/development seed
spaces from EI-BASIN-004 through EI-BASIN-015, including all reserved
EI-BASIN-015 Stage-2 seed space, found:

- discovery collisions: **0**;
- calibration collisions: **0**;
- outcome collisions: **0**.

## Frozen prediction rule

For each primary state, compute feature vectors exactly as serialized:

Baseline:

- log(slow_separation);
- discovery step;
- prior owner-divergent step count.

q50 model adds:

- log(q50).

Boundary model adds:

- B_nat.

Combo model adds:

- log(q50);
- B_nat.

For every model:

1. subtract the serialized feature means;
2. divide by the serialized feature scales;
3. apply the serialized intercept/coefficients;
4. convert the logit with the logistic function;
5. clip probability only to [1e-12, 1-1e-12] for scoring stability.

Do not refit anything.

## Primary scoring unit

Each state receives exactly 16 untreated future environments.

If k_i of 16 environments re-express and model m predicts p_im, define
state-mean Bernoulli log loss:

    L_i(m) =
      -[k_i * log(p_im) + (16-k_i) * log(1-p_im)] / 16

Primary model-superiority contrast:

    D_BQ_i = L_i(q50) - L_i(boundary)

Positive means boundary is better.

Observed statistic:

    mean_D_BQ = mean_i D_BQ_i

## Primary boundary-superiority inference

Use exactly **100000** paired state-level bootstrap replicates.

Frozen RNG seed:

    **3577143160**

For each bootstrap replicate:

- resample primary states with replacement **within each block**;
- preserve each observed block sample size;
- concatenate the four resampled block samples;
- compute mean D_BQ.

One-sided 95% lower percentile bound:

    lower95_BQ = bootstrap 5th percentile of mean D_BQ

Formal EI-BASIN-016 verdict:

- **SUPPORT** iff population gate passes, observed mean_D_BQ >0, and
  lower95_BQ >0;
- **NO-SUPPORT** otherwise if the population gate passes;
- **INCONCLUSIVE** if the population gate fails.

## q50 incremental-value analysis after B_nat

Define:

    D_CB_i = L_i(boundary) - L_i(combo)

Positive means combo is better than boundary-only.

Use the same block-stratified 100000-replicate bootstrap and RNG stream, with
a separate deterministic substream derived from the frozen seed.

Report:

- **INCREMENTAL-SUPPORT** iff observed mean_D_CB >0 and its one-sided 95%
  lower percentile bound >0;
- otherwise **NO-DETECTED-INCREMENT**.

This secondary status cannot alter the formal EI-BASIN-016 SUPPORT /
NO-SUPPORT / INCONCLUSIVE verdict.

NO-DETECTED-INCREMENT does not prove universal predictive sufficiency.

## Secondary scoring

Report but do not use for the formal verdict:

- Brier score for all four frozen models;
- baseline vs q50 log-loss contrast;
- baseline vs boundary log-loss contrast;
- q50 and B_nat Spearman association with re-expression rate;
- calibration and sharpness summaries;
- block-level model losses;
- boundary-only scoring over any natural states excluded solely for q50
  ineligibility.

No secondary analysis may rescue a formal NO-SUPPORT or INCONCLUSIVE result.

## Integrity checks

Before and after fresh generation verify:

- EI-008 frozen candidate unchanged from 9e8ce7c;
- frozen model artifact SHA-256 unchanged;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from prior EI-BASIN roots;
- discovery/calibration/outcome seed spaces mutually disjoint;
- those spaces disjoint from all checked prior spent/development spaces;
- discovery branches start byte-identical;
- selected natural state contains genuine prior owner-divergent history;
- q50 definition unchanged;
- B_nat definition unchanged;
- no outcome seed is generated before population freeze;
- frozen model parameters are never refit.

## Interpretation boundary

SUPPORT would establish prospective fresh superiority of the frozen local
owner-boundary observational model over the frozen q50 observational model
under this architecture/process.

INCREMENTAL-SUPPORT would additionally show fresh q50 predictive value beyond
B_nat under the frozen combo model.

NO-DETECTED-INCREMENT would mean only that this experiment did not detect
fresh incremental q50 value after B_nat under the frozen model family.

It would not establish universal or mathematical sufficiency of B_nat.