# EI-CAP-001 — Replacement-Limited Capacity Half-Life result v1

Status: **NO-GO — 53/54 frozen checks pass; checkpoint fast-state cleanliness fails**

Result date: 2026-09-20

Preregistration freeze:

- commit: `7ae5c97`
- file: `docs/experiments/EI-CAP-001-replacement-capacity-half-life.md`

Implementation freeze:

- commit: `32b2690`

Raw formal artifacts:

- `runs/ei-cap001-confirmatory-v1/`

## Scope

EI-CAP-001 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests whether finite multi-disposition
capacity can be quantitatively explained by repeated eligibility-projected
slow-state replacement.

The formal design separates:

- Track A: independent replacement-law calibration;
- Track B: disjoint holdout capacity-curve prediction.

Track B is not allowed to refit the survival coefficient.

## Gate verdict

Frozen checks:

**53 / 54 PASS**

Failed check:

- `40_fast_anisotropy`

EI-CAP-001 v1 verdict:

**NO-GO.**

The failed threshold is preserved unchanged.

## Track A — independent calibration

Across 64 calibration lifetimes and 24,286 gate-active prior-target records:

- gate-active fraction:
  **0.77369**
- mean gate-active eligibility rank:
  **8.521**
- mean prior-gradient projector coverage:
  **0.21550**

OLS against existing slow competence `M=<s,g>` gives:

### Current-target term

`T=<Pd,g>`

- slope:
  **+0.00104**
- correlation:
  **+0.00205**
- R²:
  **4.2e-6**

The current-target contribution is effectively unrelated to old competence.

### Erase term

`E=<-Ps,g>`

- slope:
  **-0.22512**
- correlation:
  **-0.4562**
- R²:
  **0.2081**

### Total slow-write effect

`D=<P(d-s),g>`

- slope:
  **-0.22408**
- correlation:
  **-0.3496**
- R²:
  **0.1222**

The total slope closely matches the erase slope because the target slope is
approximately zero.

All four independent calibration blocks reproduce:

- near-zero target slope;
- erase slope below -0.15;
- total-delta slope below -0.15;
- gate fraction inside the frozen range.

## Derived survival law

Without further fitting:

`r_pred = 1 + q * beta_D`

gives:

**0.82663**

The implied acquisition half-life is:

**3.64 later dispositions**

Both frozen derived guards pass.

## Track B — independent prediction

Track B uses 64 entirely disjoint lifetimes.

The only curve parameter inherited from Track A is:

`r_pred=0.82663`.

Using Track B's own K=4 first-four mean only as the starting amplitude:

`M_pred(K)=M4*r_pred^(K-4)`.

Observed K=4 first-four margin:

**0.21236**

Prediction quality over K=6,8,10,12,16,20,24,32:

- RMSE:
  **0.01038**
- R²:
  **0.94817**

Selected points:

- K=6:
  observed 0.13574, predicted 0.14511
- K=8:
  observed 0.10552, predicted 0.09916
- K=12:
  observed 0.06202, predicted 0.04630
- K=16:
  observed 0.02106, predicted 0.02162
- K=20:
  observed 0.00081, predicted 0.01009
- K=32:
  observed 0.01923, predicted 0.00103

All frozen prediction-error gates pass.

## Moving capacity window

Old cohort:

- first-four margin K=4:
  **0.21236**
- K=16:
  **0.02106**
- K=20:
  **0.00081**

K16 minus K4 paired delta:

**-0.19130**

95% paired-bootstrap CI:

**[-0.22102,-0.16086]**

Recent cohort remains strong:

- latest-four K=8:
  0.20031
- K=12:
  0.22486
- K=16:
  0.22857
- K=24:
  0.19964
- K=32:
  **0.21186**

Latest-four K=32 pairwise OPEN:

**72.56%**

All moving-window and block-robustness guards pass.

Thus the formal worlds exhibit a clear recent-disposition capacity window
rather than a global inability to learn new dispositions.

## Failed checkpoint cleanliness guard

The preregistration required mean fast-anisotropy norm after every checkpoint
wash to be:

<= **0.02**

Observed checkpoint means are instead approximately:

- K=4: 0.304
- K=6: 0.289
- K=8: 0.283
- K=10: 0.315
- K=12: 0.302
- K=16: 0.292
- K=20: 0.286
- K=24: 0.317
- K=32: 0.276

This fails frozen check 40 by a large margin.

Therefore Track B's behavioral signed-margin readout is not a clean slow-only
measurement.

The strong holdout prediction cannot be interpreted as independent proof that
slow replacement alone explains the full behavioral capacity curve.

## Post-formal exploratory diagnosis

After the v1 verdict was fixed, an exploratory evaluator-side checkpoint clone
audit tested additional completed-work washes.

Four extra washes reduce checkpoint fast anisotropy to approximately:

**0.005–0.006**

without changing slow state.

However the same fixed v1 survival coefficient predicts the now-cleaner
behavioral margin with only about:

- RMSE 0.0192
- R² 0.797

on a fresh exploratory population.

Thus the failed fast-anisotropy guard is substantive.

The original high behavioral R² partly benefited from residual fast state.

## Interpretation boundary

EI-CAP-001 v1 supports strong evidence for:

- proportional old-competence erase during gate-active slow replacement;
- an independently calibrated finite survival coefficient;
- a moving recent-disposition window;
- a compact approximate acquisition half-life.

But v1 does **not** formally establish that this slow replacement law alone
explains the complete behavioral signed-margin capacity curve.

The correct next measurement target is the quantity directly predicted by the
law:

`<s,g>`

with washed behavioral margins retained only as secondary corroboration.

FOUNDATION §38 remains **OPEN / exploratory**.
