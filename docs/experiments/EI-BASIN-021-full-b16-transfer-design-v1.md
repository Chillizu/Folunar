# EI-BASIN-021 full-B16 pool-size transfer design v1

Status: **DESIGN / NO FRESH OUTCOME OPENED**

EI-BASIN-019 remains formally closed as **NO-SUPPORT**.

EI-BASIN-020 remains development-only.

## Question

Does the already-frozen full sixteen-context owner-boundary observational model
(B16) transfer across the same smaller/larger pool-size regimes tested in
EI-BASIN-019?

This experiment removes context compression from the formal question.

Regimes:

- N6: 6 owner worlds / 48 handles
- N10: 10 owner worlds / 80 handles

Historical reference regime:

- N8: 8 owner worlds / 64 handles

The N8 full-B16 model was already validated in EI-BASIN-016.

## Frozen model

Use exactly the EI-BASIN-016 frozen observational model artifact:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Relevant models:

- frozen q50 model
- frozen full-boundary B16 model

No coefficient, feature transform, scaling statistic, or intercept may be refit
on EI-BASIN-021 fresh data.

## Fresh population size

Each regime receives exactly:

    64 worlds/block = 256 worlds

Total:

    512 regime-worlds

No staged accrual.

No extra roots if a population gate fails.

## Population sizing basis

Sizing uses only spent EI-BASIN-019 primary-eligibility yield, not any outcome
effect or predictive score difference.

Spent primary yield:

- N6: 172 / 256 = **0.671875**
- N10: 203 / 256 = **0.792969**

Worst regime is N6.

Exact one-sided 90% Clopper-Pearson lower bound for N6 yield:

    **0.6314013833**

At that conservative yield and 64 worlds/block:

- P(single block >=24 primary states) = **0.9999907990**
- approximate four-block joint = **0.9999631967**
- P(total >=128 of 256) = **0.9999931104**

## Frozen population gate

Per regime require:

- at least **128** primary common-subset states total
- at least **24** primary states in every block

A primary state requires:

- natural dormant state found
- finite positive canonical q50
- finite full B16

If either regime misses the gate:

    EI-BASIN-021 = INCONCLUSIVE

No outcome bank for that regime may be opened before its eligibility
population is fully frozen.

## Observational features

q50:

- unchanged canonical shared-context definition
- computed over the regime-specific owner pool

B16:

- mean weaker-branch signed distance to the strongest different-owner decision
  boundary over all 16 frozen calibration contexts

No B8/B8G/B8P coordinate enters the formal verdict.

No slow-state intervention is applied.

## Outcome

Untreated natural future remains exactly:

- original dormant pair
- both fast states reset to the shared midpoint
- shared wash within the pair
- ordinary same-owner chapters
- first exact owner divergence = re-expression
- 16 future environments
- horizon 4

## Primary score

For each state i and frozen model m:

    L_i(m)
      = -[k_i log p_im + (16-k_i) log(1-p_im)] / 16

Primary contrast per state:

    D_16Q_i = L_i(q50) - L_i(B16)

Positive means full B16 is better than q50.

## Inference

For each regime independently:

- 100000 paired state-level bootstrap replicates
- resample states within block
- preserve observed block sizes
- frozen RNG seed specified at preregistration
- compute mean D_16Q

A regime is **FULL-TRANSFER-SUPPORT** iff:

1. population gate passes;
2. observed mean D_16Q > 0;
3. one-sided 95% bootstrap lower bound > 0.

If its population gate passes but either predictive condition fails:

    FULL-TRANSFER-NO-SUPPORT

Overall EI-BASIN-021 verdict:

- **SUPPORT** iff N6 and N10 are both FULL-TRANSFER-SUPPORT
- **NO-SUPPORT** iff both population gates pass and at least one regime is
  FULL-TRANSFER-NO-SUPPORT
- **INCONCLUSIVE** iff either population gate fails

## Secondary diagnostics

Report but do not use to alter the formal verdict:

- Brier-score B16-vs-q50 contrast
- Spearman(B16, future re-expression)
- mean predicted probability
- calibration bias
- block-level log loss
- q50/B16 feature distribution shift
- simple post-hoc calibration diagnostics

No secondary result may rescue a formal NO-SUPPORT or INCONCLUSIVE outcome.

## Interpretation

SUPPORT would establish fresh pool-size transfer of the full owner-boundary
predictor across both N6 and N10. In that case, the EI-BASIN-019 N10 failure
would localize more strongly to compression.

NO-SUPPORT at N10 would show that the larger-pool issue is not only an
eight-context compression problem; the frozen full predictor also fails the
same fresh superiority contract.

This experiment does not test consciousness, subjective salience, curiosity,
desire, awareness, or any other cognitive interpretation.
