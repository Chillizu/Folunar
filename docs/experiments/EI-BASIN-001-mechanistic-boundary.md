# EI-BASIN-001 Mechanistic Boundary Note

Status: **PASS — slow owner-gap is a strong independent predictor of owner capture, not a demonstrated subjective drive**

Date: 2026-09-21

## What is now established

The candidate's post-K8 neutral choice is already known to be slow-dominated from EI-CHOICE-002.

EI-BASIN-001 now follows the actual selected owner through genuine replay and ordinary quiet consolidation.

Immediately after that replay, define the exact slow-only owner gap:

`G = best slow score within selected owner - best slow score outside selected owner`

This single coordinate predicts how long the ordinary FULL candidate remains captured by that owner over the next eight choice/replay/consolidation opportunities.

The predictor is calibrated on 64 fresh lifetimes and tested without refitting on 64 disjoint holdout lifetimes.

## Frozen predictive law

Track-A calibration freezes:

`C_hat(G)=clip(3.8393542 + 30.1601509*G, 0, 8)`

and next-same threshold:

`tau=0.00806595`

Independent holdout:

- `corr(G,C)=+0.732`
- prediction correlation: **+0.833**
- R²: **0.653**
- RMSE: **2.22 steps**
- all four holdout block correlations: **+0.747 to +0.864**

The same frozen threshold predicts the first future owner with:

- AUC: **0.986**
- balanced accuracy: **96.4%**
- specificity: **100%**
- accuracy: **95.3%**

## Basin picture

Holdout capture duration by slow-gap quartile:

- Q1: **0.125 / 8**
- Q2: **2.50 / 8**
- Q3: **6.81 / 8**
- Q4: **8.00 / 8**

At the same time, owner diversity and entropy fall sharply.

A useful controlled picture is therefore:

`replay + quiet -> post-replay slow owner gap G -> capture basin depth -> persistence versus turnover`

This is a dynamical basin interpretation.

It is not a semantic motivation interpretation.

## Important residual-fast boundary

One completed-work wash does not eliminate fast state.

Holdout post-wash fast anisotropy remains:

- mean: **0.271**
- maximum: **0.800**

FULL and SLOW-ONLY next-owner decisions agree in:

**92.19%**

of holdout worlds.

Therefore the strongest supported statement is not:

> slow state alone deterministically causes every next choice.

It is:

> the slow owner gap is a compact, high-information coordinate that predicts the behavior of the full system despite residual fast dynamics.

The remaining disagreement is scientifically real and must not be hidden.

## Updated controlled mechanism chain

The strongest current chain is now:

`causal history`
→ exact fast dynamics
→ thresholded/resettable eligibility
→ exact slow write
→ finite shared slow capacity
→ retained slow score geometry
→ endogenous neutral selection
→ genuine replay
→ exact post-replay slow owner gap
→ capture basin / turnover trajectory.

The prospective-value arrows tested so far remain unsupported:

- `selection -> better immediate replay utility`: NO-GO;
- `selection -> reliable H=8 future utility`: NO-GO.

The new BASIN result explains repeated return more mechanistically without making it more intentional.

## What remains open

EI-BASIN-001 is predictive, not yet a direct intervention on `G`.

A future causal study can use byte-identical evaluator clones and intervene only on slow geometry so that the selected owner gap is moved to opposite sides of the frozen basin boundary, while preserving matched fast state, future washes, and replay history.

That test would ask whether crossing the basin boundary itself changes capture.

No new persistent owner slot, interest score, utility estimate, age counter, or scheduler is justified by this result.

FOUNDATION §38 remains **OPEN / exploratory**.
