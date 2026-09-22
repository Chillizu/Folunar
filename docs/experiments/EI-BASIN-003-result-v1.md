# EI-BASIN-003 — Fresh local reaction-coordinate equivalence result

Status: **FORMAL 38/40 NO-GO**

Date: 2026-09-22

Preregistration freeze:

`ce6708b` — Freeze EI-BASIN-003 local reaction-coordinate equivalence

Implementation freeze:

`8a5a0b2` — Implement frozen EI-BASIN-003 equivalence audit

Raw formal run:

`runs/ei-basin003-confirmatory-v1/`

## Verdict

**38 / 40 frozen checks pass.**

The two failed checks are:

- `03_geometry_eligibility`;
- `04_block_eligible_minimum`.

No threshold is weakened or reinterpreted.

EI-BASIN-003 is therefore a formal **NO-GO**.

## Formal population

Fresh roots:

- block 0: 240M;
- block 1: 241M;
- block 2: 242M;
- block 3: 243M.

Total worlds:

**128**

Initial neutral action rate:

**100%**

Selected-handle evaluator-OPEN precision:

**83.59%**

Both viability checks pass.

## Geometry coverage failure

The preregistration required:

- geometry eligibility among active worlds >= **50%**;
- at least **12 eligible worlds per block**.

Observed:

- active: **128 / 128**;
- eligible: **57 / 128 = 44.53%**;
- block eligible counts: **15, 15, 18, 9**.

Thus:

- overall coverage misses the frozen 50% threshold;
- block 3 misses the frozen 12-world minimum.

Reason counts:

- `ok`: **57**;
- `d_norm_gate`: **14**;
- `gap_drift`: **57**.

The formal result cannot be upgraded by conditioning only on the 57 eligible
worlds because sufficient fresh-population coverage was itself a preregistered
part of the claim.

## Equivalence behavior inside the eligible local cell

All frozen trajectory-equivalence checks pass among the preregistered eligible
population.

Mean matched ± H=8 capture absolute difference:

**0.04971 step**

Frozen limit:

<= **0.10**

Lifetime-level deterministic bootstrap 95% interval:

**[0.01170, 0.10088]**

Frozen upper-bound requirement:

< **0.15**

Capture-difference fraction:

**1.535%**

Frozen limit:

<= **5%**

Block mean capture absolute differences:

- block 0: **0.01389**;
- block 1: **0.06944**;
- block 2: **0.04167**;
- block 3: **0.09259**.

All are below the frozen 0.25 limit.

Future-environment means:

- environment 0: **0.01462**;
- environment 1: **0.10526**;
- environment 2: **0.01170**;
- environment 3: **0.06725**.

All are below the frozen 0.25 limit.

Held-out direction means:

- direction 3: **0.05263**;
- direction 4: **0.04386**;
- direction 5: **0.03070**;
- direction 6: **0.06579**;
- direction 7: **0.02632**;
- direction 8: **0.07895**.

All are below the frozen 0.25 limit.

Mean selected-owner occupancy absolute difference:

**0.11696 step**

Frozen limit:

<= **0.15**

Occupancy-difference fraction:

**6.213%**

Frozen limit:

<= **8%**

First-owner difference fraction:

**1.023%**

Frozen limit:

<= **2.5%**

Next-same difference fraction:

**0.219%**

Frozen limit:

<= **1%**

Mean within-world×environment capture range across the 12 held-out branches:

**0.14474 step**

Frozen limit:

<= **0.35**

Thus, conditional on remaining within the preregistered local max-identity
cell, the scalar-coordinate equivalence pattern reproduces strongly on fresh
worlds and six held-out directions.

That conditional observation does not rescue the formal coverage failure.

## Geometry integrity inside eligible worlds

All frozen exactness/locality checks pass.

Held-out directions are exactly:

`3,4,5,6,7,8`

The exploratory directions `0,1,2` are not reused.

Maximum target-gap error:

**5.83e-16**

Maximum matched ± perturbation-norm error:

**1.39e-16**

Maximum held-out orthogonal dot with `d`:

**2.30e-18**

Mean perturbation / post-replay slow norm:

**6.54%**

Frozen limit:

<= **8%**

Maximum:

**13.28%**

Frozen limit:

<= **18%**

All candidate-integrity checks pass:

- EI-008 source unchanged from `9e8ce7c`;
- state remains exactly 20,000 bytes;
- retrieval count remains zero;
- only `s` is modified by evaluator geometry branches;
- post-replay `Q` is clear;
- post-replay `rank == 0`;
- future choices remain ordinary FULL decisions;
- future wash identities are matched;
- namespaces are disjoint;
- cached execution remains canonical-equivalent;
- persistent fields remain exactly `f,s,Q,rank`;
- capability boundary is unchanged.

## Post-result geometry-boundary diagnostic

This section is reporting-only and does not alter the formal verdict.

Among the 57 `gap_drift` worlds:

- **27 / 57** already fail exact full owner-gap preservation on the pure
  `ALONG +0.03` branch;
- the remaining **30 / 57** keep ALONG locally valid but drift under at least
  one held-out orthogonal branch.

Therefore two boundary mechanisms are present.

### 1. Along-direction cell crossing

For 27 worlds, moving the local selected-owner-versus-current-competitor pair
by +0.03 changes some max identity in the full max-minus-max owner-gap
functional.

The local affine pair coordinate therefore leaves its original piecewise
linear cell even without an orthogonal perturbation.

### 2. Orthogonal cell crossing

For another 30 worlds, ALONG remains inside the cell but at least one
held-out direction changes which dormant object realizes the selected-owner or
competitor maximum.

This makes the full owner gap drift even though the original local pair
projection is exactly preserved.

Across all gap-drift worlds:

- maximum branch target-gap error: **0.11796**;
- mean branch absolute target-gap error: **0.00624**;
- median world maximum gap error: **0.01838**;
- mean world maximum gap error: **0.02556**;
- **40 / 57** have world maximum gap error >0.01.

Block reason structure:

- block 0: 15 ok / 12 gap-drift / 5 d-norm;
- block 1: 15 ok / 14 gap-drift / 3 d-norm;
- block 2: 18 ok / 11 gap-drift / 3 d-norm;
- block 3: 9 ok / 20 gap-drift / 3 d-norm.

The formal failure is therefore a real **chart-coverage boundary**, not a
trajectory-equivalence failure inside the chart.

## Scientific interpretation

The preregistered strong statement fails:

> one fixed local scalar owner-gap chart at scale 5 covers enough fresh
> post-replay states to support a population-level local-equivalence claim.

What survives as conditional evidence is narrower:

> where the selected-owner and strongest-competitor max identities remain
> stable, fixed scalar `G` leaves H=8 capture remarkably insensitive to six
> held-out orthogonal slow-state directions.

This is exactly the distinction between:

- a useful local reaction coordinate;
- a globally or broadly sufficient scalar coordinate.

EI-BASIN-003 supports the first only conditionally and formally rejects the
predeclared coverage needed for the second claim.

## Next falsifiable frontier

Do not lower the 50% eligibility threshold.

Do not reduce the block minimum after seeing this result.

Do not relabel 38/40 as a PASS.

The highest-information next step is a spent-root **piecewise reaction-chart
audit** on the now-spent 240M–243M formal roots:

1. quantify coverage as a function of target-gap shift;
2. separate ALONG cell crossings from orthogonal cell crossings;
3. test whether each stable argmax cell has its own reliable local scalar
   coordinate;
4. determine whether a small finite set of piecewise charts explains the
   residual without adding semantic state.

Only after that feasibility work should another fresh formal namespace be
considered.

## Interpretation boundary

This NO-GO does not support semantic interest.

It also does not invalidate EI-BASIN-002's causal slow-gap result.

The stronger non-semantic interpretation is now piecewise:

`post-replay slow state`
→ local max-identity cell
→ local owner-gap coordinate
→ capture basin,
with chart transitions creating higher-dimensional boundaries.

Prospective-value NO-GOs remain binding.

FOUNDATION §38 remains **OPEN / exploratory**.
