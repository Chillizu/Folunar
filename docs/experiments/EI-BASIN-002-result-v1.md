# EI-BASIN-002 — Causal Slow-Gap Intervention result v1

Status: **PASS — 42/42 frozen checks pass; a small same-state slow-gap-aligned intervention causally changes full-dynamics owner capture beyond a norm-matched score-neutral sham**

Result date: 2026-09-21

Preregistration freeze:

- commit: `50689ab`
- file: `docs/experiments/EI-BASIN-002-causal-slow-gap-intervention.md`

Implementation freeze:

- commit: `488221d`

Raw formal artifacts:

- `runs/ei-basin002-confirmatory-v1/`

## Scope

EI-BASIN-002 changes no candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged and performs evaluator-side same-state interventions only after the ordinary candidate has:

1. completed the canonical K=8 acquisition lifetime;
2. made its own ordinary FULL neutral choice;
3. replayed that selected owner;
4. completed ordinary quiet consolidation.

The causal question is narrow:

> if byte-identical post-replay states receive a small slow-state perturbation aligned versus anti-aligned with the selected owner's local slow score gap, does subsequent H=8 owner capture change under the unchanged FULL dynamics?

This is a causal dynamics result, not an interest, desire, planning, utility, or subjective-value result.

## Formal population

Fresh formal roots:

- block 0: 236M
- block 1: 237M
- block 2: 238M
- block 3: 239M

Population:

- total worlds: **128**
- active worlds: **127 / 128**
- action rate: **99.22%**
- selected-handle evaluator-OPEN precision: **82.68%**
- geometry-eligible worlds: **111 / 127 active**
- eligibility rate: **87.40%**

Eligible worlds by block:

- block 0: **28**
- block 1: **25**
- block 2: **30**
- block 3: **28**

All frozen viability and eligibility requirements pass.

## Frozen intervention

From the byte-identical post-replay/post-quiet state, the evaluator identifies:

- the selected owner's best current SLOW-ONLY object;
- the strongest other-owner SLOW-ONLY object.

With intrinsic operator-coordinate difference

`d = z_owner - z_other`

and frozen `Delta=0.10`, define

`v = d / ||d||^2`.

The two causal branches are:

- UP: `s <- s + Delta*v`
- DOWN: `s <- s - Delta*v`

Only `s` changes.

A norm-matched sham uses the projected EI-008 identity direction, which changes all current dormant-object slow scores by the same scalar offset to numerical precision.

All five branches receive matched future washes within each environment.

## Intervention geometry

Formal geometry results:

- mean actual UP-minus-DOWN owner-gap separation: **+0.17261**
- every block mean gap separation: **+0.16878 to +0.17679**
- fraction with UP above and DOWN below historical BASIN-001 `tau=0.00806595`: **56.76%**
- mean intervention L2 norm: **0.08955**
- mean intervention / post-replay slow-state norm: **4.59%**
- maximum intervention / slow-state norm: **9.49%**
- maximum intervention norm: **0.19845**

The post-replay mean slow-state norm is approximately **1.9694**.

The sham remains score-neutral at the current owner-gap level:

- maximum owner-gap drift: **2.78e-16**
- maximum dormant-score-spread drift: **6.66e-16**
- first future FULL decision mismatch versus BASE: **0** across all eligible sham/environment branches.

Thus the main result cannot be attributed merely to adding an equal-L2 perturbation to slow state.

## Primary causal capture result

Per eligible lifetime, the four matched future environments are averaged before uncertainty analysis.

Frozen primary capture contrast:

`D_C = mean_e(C_up - C_down)`

Formal result:

- mean `D_C`: **+3.0563 H=8 steps**
- paired-bootstrap 95% CI: **[+2.4955, +3.6239]**
- eligible lifetimes with positive environment-averaged `D_C`: **71.17%**

All four blocks are positive:

- block 0: **+3.2768**
- block 1: **+3.4000**
- block 2: **+2.6833**
- block 3: **+2.9286**

All four future environments independently exceed the frozen +2.0-step threshold:

- environment 0: **+2.6486**
- environment 1: **+3.1351**
- environment 2: **+3.4414**
- environment 3: **+3.0000**

For context, pooled mean capture durations across eligible environment branches are:

- BASE: **3.9414 / 8**
- UP: **4.7410 / 8**
- DOWN: **1.6847 / 8**

This is a large same-state causal effect under matched future nuisance.

## Primary causal next-same result

Frozen next-same contrast:

`D_Y = mean_e(Y_up - Y_down)`

Formal result:

- mean `D_Y`: **+0.49550**
- paired-bootstrap 95% CI: **[+0.41892, +0.57207]**

All four blocks are positive and exceed +0.20:

- block 0: **+0.6161**
- block 1: **+0.4800**
- block 2: **+0.4083**
- block 3: **+0.4821**

All four future environments exceed +0.30:

- environment 0: **+0.5135**
- environment 1: **+0.4505**
- environment 2: **+0.5495**
- environment 3: **+0.4685**

Pooled first-future same-owner rates are:

- BASE: **59.91%**
- UP: **75.23%**
- DOWN: **25.68%**

The intervention therefore changes not only total capture duration but the very first future owner decision.

## Norm-matched sham

The preregistered symmetric sham contrast is:

`D_sham = mean_e((C_sham_up+C_sham_down)/2 - C_base)`

Formal result:

- mean `D_sham`: **-0.04842 steps**
- paired-bootstrap 95% CI: **[-0.11824, +0.01689]**

Pooled sham capture:

- SHAM-UP: **3.7095 / 8**
- SHAM-DOWN: **4.0766 / 8**
- BASE: **3.9414 / 8**

Both sham directions preserve the first future FULL decision exactly relative to BASE in every eligible environment branch.

This strongly separates directional score-gap manipulation from intervention magnitude alone.

## Turnover diagnostics

The primary gate concerns capture and next-same, but reporting-only turnover diagnostics move consistently with the causal manipulation.

Mean unique owners visited over H=8:

- UP: **1.709**
- BASE: **1.777**
- DOWN: **1.860**

Mean owner entropy:

- UP: **0.445 bits**
- BASE: **0.484 bits**
- DOWN: **0.527 bits**

Increasing the selected owner's slow-gap direction therefore deepens capture and modestly reduces owner turnover; decreasing it does the reverse.

No PASS threshold was attached to these reporting-only quantities.

## Residual fast-state boundary

The experiment does not remove fast state.

Across all eligible branches after the step-0 matched wash:

- mean fast anisotropy: **0.3159**
- FULL/SLOW first-owner agreement: **86.35%**

Therefore EI-BASIN-002 does not establish a one-dimensional deterministic slow-state model of every future decision.

The causal statement is narrower:

> changing slow state in the preregistered local owner-gap direction, while keeping the starting candidate state, replay history, fast state, future washes, and intervention norm controls matched, changes subsequent behavior of the full system.

## Gate verdict

Frozen checks:

**42 / 42 PASS**

Failed checks:

**none**

EI-BASIN-002 v1 verdict:

**PASS.**

## Integrity

All frozen integrity checks pass.

In particular:

- EI-008 is unchanged from historical freeze `9e8ce7c`;
- implementation was frozen at `488221d` before any 236M–239M formal world was opened;
- candidate persistent state remains exactly **20,000 bytes**;
- persistent fields remain only `f,s,Q,rank`;
- retrieval count remains zero;
- all acquisitions and replays use complete canonical chapter-1 histories;
- the candidate selects before intervention geometry is constructed;
- measured replay is exactly the candidate-selected owner;
- all evaluator branches start from the same post-replay bytes;
- UP/DOWN and SHAM branches alter only `s` at intervention time;
- evaluator intervention values never enter the real candidate;
- future decisions remain ordinary FULL candidate decisions;
- matched future wash identities are shared across branches;
- all four future namespaces are disjoint;
- formal roots, acquisition wash seeds, and future nuisance seeds are disjoint;
- intervention geometry never reads evaluator OPEN/CLOSED truth;
- cached lifetime/chapter/wash execution remains byte-equivalent to canonical EI-008 execution;
- dormant handles remain disjoint;
- capability/safety boundary is unchanged.

## Interpretation boundary

EI-BASIN-002 upgrades BASIN-001 from prediction to controlled local causation.

The supported mechanism chain is now:

`retained slow geometry`
→ endogenous neutral selection
→ genuine selected-owner replay
→ post-replay slow owner-gap geometry
→ **causally controllable capture depth**
→ persistence / turnover trajectory.

This does **not** show that the candidate computes or represents:

- interest;
- desire;
- curiosity;
- boredom;
- utility;
- future value;
- planning;
- awareness;
- conscious attention;
- subjective salience.

It also does not prove that one scalar owner gap is the sole sufficient state variable. The intervention is a 49D slow-state perturbation aligned with one local score-difference direction, and residual fast dynamics remain present.

The strongest defensible conclusion is:

> the post-replay slow geometry is not merely correlated with repeated return; a small preregistered same-state perturbation along its local owner-gap direction causally changes subsequent full-system capture, while a same-L2 score-neutral sham does not.

FOUNDATION §38 remains **OPEN / exploratory**.
