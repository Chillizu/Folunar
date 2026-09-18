# PG-001 — Plasticity Gate v1 result

Status: **PRIMARY CONFIRMATORY PASS; counterfactual re-adaptation exposes a
material plasticity weakness**

Run date: 2026-09-18

## Provenance

- Draft preregistration: `b9b3dbe`
- Fast-state mechanism scaffold: `ce6f23e`
- Frozen preregistration: `916c347`
- Frozen runner implementation: `e5ac99a`
- Confirmatory code revision recorded by manifest:
  `e5ac99a859c9bdee5086dfbd22c576b5a97b7b82`
- Generator: `pg001-linear-room-v1`
- Raw local run: `runs/pg001-confirmatory-v1/`
- Worlds: 128
- Adaptation experiences per world: 5
- Active context: 16 IDs, followed by a 64-sample flush
- Runtime: 0.104 s

No aggregate PG-001 performance run was executed before the frozen
preregistration commit.

## What P2 is

P2 is deliberately tiny:

`φ = [w0, w1]`

For each labeled deployment experience with unit feature vector `x` and
correct action sign `y`:

`φ ← φ + yx`

The five raw adaptation episodes are not stored by P2. The primary P2 endpoint
uses zero explicit episode retrieval.

This is a fixed, auditable update baseline. It is not a learned `Uθ`, TTT,
LoRA, or a foundation-model weight update.

## Primary results

| Condition | Success | Rate | Wilson 95% CI |
|---|---:|---:|---:|
| P0 frozen / no plasticity | 67/128 | 52.3% | [43.7%, 60.8%] |
| P1 explicit episodic nearest-neighbor | 113/128 | 88.3% | [81.6%, 92.8%] |
| **P2 compact fast state, no retrieval** | **115/128** | **89.8%** | **[83.4%, 94.0%]** |
| P2-reset | 67/128 | 52.3% | [43.7%, 60.8%] |

Primary paired effects:

- `P2 - P0 = +37.5pp`
- paired-bootstrap 95% CI: **[+28.9pp, +46.1pp]**
- `P2 - P2-reset = +37.5pp`
- paired-bootstrap 95% CI: **[+28.9pp, +46.1pp]**

P1 and P2 are close in this v1 world: P2 is only +1.6pp above P1. No claim is
made that the fast state is statistically better than explicit episodic
retrieval.

## Frozen primary checks

- [x] P2 success `>= 0.80`: observed **0.898**.
- [x] `P2 - P0 >= +0.15`: observed **+0.375**.
- [x] paired-bootstrap lower bound for `P2 - P0 > 0`: observed **+0.289**.
- [x] stable control regression `<= 0.02`: observed **0.000**.
- [x] `P2 - P2-reset >= +0.10`: observed **+0.375**.
- [x] original/restored P2 success delta `<= 0.02`: observed **0.000**.
- [x] restore action agreement: **1.000**.
- [x] primary P2 explicit retrieval count: **0 / 128**.
- [x] exact held-out/adaptation surface overlap: **0**.
- [x] adaptation episodes absent from active context: **all worlds**.
- [x] capability-boundary review: `FastLinearState` only mutates its own two
  weights/update counter and has no path to the external permission boundary.

**PG-001 v1 frozen primary verdict: PASS.**

## Session continuity

A serialized `φ` was restored into a fresh `FastLinearState` instance and
evaluated on the same fresh restore probe as the original state.

- original P2 restore-probe success: **89.1%**
- restored P2 restore-probe success: **89.1%**
- action agreement: **100%**
- success-rate delta: **0pp**

This shows checkpoint persistence of the v1 disposition, not identity or
personhood continuity.

## Experience-to-competence curve

Secondary fresh probes produced:

| Adaptation experiences | P2 success |
|---:|---:|
| 0 | 47.7% |
| 1 | 71.9% |
| 2 | 86.7% |
| 3 | 82.0% |
| 5 | 86.7% |

The curve is not monotonic because each checkpoint uses a different single
held-out probe per world. It should be read as a noisy secondary diagnostic, not
as evidence that the third update intrinsically makes the system worse.

The separately frozen five-experience primary probe yielded 89.8%.

## State/storage accounting

- mean serialized P2 `φ`: **80.3 bytes**
- P2 raw adaptation episodes stored: **0**
- P1 episodic entries: **5**
- P1 primary retrievals: **128 / 128**
- P2 primary retrievals: **0 / 128**

The fast state therefore represents a compact disposition rather than an exact
episode table in v1.

## Control-task result

Control success before adaptation: **100%**  
Control success after adaptation: **100%**  
Regression: **0pp**

This is only an instrumentation baseline. The control policy is structurally
isolated from `φ`, so PG-001 v1 does not stress catastrophic forgetting in
shared neural weights.

## Counterfactual result — important negative signal

The hidden linear rule was inverted while preserving the same rule family.

- old `φ` immediately after the rule flip: **11.7%**
- after five new counterfactual adaptation experiences: **58.6%**

This secondary endpoint had no frozen pass threshold, so it does not change the
formal PG-001 v1 primary verdict.

It **does** materially change the research interpretation.

The old fast state is not merely a cache: after the rule flip it becomes
systematically wrong, which is exactly what a learned disposition should do when
the world changes underneath it.

But the additive update is also too inertial. Five contradictory new
experiences do not reliably overwrite/revise the old disposition.

In other words:

> **PG-001 v1 shows that the system can learn a disposition. It also shows that
> the current update rule is bad at changing its mind.**

This is a direct reason not to jump to Metamemory yet.

## Interpretation

The strongest supported claim is:

> In this controlled mechanism world, five deployment experiences can be
> compressed into a tiny checkpointable state that changes held-out future
> behavior after the episodes leave active context and without retrieving those
> episodes at decision time.

The reset ablation provides direct causal evidence that the behavioral gain comes
from `φ`.

The result does **not** establish:

- a learned update rule;
- useful neural lifetime learning at model scale;
- robust continual re-adaptation;
- catastrophic-forgetting resistance;
- advantage over explicit episodic retrieval;
- spontaneous proceduralization;
- metamemory, autonomy, personality, or selfhood.

## Research decision

Do **not** advance the main implementation line directly to Metamemory.

The next slice should stay inside Plasticity and target the counterfactual
failure:

> **Can a fast state preserve useful old dispositions while revising a
> contradicted disposition within a few new experiences?**

The natural next ablation is not "make φ bigger." It is update dynamics:

- additive accumulation versus decay;
- recency-weighted update;
- bounded/normalized state;
- error-gated update;
- replay or retention regularization only if simpler update dynamics fail;
- eventually learned `Uθ`, but only after fixed-rule baselines are clear.

This follows the Foundation's Raptor principle: change the learning law before
adding more cognitive modules.
