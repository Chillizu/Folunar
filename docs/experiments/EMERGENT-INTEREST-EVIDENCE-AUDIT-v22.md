# Emergent-Interest Evidence Audit v22

Status: **EI-BASIN-002 establishes causal capture geometry while strengthening the non-semantic dynamical null; §38 remains OPEN / exploratory**

Date: 2026-09-21

## New evidence

EI-BASIN-002 is a frozen same-state evaluator intervention test of unchanged EI-008.

Preregistration:

- `docs/experiments/EI-BASIN-002-causal-slow-gap-intervention.md`
- freeze: `50689ab`

Implementation freeze:

- `488221d`

Formal population:

- 128 fresh lifetimes
- roots 236M–239M
- four matched future nuisance environments
- H=8
- five evaluator branches from common post-replay bytes: BASE / UP / DOWN / SHAM-UP / SHAM-DOWN

Verdict:

**42 / 42 PASS**

## Primary causal result

Among 127 active worlds, 111 satisfy the preregistered geometry gate.

The local slow-state intervention produces:

- mean UP-minus-DOWN capture: **+3.0563 / 8 steps**
- paired-bootstrap 95% CI: **[+2.4955,+3.6239]**
- positive environment-averaged capture effect in **71.17%** of eligible lifetimes
- all four block means positive
- all four future-environment means at least **+2.65 steps**

First future same-owner probability changes by:

- mean UP-minus-DOWN: **+49.55pp**
- 95% CI: **[+41.89,+57.21]pp**
- all four blocks above +40.8pp
- all four future environments above +45.0pp

This is a same-state causal result.

## Magnitude control

The intervention is small relative to the post-replay slow state:

- mean intervention / slow norm: **4.59%**
- maximum: **9.49%**

The score-neutral norm-matched sham yields:

- mean symmetric sham capture effect: **-0.0484 steps**
- 95% CI: **[-0.1182,+0.0169]**
- zero first-decision handle/action mismatches versus BASE
- current owner-gap numerical drift no larger than **2.78e-16**

Therefore intervention magnitude alone does not explain the causal effect.

## What changed scientifically

Before EI-BASIN-002, the strongest basin statement was predictive:

`post-replay slow owner gap -> predicts capture`.

After EI-BASIN-002, the controlled statement is stronger:

`small local slow-gap-aligned perturbation -> causally changes capture`.

This closes the specific predictive-versus-causal gap left by EI-BASIN-001.

## What did not change

The prospective-value results remain negative.

EI-CHOICE-001 remains a formal NO-GO for immediate replay consolidation value.

EI-CHOICE-003 remains a formal NO-GO for reliable H=8 environment-averaged future slow utility.

The new result therefore does not justify a value-policy interpretation.

Residual fast state also remains material:

- mean post-step-0 fast anisotropy: **0.3159**
- FULL/SLOW first-owner agreement: **86.35%**

The system is not reduced to one deterministic scalar.

## Effect on §38

The strongest current non-semantic account is now:

`retained slow geometry`
→ endogenous neutral selection
→ genuine replay
→ causal post-replay slow geometry
→ capture / turnover dynamics.

This account explains repeated return using only the already-frozen candidate state and generic consolidation dynamics.

No candidate-side variable corresponding to interest, target identity, utility, review priority, recurrence count, or future-value estimate is required.

In one sense the mechanism is more agent-like dynamically: the return loop has a real causal attractor coordinate.

In the scientifically relevant sense for §38, however, the burden for a semantic emergent-interest claim becomes higher, not lower. Any such claim must explain evidence not already predicted by this causal capture mechanism plus the known shared-capacity and recency laws.

## Next falsifiable frontier

The next experiment should not add an `interest_score`.

A high-information follow-up should ask what *causal component* of the basin loop matters next.

Candidate questions include:

- whether the capture effect persists after forcing the first future owner decision to be matched, separating **first-return mediation** from deeper state persistence;
- whether equal current owner gap reached through different slow-state directions produces equivalent future capture, testing whether `G` is a sufficient coordinate or only one projection of a higher-dimensional basin;
- whether naturally generated replay-induced gap changes predict the same causal response curve as evaluator interventions.

These should begin as spent-root feasibility studies before any new formal seed namespace is reserved.

FOUNDATION §38 remains **OPEN / exploratory**.
