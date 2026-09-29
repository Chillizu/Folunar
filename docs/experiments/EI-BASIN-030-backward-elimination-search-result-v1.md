# EI-BASIN-030 backward-elimination k=8 search approximation result v1

Status: **DEVELOPMENT-NO-GO**

Design freeze:

`1484cac Design EI-BASIN-030 backward elimination search`

Implementation freeze:

`b6556fc Implement EI-BASIN-030 backward elimination search`

## Purpose

EI-BASIN-030 tested whether the exhaustive `C(16,8)=12870` adaptive-k8
support search could be approximated by deterministic backward elimination
while leaving the scientifically supported estimator otherwise unchanged:

- 16 calibration-fast proposals;
- exact full-16 fast target;
- 8 expensive boundary evaluations;
- same convex weighting;
- same EI-BASIN-016 boundary model.

The approximate search evaluates exactly:

`16+15+14+13+12+11+10+9 = 100`

candidate children per state, or:

`100 / 12870 = 0.00777000777000777`

approximately **0.777%** of the exhaustive candidate count.

## Development source

Only the 591 already-spent pre-EI-BASIN-024 geometry states were used.

The artifact records:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`
- `selector_reads_boundary_values = false`

## Frozen GO gate

The search approximation had to retain at least 90% of the historical
reconstruction improvement from fixed B8G to exhaustive adaptive weighted k8.

Frozen ceilings:

- worst coordinate nRMSE <= **0.10358617672190355**
- mean coordinate nRMSE <= **0.10038142084009227**
- worst probability-cell RMSE <= **0.03228994290225535**
- mean probability-cell RMSE <= **0.025404480749549048**

All four were required.

## Result

Observed:

- worst coordinate nRMSE: **0.130408** — FAIL
- mean coordinate nRMSE: **0.113163** — FAIL
- worst probability-cell RMSE: **0.053161** — FAIL
- mean probability-cell RMSE: **0.028293** — FAIL

Therefore:

# **EI-BASIN-030 = DEVELOPMENT-NO-GO**

No fresh transfer experiment may use this backward-elimination selector.

Worst coordinate regime:

- N10 nRMSE: **0.130408**
- RMSE: **0.007822**
- Spearman(B8be,B16): **0.981383**

Worst probability cell:

- N10 block 3 RMSE: **0.053161**

Support agreement with exhaustive selection:

- mean overlap: **4.024 / 8**
- median overlap: **4 / 8**
- exact support matches: **22 / 591**

Weighting remained non-degenerate:

- mean ESS: **7.463**
- minimum ESS: **6.324**
- mean max weight: **0.1830**
- maximum single weight: **0.2894**

Thus the failure is not a weight-collapse artifact.

## Mechanistic interpretation

Backward elimination approximately minimizes the same fast-barycenter
surrogate, but its greedy path changes the final support enough to damage
boundary reconstruction substantially.

The search approximation therefore does not preserve the supported estimator
well enough under the frozen gate.

## Timing profile of the supported EI-BASIN-024 path

A reporting-only timing profile was computed from the 567 primary-eligible
EI-BASIN-024 fresh states carrying timing metadata.

Mean / median:

- proposal generation:
  **1.980s / 1.295s**
- exhaustive selection + convex weighting:
  **0.061s / 0.033s**
- 8 candidate boundary evaluations:
  **0.0078s / 0.0041s**

Mean fraction of the candidate geometry path:

- proposal generation: **96.39%**
- selection + weighting: **3.22%**
- candidate boundary evaluations: **0.39%**

Therefore support-search optimization is not the dominant practical cost in
this implementation.

Even a perfect elimination of search time would offer limited total speedup
relative to accelerating calibration proposal generation.

## Research decision

Do not continue with small variations of greedy search solely to reduce the
12870 subset enumeration.

The engineering hotspot is the 16 calibration washes.

A code audit identified a potentially exact optimization:

- calibration wash updates `f`, then performs anisotropy/Q-rank bookkeeping;
- the Q/rank bookkeeping never feeds back into the subsequent `f` update;
- calibration branches are used only for their final `f.copy()`;
- their Q/rank state is discarded immediately.

A 9-state cross-regime probe that preserved the exact +1/-1 floating-point
update order while skipping unobservable Q/rank bookkeeping found:

- all 9 × 16 calibration fast vectors **bitwise identical**;
- maximum absolute difference: **0.0**;
- baseline median calibration time: **0.351s**;
- fast-only median: **0.117s**;
- median speedup: approximately **3.00×**.

This motivates EI-BASIN-031 as an implementation-equivalence audit rather than
a new scientific estimator.

Raw development artifacts:

`runs/ei-basin030-backward-elimination-search-v1/`
