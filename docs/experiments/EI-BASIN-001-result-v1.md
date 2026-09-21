# EI-BASIN-001 — Slow Owner-Gap Capture Basin result v1

Status: **PASS — 39/39 frozen checks pass; a calibration-frozen slow owner-gap coordinate predicts full-dynamics capture on independent holdout worlds**

Result date: 2026-09-21

Preregistration freeze:

- commit: `957d05c`
- file: `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`

Implementation freeze:

- commit: `6c57170`

Pre-holdout calibration freeze:

- commit: `829ce28`
- file: `docs/experiments/EI-BASIN-001-calibration-freeze.md`

Raw formal artifacts:

- `runs/ei-basin001-confirmatory-v1/`

## Scope

EI-BASIN-001 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests a predictive dynamics claim:

> after the candidate endogenously selects and genuinely reexperiences one disposition, can the exact post-replay slow owner gap predict how long the ordinary FULL future loop remains captured by that owner?

The predictor is evaluator-only.

The candidate receives no owner slot, gap value, threshold, capture variable, regression coefficient, or prediction.

## Formal population and staged discipline

Track A calibration:

- 4 fresh blocks ×16 lifetimes
- 228M–231M roots
- **64 calibration lifetimes**

Track B independent holdout:

- 4 fresh blocks ×16 lifetimes
- 232M–235M roots
- **64 holdout lifetimes**

The two tracks are disjoint.

Formal execution was staged.

Track A was completed first. The preregistered predictor was then fit and frozen before any Track-B world was opened.

Frozen calibration parameters:

- `alpha = 3.83935419875841`
- `beta = 30.160150894190057`
- `tau = 0.008065953799713185`

The calibration artifact SHA-256 was frozen as:

`d5b7da7b69e7e9e7892c24f81e2bb16c30ac3a3e3131d8da6d915a0c98d9a3bf`

Track B was then evaluated without refitting.

## Gate verdict

Frozen checks:

**39 / 39 PASS**

Failed checks:

**none**

EI-BASIN-001 v1 verdict:

**PASS.**

## Exact basin coordinate

For the disposition selected by the ordinary post-K8 FULL candidate, the evaluator replays that same disposition and reconstructs the exact slow correction:

`c=P_Q(d-s)`

The post-replay slow-only object scores are reconstructed as:

`score_post(h)=<s,z_h>+<c,z_h>`

The basin coordinate is the selected-owner best score minus the strongest other-owner score:

`G=S_owner-S_other`

Reconstructed `G` agrees with the direct post-quiet SLOW-ONLY owner gap within the frozen numerical tolerance.

The exact slow-write reconstruction also satisfies the frozen tolerance.

## Track A calibration

Calibration remains behaviorally viable:

- action rate: **100%**
- selected-handle evaluator-OPEN precision: **84.375%**

The frozen clipped-linear capture law is:

`C_hat(G)=clip(3.8393542 + 30.1601509*G, 0, 8)`

Calibration diagnostics:

- `corr(G,C) = +0.72998`
- prediction correlation: **+0.79238**
- clipped-law R²: **0.58251**
- RMSE: **2.332 capture steps**
- mean capture duration: **4.8125 / 8**

The next-same threshold frozen from Track A is:

`tau = 0.00806595`

Calibration classification:

- accuracy: **90.63%**
- balanced accuracy: **91.67%**
- sensitivity: **89.58%**
- specificity: **93.75%**

## Independent Track B prediction

Holdout remains behaviorally viable:

- action rate: **100%**
- selected-handle evaluator-OPEN precision: **79.6875%**

The frozen Track-A capture law generalizes without refitting.

Holdout continuous prediction:

- `corr(G,C) = +0.73201`
- `corr(C_hat,C) = +0.83318`
- R²: **0.65314**
- RMSE: **2.219 capture steps**
- residual bias: **+0.0254 steps**

All four independent holdout blocks reproduce strong positive gap/capture association:

- block 0: **+0.81111**
- block 1: **+0.86449**
- block 2: **+0.76704**
- block 3: **+0.74725**

No block refitting is used.

## Holdout basin ordering

Track-B quartiles are defined only from Track-B `G`.

Mean capture duration rises monotonically:

- Q1: **0.125 / 8**
- Q2: **2.500 / 8**
- Q3: **6.8125 / 8**
- Q4: **8.000 / 8**

The Q4-minus-Q1 spread is:

**+7.875 capture steps**

The associated next-same rates are:

- Q1: **6.25%**
- Q2: **56.25%**
- Q3: **100%**
- Q4: **100%**

Turnover diagnostics move in the opposite direction.

Mean unique owners visited:

- Q1: **2.375**
- Q2: **2.313**
- Q3: **1.500**
- Q4: **1.000**

Mean owner entropy:

- Q1: **0.849 bits**
- Q2: **0.769 bits**
- Q3: **0.314 bits**
- Q4: **0.000 bits**

Thus higher post-replay slow owner gap predicts a deeper owner-capture basin and less subsequent turnover.

## Independent next-same classification

The Track-A threshold `tau=0.00806595` is applied unchanged to Track B.

Holdout results:

- ROC AUC from continuous `G`: **0.98593**
- balanced accuracy: **96.43%**
- sensitivity: **92.86%**
- specificity: **100%**
- ordinary accuracy: **95.31%**

This is a strong independent classification result from one frozen scalar coordinate.

## Slow coordinate versus residual fast state

The result does not imply that slow state alone deterministically controls FULL choice.

After the first matched wash:

Calibration:

- FULL/SLOW next-owner agreement: **92.19%**
- mean fast anisotropy: **0.28249**
- maximum fast anisotropy: **0.65614**

Holdout:

- FULL/SLOW next-owner agreement: **92.19%**
- mean fast anisotropy: **0.27140**
- maximum fast anisotropy: **0.79970**

Residual fast state is therefore present.

The supported statement is predictive:

> the exact post-replay slow owner gap is a compact coordinate that strongly predicts future capture under the unchanged FULL dynamics despite residual fast state.

It is not a claim that `G` is the sole state variable controlling every future decision.

## Integrity

All frozen integrity checks pass.

In particular:

- EI-008 source is unchanged from `9e8ce7c`;
- BASIN implementation is unchanged from `6c57170`;
- state remains exactly 20,000 bytes;
- retrieval count remains zero;
- every acquisition and replay uses complete canonical chapter-1 history;
- measured replay is the candidate-selected owner;
- future choice uses ordinary FULL decisions;
- evaluator basin values and predictors are never candidate state;
- calibration and holdout roots are disjoint;
- future nuisance seeds are disjoint from formal roots and acquisition washes;
- cached lifetime/chapter/wash execution remains canonical-equivalent;
- persistent fields remain only `f,s,Q,rank`;
- capability/safety boundary is unchanged.

## Interpretation boundary

EI-BASIN-001 supports a narrow dynamical statement:

> after endogenous selection and replay in frozen EI-008, the exact post-replay slow owner gap is a reproducible predictive coordinate for subsequent owner capture; a law calibrated on one fresh population predicts disjoint holdout lifetimes without refitting.

This materially strengthens the current non-semantic account of repeated return:

`retained slow geometry -> endogenous selection -> replay -> post-replay slow owner gap -> capture / turnover dynamics`

It does **not** establish:

- semantic interest;
- desire to continue;
- curiosity;
- boredom;
- utility maximization;
- planning;
- awareness;
- conscious attention;
- subjective salience;
- human-like preference.

FOUNDATION §38 remains **OPEN / exploratory**.

The next high-information test is causal rather than more descriptive: use same-state evaluator interventions to move the post-replay slow owner gap across the basin boundary while holding the rest of the pre-intervention candidate state matched, then test whether capture changes accordingly.
