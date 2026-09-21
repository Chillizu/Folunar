# Emergent-Interest Evidence Audit v21

Status: **EI-BASIN-001 strengthens the non-semantic dynamical null; §38 remains OPEN / exploratory**

Date: 2026-09-21

## New evidence

EI-BASIN-001 is a frozen calibration/holdout test of unchanged EI-008.

It asks whether one exact post-replay slow geometric coordinate predicts the subsequent endogenous return trajectory.

Preregistration:

- `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`
- freeze: `957d05c`

Implementation freeze:

- `6c57170`

Pre-holdout calibration freeze:

- `docs/experiments/EI-BASIN-001-calibration-freeze.md`
- commit: `829ce28`

Formal population:

- 64 fresh calibration lifetimes, 228M–231M;
- 64 fresh holdout lifetimes, 232M–235M.

Verdict:

**39 / 39 PASS**

## What the result adds

The exact post-replay slow owner gap `G` is reconstructed from the frozen candidate slow state and the exact quiet correction `P_Q(d-s)`.

A clipped-linear law is fit on Track A only:

`C_hat(G)=clip(3.8393542 + 30.1601509*G,0,8)`

The fit is frozen before Track B is opened.

On independent holdout:

- `corr(G,C)=+0.7320`
- `corr(C_hat,C)=+0.8332`
- R² = **0.6531**
- RMSE = **2.219 steps**

All four holdout block gap/capture correlations are positive and strong:

**+0.811, +0.864, +0.767, +0.747**

The frozen next-same threshold `G>=0.00806595` yields holdout:

- AUC **0.9859**
- balanced accuracy **0.9643**
- sensitivity **0.9286**
- specificity **1.0000**
- accuracy **0.9531**

Holdout quartiles show a sharp basin ordering:

- Q1 capture **0.125 / 8**
- Q2 **2.50 / 8**
- Q3 **6.81 / 8**
- Q4 **8.00 / 8**

## What this does not show

The future FULL trajectory is not purely slow-state execution.

After the first matched wash, holdout fast anisotropy remains nontrivial and FULL/SLOW next-owner agreement is 92.19%, not 100%.

Therefore v21 does not claim a one-dimensional deterministic reduction of EI-008.

It establishes a strong predictive coordinate inside the full dynamics.

## Effect on §38

The evidence against anthropomorphic over-interpretation is now stronger.

Current formal evidence supports:

- finite shared replacement capacity;
- retained slow score capture of the current neutral choice;
- failure of immediate prospective replay value;
- failure of reliable H=8 environment-averaged prospective value;
- a reproducible slow owner-gap capture basin that predicts repeated return and turnover.

The strongest controlled null is now:

`retained slow geometry -> selection -> replay -> post-replay slow owner gap -> capture / turnover`

This explains substantial repeated-return behavior without:

- explicit interest state;
- target-indexed preference slots;
- utility prediction;
- review scheduling;
- recurrence counters;
- subjective constructs.

Therefore EI-BASIN-001 does not close §38.

It makes the burden for a future emergent-interest claim higher.

## Next falsifiable frontier

The next high-information experiment should not add a semantic label.

It should test causality of the basin coordinate.

Use same-state evaluator clones and matched future environments to intervene on slow geometry so that `G` crosses a preregistered boundary while keeping the rest of the intervention as controlled as possible.

A causal sign change in capture under such basin-crossing intervention would strengthen the dynamical mechanism.

Failure would show that `G` is predictive but not itself a sufficient causal coordinate.

Either outcome remains a mechanism result, not evidence of subjective interest.

FOUNDATION §38 remains **OPEN / exploratory**.
