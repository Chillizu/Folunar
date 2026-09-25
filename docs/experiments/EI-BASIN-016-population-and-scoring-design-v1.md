# EI-BASIN-016 observational validation population design v1

Status: **POPULATION DESIGN / NO FRESH OUTCOME OPENED**

EI-BASIN-015 is formally closed as SUPPORT.

EI-BASIN-016 will validate frozen untreated observational models on a new
fresh population. It does not intervene on slow state.

Sample size is based only on EI-BASIN-015 natural-state observability yield,
not on any predictive score improvement or outcome effect size.

## Source yield

EI-BASIN-015 Stage-1 used exactly 64 worlds/block.

Untreated natural dormant states by block:

- block 0: 46 / 64 = **0.71875**
- block 1: 52 / 64 = **0.81250**
- block 2: 48 / 64 = **0.75000**
- block 3: 46 / 64 = **0.71875**

All 192 natural dormant states were q50-eligible and had finite B_nat.

Worst observed block yield:

    **46 / 64 = 0.71875**

Exact one-sided 90% Clopper-Pearson lower bound:

    **0.6343167218**

## Fixed fresh population

Open exactly:

    **64 worlds/block = 256 worlds total**

No staged accrual.

No extra roots if the population gate fails.

## Primary common-subset gate

A primary observational state requires:

- natural dormant state found;
- finite positive canonical q50;
- finite B_nat under the frozen 16-context calibration definition.

Require:

- at least **144** primary common-subset states total;
- at least **30** primary states in every block.

Otherwise EI-BASIN-016 is INCONCLUSIVE and no model-superiority verdict is
issued.

At the conservative 90% lower-bound yield p=0.6343167218:

- P(single 64-world block has >=30 primary states) = **0.997638**;
- approximate four-block joint probability = **0.990587**;
- P(total 256-world population has >=144 states) = **0.992376**.

The gate therefore has substantial feasibility margin without outcome-based
sample-size tuning.

## Frozen model family

Use exactly the serialized models in:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Models:

- baseline;
- baseline + log(q50);
- baseline + B_nat;
- baseline + log(q50) + B_nat.

No coefficient, mean, scale, feature transform, clipping rule, or feature
definition may be refit on fresh EI-BASIN-016 data.

## Formal scoring plan

Primary proper scoring rule:

    **state-mean binomial log loss**

Each state contributes its mean per-environment Bernoulli log loss over the
frozen 16 future environments.

Primary superiority contrast:

    D_BQ = logloss(q50 model) - logloss(boundary model)

Positive D_BQ means the boundary model is better.

Inference:

- paired state-level bootstrap;
- resample states with replacement **within each block**;
- preserve observed block sizes;
- exactly **100000** bootstrap replicates;
- use a frozen RNG seed to be generated at preregistration.

Boundary-model superiority is supported iff:

- population gate passes;
- observed mean D_BQ > 0;
- one-sided bootstrap 95% lower bound for mean D_BQ > 0.

Otherwise, if the gate passes, boundary superiority is NO-SUPPORT.

## q50 incremental-value question

Define:

    D_CB = logloss(boundary model) - logloss(combo model)

Positive D_CB means q50 adds predictive value after B_nat.

Use the same block-stratified paired bootstrap.

Report:

- INCREMENTAL-SUPPORT if observed mean D_CB >0 and the one-sided bootstrap
  95% lower bound >0;
- otherwise **NO-DETECTED-INCREMENT**.

NO-DETECTED-INCREMENT is not mathematical proof of universal sufficiency.

No equivalence/non-inferiority margin is introduced in this experiment.

## Secondary scoring

Report the same paired contrasts under Brier score, but Brier does not alter
the primary log-loss verdict.

Also report:

- baseline vs q50;
- baseline vs boundary;
- calibration / sharpness summaries;
- rank association of q50 and B_nat with re-expression;
- block-level score summaries.

## Outcome isolation

Fresh discovery and B_nat/q50 computation must finish before the outcome bank
is opened.

Population eligibility uses no outcome information.

Once the common-subset population is frozen, evaluate all four fixed models
and only then generate/read the fresh outcome future bank.

## Interpretation boundary

A SUPPORT result for boundary superiority would establish prospective
out-of-training superiority of the frozen local owner-boundary model over the
frozen q50 model on this architecture/process.

NO-DETECTED-INCREMENT for q50 after B_nat would mean no fresh incremental q50
value was detected under the frozen model family. It would not prove universal
predictive sufficiency of B_nat.