# EI-GEOM-002 Mechanistic Boundary Note

Status: **PASS — opposite population balances arise from one eligibility-space replacement**

Date: 2026-09-20

EI-GEOM-002 keeps EI-008 unchanged.

The central frozen equation is:

`Δs = P_Q d - P_Q s`.

The formal result shows that this same replacement has opposite average balance
along two evaluator directions.

## Owner-gap direction

Formal mean projected supports:

- old slow owner support: +0.12988
- current fast target owner support: +0.05560

Difference:

`old - target = +0.07429`

CI:

[+0.04345,+0.10908]

Thus the replacement is negative for owner-gap on average.

Old owner support is a strong predictor of how negative that replacement will
be:

`corr(O_G,R_G) = -0.685`.

The highest old-support quartile has mean predicted owner-gap replacement
-0.2569 versus +0.0135 in the lowest quartile.

## Competence direction

Formal mean supports:

- current fast target competence support: +0.26772
- old slow competence support: +0.20455

Difference:

`target - old = +0.06317`

CI:

[+0.03818,+0.08991]

Thus the same replacement is positive for competence on average.

Predicted competence replacement strongly predicts the final matched-life
competence effect:

`r = +0.960`.

## What this adds to EI-GEOM-001

EI-GEOM-001 established:

- competence is globally linear in `Δs`;
- owner-gap is piecewise linear because argmax identities may change;
- local owner-gap projections have mixed signs;
- gate activation does not guarantee positive competence.

EI-GEOM-002 adds:

> despite mixed individual signs, the population distribution has a stable
> replacement imbalance: old slow content dominates current target support
> along owner-gap, while current target support dominates old slow content
> along competence.

This is a population property, not an eventwise rule.

## Mechanistic boundary

The current evidence does not justify introducing an explicit "interest
decay", "satiation", "review priority", or "competence" variable.

A single target-agnostic replacement law plus readout geometry is sufficient to
produce the observed separation in the controlled synthetic setting.

What remains unexplained is **why lifetime/environment statistics create this
particular distribution of old-vs-target support**.

That distribution, rather than the update law itself, is now the active
mechanistic frontier.

FOUNDATION §38 remains OPEN / exploratory.
