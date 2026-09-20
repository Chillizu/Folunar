# EMERGENT-INTEREST EVIDENCE AUDIT v16

Status: **OPEN — EI-CAP-001 is a 53/54 NO-GO; replacement-limited capacity law is strongly supported but the behavioral checkpoint is not slow-clean**

Audit date: 2026-09-20

## Preserved recent chain

- EI-GEOM-004 v2: 35/35 PASS.
- EI-LIFE-003: 55/57 NO-GO.
- EI-CAP-001: **53/54 NO-GO**.

No historical threshold is weakened.

## Calibration result

Independent Track A gives:

- gate fraction 0.77369;
- mean eligibility rank 8.52;
- mean prior-gradient coverage 0.21550;
- target slope +0.00104;
- erase slope -0.22512;
- total replacement slope -0.22408.

Derived without holdout fitting:

- survival factor 0.82663;
- acquisition half-life 3.64 later dispositions.

All calibration and block-replication gates pass.

## Independent capacity prediction

Track B uses disjoint worlds.

First-four margin decay predicted from Track-A survival factor has:

- RMSE 0.01038;
- R² 0.94817.

First-four margin falls:

- K4 0.2124;
- K8 0.1055;
- K16 0.0211;
- K20 0.0008.

Latest-four margin at K32 remains 0.2119 with 72.6% pairwise OPEN.

This supports a moving capacity window.

## Formal failure

The sole failed criterion is checkpoint fast-state cleanliness.

Required:

<=0.02 mean fast anisotropy at every checkpoint.

Observed:

approximately 0.28–0.32.

Therefore the behavioral margin curve cannot be treated as a pure slow-state
capacity readout.

## Post-formal exploration

Four extra evaluator-side completed-work washes reduce fast anisotropy below
0.007 while preserving slow state.

Under that cleaner measurement, behavioral holdout prediction remains
directionally similar but drops to roughly R² 0.80.

Thus residual fast state contributed materially to the exceptionally high v1
behavioral prediction.

## Current integrated mechanism picture

Evidence now supports:

1. fast causal trajectories;
2. resettable eligibility;
3. exact slow replacement;
4. exact long-lifetime local-write composition;
5. strong shared-capacity self/collateral competition;
6. a proportional old-competence erase law during new acquisition;
7. a recent-disposition moving window.

The unresolved point is how much of the observed behavioral capacity curve is
slow replacement versus residual fast state at ordinary ecological
checkpoints.

## Current §38 verdict

FOUNDATION §38 remains:

**OPEN / exploratory.**

The next confirmatory repair should target slow competence directly and use
fast-washed behavioral probes as secondary validation.
