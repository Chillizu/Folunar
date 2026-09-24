# EI-BASIN-003 canonical shared-context observability — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

Probe geometry was frozen before this audit in:

- `docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md`
- freeze commit: `0324fa4 Freeze shared-context observability probes`

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**.

## Probe family

For each geometrically dormant silent-memory state:

1. center the 64 handle-coordinate vectors;
2. compute the SVD of the 64 x 49 centered coordinate matrix;
3. retain right singular vectors with
   `sigma_i > 1e-10 * sigma_0`;
4. probe both signs of each retained vector.

All 16 dormant states have decision-relevant rank **48**, so each receives
**96 canonical shared-context rays**.

The one excluded state-space direction is numerically null for centered handle
score geometry.

For each ray, the exact positive first-exposure radius `rho` is obtained from
the piecewise-linear decision rule, including handle ties and the prominence
gate. The two slow states remain fixed; only the shared fast context moves.

## Population

The previous silent-memory audit contained 17 owner-equal post-split states:

- **1** fast-masked state;
- **16** geometrically dormant states.

Among the 16 dormant states:

- **1** re-expresses as different owners on the next observed step;
- **15** remain owner-equal.

The audit computes every frozen profile component before using this
next-step label.

## Decision-relevant rank and ray finiteness

All dormant states:

- rank: **48 / 49**;
- rays: **96**;
- median finite-ray fraction: **0.9583**;
- q10-q90 finite-ray fraction: approximately **0.9479-0.9740**.

The re-expression state has finite-ray fraction **0.9479**, which ranks only
**14 / 16** when larger fractions are ranked first.

Therefore the relevant signal is not simply "more directions eventually
expose the memory."

## Canonical minimum radius

The single re-expression state has:

- `R_ctx = 0.00323757`, rank **1 / 16**;
- canonical `R_axis = 0.005504995`, rank **1 / 16**;
- `R_axis / R_ctx = 1.70035`, low-rank **3 / 16**.

Across all dormant states, `R_axis / R_ctx` has median approximately **1.97**.
Thus the fixed 96-ray basis typically finds a first exposure within roughly a
factor of two of the arbitrary-direction local susceptibility radius.

## Full ray-radius distribution

For the re-expression state, finite `rho` quantiles are:

- q10: **0.0223141**
- q25: **0.0597523**
- q50: **0.328510**
- q75: **0.962218**
- q90: **4.00461**

Ranks among the 16 dormant states when smaller radius means more susceptible:

- q10: **1 / 16**
- q25: **1 / 16**
- q50: **1 / 16**
- q75: **1 / 16**
- q90: **2 / 16**

This is stronger than a single-ray minimum. The observed re-expression state
has a broadly compressed canonical radial profile through most of the
distribution.

With only one positive case, this remains a development-set observation rather
than evidence for a calibrated predictor.

## Fixed R_ctx shells

The frozen contract also evaluates exposure on shells at
`{1,2,4,8,16} * R_ctx`.

For the re-expression state:

- 1x: **0 / 96**
- 2x: **1 / 96**
- 4x: **4 / 96**
- 8x: **11 / 96**
- 16x: **19 / 96**

The corresponding high-exposure ranks are:

- 2x: **2 / 16**
- 4x: **2 / 16**
- 8x: **6 / 16**
- 16x: **7 / 16**

Large-shell angular coverage therefore does **not** uniquely separate the
observed re-expression state. Nor does owner-pair diversity become exceptional
at the larger shells.

The profile is better described as **radially compressed** than as
**angularly broad**.

## Development-set interpretation

The spent-root evidence favors the following descriptive distinction:

- `R_ctx` and `R_axis`: nearest susceptibility;
- finite-ray `rho` distribution: how rapidly exposure becomes available over
  canonical decision-relevant directions;
- shell exposure fractions: angular coverage at fixed relative radius;
- finite-ray fraction: whether exposure exists at all along most directions.

The one observed re-expression state is extreme on **radial scale**
(`R_axis`, q10-q75) but not on eventual ray finiteness or broad large-shell
coverage.

This suggests that a useful observability object is a **radial profile**, not a
single "fragility count."

## What is not supported

The spent audit does not justify:

- a cutoff at any observed `rho`;
- treating the re-expression state as representative of a frequency class;
- claiming high shell exposure causes natural future re-expression;
- selecting only the best-looking profile component and calling it formal.

The shell and finiteness results explicitly prevent that stronger reading.

## Fresh-data implication

The spent roots can now be treated as a development set.

If a fresh held-out experiment is opened, the primary predictor should be
frozen before data generation. A robust choice is the **median finite
canonical exposure radius q50**, because it summarizes the broad radial profile
rather than one extreme ray.

A proper fresh test should use an independent shared-context intervention and
must not reuse the realized natural next-step outcome as its only signal.

## Files

- frozen probe contract:
  `docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md`;
- audit:
  `experiments/ei_basin003_context_observability.py`;
- raw:
  `runs/ei-basin003-context-observability-spent-v1/`.
