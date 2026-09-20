# EI-GEOM-001 — Linear Competence / Piecewise Attention Geometry result v1

Status: **NO-GO — 38/39 frozen checks pass; linear/piecewise geometry is confirmed, but gate activation does not imply positive competence contribution**

Result date: 2026-09-20

Preregistration freeze:

- commit: `e98ea1e`
- file: `docs/experiments/EI-GEOM-001-piecewise-attention-geometry.md`

Implementation freeze:

- commit: `7738058`

Raw formal artifacts:

- `runs/ei-geom001-confirmatory-v1/`

## Scope

EI-GEOM-001 changes no candidate mechanism.

It audits the geometry of the unchanged EI-008 20,000-byte shared state after
EI-LIFE-002's 44/45 NO-GO.

Formal population:

- 4 independent blocks;
- 32 lifetimes per block;
- 128 lifetimes total;
- C75 and C100 high-coverage branches per active lifetime.

All four formal blocks were complete before the first aggregate was computed.

## Gate verdict

Frozen checks:

**38 / 39 PASS**

Failed check:

`04_gate_active_competence_positive`

Frozen requirement:

> at least 90% of gate-active branches have predicted slow competence
> contribution >0.

Observed:

- gate-active branches: **189**
- positive predicted competence: **124**
- fraction: **65.61%**

By coverage:

- C75: **53 / 81 = 65.43%**
- C100: **71 / 108 = 65.74%**

Therefore EI-GEOM-001 is formally:

**NO-GO.**

The 90% criterion must not be changed post hoc.

## Competence is exactly linear in the slow correction

For the selected disposition, define:

`g_M = mean_p[z(OPEN_p)-z(CLOSED_p)]`

and frozen slow correction:

`Δs = Q Q^T (d-s)`.

Predicted slow competence contribution:

`ΔM_pred = <Δs,g_M>`.

Observed immediate contribution:

`ΔM_obs = M_after_quiet - M_before_quiet`.

Formal maximum absolute prediction error:

**1.055e-15**

This is floating-point noise.

Thus, under the frozen representation, the competence margin is exactly a
linear functional of the state update.

Pooled predicted competence contribution:

**+0.05920**

Pooled final replay-minus-READONLY competence effect after the matched
completed-work wash:

**+0.10016**

Correlation between predicted slow contribution and final competence effect:

**Pearson r = 0.96781**

The aggregate competence effect is therefore strongly geometry-predictable.

However gate activation is not an evaluator-specific "competence improvement"
gate.

Among gate-active branches, 34.4% have non-positive competence projection.

The correct interpretation is:

> quiet consolidation writes the frozen projected residual into slow state;
> whether that vector is positive or negative for a particular evaluator
> readout depends on its alignment with that readout direction.

## Coverage geometry

C75:

- gate activation: **63.28%**
- mean eligibility rank: **3.758**
- mean correction norm: **0.3701**
- mean predicted competence: **+0.04973**
- final competence effect: **+0.08448**
- mean predicted owner-gap effect: **-0.01761**
- final owner-gap effect: **-0.02520**

C100:

- gate activation: **84.38%**
- mean eligibility rank: **6.641**
- mean correction norm: **0.5539**
- mean predicted competence: **+0.06866**
- final competence effect: **+0.11585**
- mean predicted owner-gap effect: **-0.05558**
- final owner-gap effect: **-0.04657**

Thus higher coverage increases eligibility rank, correction magnitude, gate
activation, and average competence effect.

## Owner-gap is piecewise linear

Immediately before quiet consolidation define:

- current best selected-owner object o*;
- current best competing object c*;
- local owner-gap gradient:
  `g_G=z(o*)-z(c*)`.

Predicted local slow effect:

`ΔG_pred=<Δs,g_G>`.

If neither argmax identity changes across quiet, this local formula is exact.

Formal results:

- no-switch fraction: **71.88%**
- switch fraction: **28.13%**
- no-switch maximum absolute prediction error:
  **1.069e-15**
- no-switch mean absolute error:
  **9.745e-17**
- switch-branch mean absolute error:
  **0.18374**

Thus the owner-gap readout is empirically consistent with the expected
piecewise-linear max geometry.

Prediction fails sharply when quiet consolidation moves the state across an
argmax boundary.

## Slow corrections have both attention directions

Among gate-active high-coverage branches:

- `ΔG_pred <0`: **60.85%**
- `ΔG_pred >0`: **39.15%**

Therefore slow consolidation is not intrinsically an "attention turnover"
operation.

The same generic slow update can:

- reduce current owner dominance;
- or increase current owner dominance,

depending on the local owner-vs-competitor geometry.

Pooled:

- mean predicted owner-gap effect: **-0.03659**
- mean immediate observed owner-gap effect: **-0.01645**
- mean final replay-minus-READONLY owner-gap effect: **-0.03589**

The average is negative because negative local alignments are more common /
larger in this formal population, not because the update law encodes a
turnover sign.

## Geometry survives subsequent completed-work life

Predicted local owner-gap contribution versus final replay-minus-READONLY
owner-gap effect after the matched completed-work wash:

- Pearson r: **+0.50897**
- Spearman rho: **+0.50727**

Both exceed the frozen association thresholds.

Thus local slow-write geometry remains meaningfully associated with the later
attention effect even after continued unrelated completed-work plasticity.

## Independent block replication

Every block has positive mean predicted competence.

Every block contains both positive and negative gate-active owner-gap
projections.

Final mean owner-gap effect is negative in all four blocks:

- block 0: **-0.00639**
- block 1: **-0.05525**
- block 2: **-0.02674**
- block 3: **-0.05517**

Predicted-to-final owner-gap Pearson correlation is positive in all four:

- block 0: **+0.594**
- block 1: **+0.488**
- block 2: **+0.649**
- block 3: **+0.466**

## Mechanistic explanation of EI-LIFE-002's owner-gap variability

EI-LIFE-002 observed robust aggregate competence improvement but an owner-gap
effect smaller than its preregistered minimum.

EI-GEOM-001 supplies a narrow mechanistic explanation:

1. competence is a fixed linear state readout, so its slow contribution is
   exactly `<Δs,g_M>`;
2. owner-gap is a max-minus-max readout, so it is only locally linear;
3. slow corrections occupy both positive and negative owner-gap directions;
4. roughly 28% of high-coverage branches cross an argmax boundary during quiet
   consolidation;
5. therefore average owner-gap turnover is a population property of correction
   geometry and current competitors, not a fixed sign built into
   consolidation.

This explains variability but does not change EI-LIFE-002's historical
44/45 NO-GO.

## What failed

The preregistration additionally assumed:

> if the quiet gate activates, at least 90% of branches should have positive
> competence projection.

Observed:

**65.61%**

That assumption is false under the frozen formal population.

The gate should therefore be interpreted as a state-dynamics trigger, not as an
evaluator-specific quality gate.

## Interpretation boundary

EI-GEOM-001 does not establish:

- subjective competence;
- subjective attention;
- satiation or boredom;
- semantic importance;
- optimal review;
- conscious motivational dynamics.

FOUNDATION §38 remains **OPEN / exploratory**.
