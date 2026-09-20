# EI-GEOM-002 — Replacement Balance Geometry result v1

Status: **PASS — population replacement balance explains opposite competence / owner-gap tendencies**

Result date: 2026-09-20

Preregistration freeze:

- commit: `3d8c9a6`
- file: `docs/experiments/EI-GEOM-002-replacement-balance.md`

Implementation freeze:

- commit: `ff05660`

Raw formal artifacts:

- `runs/ei-geom002-confirmatory-v1/`

## Scope

EI-GEOM-002 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests whether the same eligibility-space
replacement

`Δs = P_Q d - P_Q s`

has different population balances along:

- the current owner-vs-competitor readout direction;
- the selected disposition's OPEN-vs-CLOSED competence direction.

Formal population:

- 4 independent blocks;
- 32 lifetimes per block;
- 128 lifetimes total;
- complete C100 replay of the currently selected disposition;
- one matched READONLY branch per active lifetime.

## Gate verdict

Frozen checks:

**39 / 39 PASS**

Failed checks:

**none**

EI-GEOM-002 v1 verdict:

**PASS.**

## Behavior / geometry guards

Across formal lifetimes:

- neutral non-IDLE rate: **100%**
- evaluator-OPEN precision: **83.59%**
- quiet-gate activation: **77.34%**
- mean eligibility rank: **6.13**
- mean correction norm: **0.4629**

All behavioral and geometry guards pass.

## Owner-gap replacement balance

Define:

- target owner support:
  `T_G = <P_Q d,g_G>`;
- old projected slow owner support:
  `O_G = <P_Q s,g_G>`;
- replacement effect:
  `R_G = T_G - O_G`.

Formal means:

- target support `T_G`: **+0.05560**
- old slow support `O_G`: **+0.12988**

Therefore:

`O_G - T_G = +0.07429`

Paired-bootstrap 95% CI:

**[+0.04345,+0.10908]**

Equivalently:

`R_G = -0.07429`

95% CI:

**[-0.10836,-0.04297]**

The preregistered owner-gap population-balance claims all pass.

The result supports the narrow mechanism:

> along the current owner-gap direction, the eligibility subspace contains more
> previously stored slow support for the current owner than the current fast
> directional target writes back on average.

Thus replacement tends to reduce owner dominance at the population level.

## Competence replacement balance

Define:

- target competence support:
  `T_M = <P_Q d,g_M>`;
- old projected slow competence support:
  `O_M = <P_Q s,g_M>`;
- replacement effect:
  `R_M = T_M - O_M`.

Formal means:

- target competence support `T_M`: **+0.26772**
- old competence support `O_M`: **+0.20455**

Therefore:

`T_M - O_M = +0.06317`

Paired-bootstrap 95% CI:

**[+0.03818,+0.08991]**

Equivalently:

`R_M = +0.06317`

95% CI:

**[+0.03801,+0.09041]**

Thus, along the competence direction, the current fast target exceeds the old
projected slow support on average.

This is the opposite population balance from owner-gap.

## Predictive geometry

Owner-gap:

- corr(old slow owner support, predicted replacement):
  **r = -0.685**
- corr(current target owner support, predicted replacement):
  **r = +0.640**
- corr(predicted replacement, final matched-life owner-gap effect):
  **r = +0.680**

Competence:

- corr(old competence support, predicted replacement):
  **r = -0.448**
- corr(predicted replacement, final matched-life competence effect):
  **r = +0.960**

All preregistered predictive thresholds pass.

The later completed-work wash therefore attenuates / perturbs the immediate
geometry but does not erase its predictive structure.

## Old-owner-support stratification

Formal active lifetimes were sorted by old projected owner support `O_G`.

Quartile mean predicted owner-gap replacement:

- Q1: **+0.01346**
- Q2: **-0.01216**
- Q3: **-0.04158**
- Q4: **-0.25688**

This sequence is strictly decreasing.

Q4 minus Q1:

**-0.27034**

Frozen requirement:

<= -0.10

**PASS**

Thus stronger pre-existing slow owner support is associated with much more
negative replacement along the owner-gap direction.

## Independent block replication

Owner balance `O_G-T_G` is positive in all four blocks:

- block 0: **+0.08095**
- block 1: **+0.08024**
- block 2: **+0.04301**
- block 3: **+0.09296**

Competence balance `T_M-O_M` is positive in all four:

- block 0: **+0.03011**
- block 1: **+0.06660**
- block 2: **+0.07220**
- block 3: **+0.08377**

Per-block old-owner-support correlations with predicted owner replacement are
all negative:

- -0.707
- -0.671
- -0.660
- -0.728

Predicted-to-final owner-gap correlations are all positive:

- +0.879
- +0.679
- +0.442
- +0.685

Predicted-to-final competence correlations are all strongly positive:

- +0.969
- +0.979
- +0.979
- +0.922

All block-robustness gates pass.

## Exact cached evaluator execution

The formal runner caches deterministic intrinsic operator coordinates to avoid
recomputing the same projection thousands of times.

Formal integrity audit confirms byte-identical state for:

- cached vs canonical completed-work wash;
- cached vs canonical complete chapter replay;
- cached vs canonical full K=8 lifetime construction.

All three frozen equivalence checks pass.

This is execution optimization only; the EI-008 update law is unchanged.

## Mechanistic interpretation

EI-GEOM-002 supports a compact shared-state explanation.

The slow update is not:

- "reduce interest";
- "increase competence";
- "satiate the selected target";
- "switch attention".

It is simply an eligibility-subspace replacement:

`Δs = P_Q(d-s)`.

Different behavioral readouts see different population balances of the same
replacement.

For owner-gap:

`old slow support > current target support`

on average, producing negative replacement.

For competence:

`current target support > old slow support`

on average, producing positive replacement.

This explains how unchanged shared dynamics can simultaneously show:

- increasing structural competence;
- decreasing short-horizon dominance of the currently selected disposition.

No dedicated competence or turnover controller is required.

## Relationship to earlier NO-GO results

EI-GEOM-002 does **not** revise:

- EI-LIFE-002's 44/45 NO-GO;
- EI-GEOM-001's 38/39 NO-GO.

Instead it explains their observed geometry more precisely.

EI-LIFE-002 correctly found that owner-gap turnover magnitude was weaker than
one preregistered minimum effect.

EI-GEOM-001 correctly found that gate activation is not an evaluator-specific
quality filter.

EI-GEOM-002 now shows that the population-level sign separation arises from
replacement balance, not from a gate-imposed semantic sign.

## Interpretation boundary

EI-GEOM-002 does not establish:

- subjective attention;
- subjective competence;
- satiation or boredom;
- conscious motivation;
- semantic importance;
- ecological optimality.

FOUNDATION §38 remains **OPEN / exploratory**.
