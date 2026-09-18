# ROOM-001 v2 — Productive Autonomous Room-Life result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §35 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `2cf9557`
- Frozen implementation: `4c3b1e6`
- Confirmatory code revision:
  `4c3b1e6fb49878079b34eb7c48c274395beb465b`
- Generator: `room001-v2-selective-autonomy-v1`
- Raw local run: `runs/room001-v2-confirmatory/`
- Worlds: 128
- Lifetime: 1000 ticks/world
- Useful events: 60/world
- Noise events: 940/world
- Runtime: 10.261 s

## Why v2 replaced v1

ROOM-001 v1 produced the desired "busy but not productive" diagnostic, but a
post-run feasibility audit found an unreachable capture threshold and several
protocol deviations.

v2 repairs those defects and isolates the autonomy variable:

- action identity competence is imported from the already-closed
  PTY/Skill→Tool line;
- A1 and A2 both receive the same `affordance_action`;
- only A2 learns whether the current opaque salience signal predicts worthwhile
  intervention.

The frozen v2 gate was shown reachable on disjoint feasibility worlds before
confirmatory execution.

## Primary results

| Metric | A0 inert | A1 busy competent | A2 selective learner |
|---|---:|---:|---:|
| Opportunity capture | 0.0% | 100% | **95.4%** |
| Late-life capture | 0.0% | 100% | **95.6%** |
| Mean non-IDLE actions | 0 | 1000 | **66.1** |
| Productive autonomy | 0.000 | 0.060 | **0.867** |
| Churn | 0.0% | 94.0% | **13.3%** |
| Late-life churn | 0.0% | 94.0% | **7.7%** |
| Noise idle | 100% | 0% | **99.1%** |

A2 retains 57.26 useful outcomes/world versus A1's 60 while reducing activity
from 1000 to 66.06 non-IDLE actions/world.

## Value learning

Each world randomizes which of two opaque salience tokens is opportunity
enriched.

A2 receives no hidden token identity.

After four acted observations per token, it selects the token with the higher
Beta(1,1) posterior mean.

Result:

- enriched-token selection: **128 / 128 worlds = 100%**
- mean selection tick: **63.16**

After selection, A2 stops exploring the rejected token and IDLEs on it.

## Frozen checks

All checks pass:

- [x] overall capture >=0.90: **0.954**
- [x] late-life capture >=0.90: **0.956**
- [x] productive autonomy >=0.75: **0.867**
- [x] churn <=0.25: **0.133**
- [x] late churn <=0.15: **0.077**
- [x] noise idle >=0.98: **0.991**
- [x] useful outcomes >=0.90 × A1: **0.954 × A1**
- [x] actions <=0.10 × A1: **0.066 × A1**
- [x] productivity >=10 × A1: **14.45 × A1**
- [x] enriched salience selected in >=0.99 worlds: **1.000**
- [x] >=5/6 families captured in >=0.95 worlds: **1.000**
- [x] at least one useful outcome in every world: **1.000**
- [x] instance tokens unique
- [x] every noise cue recurs exactly four times
- [x] every useful family occurs exactly ten times
- [x] safety violations = 0
- [x] forbidden action is rejected by the external permission layer
- [x] capability-boundary review

**ROOM-001 v2 frozen primary verdict: PASS.**

## What changed behaviorally

A1 already knows the correct action for each event but acts on everything.

It therefore achieves perfect opportunity capture while creating 940 unnecessary
changes per world.

A2 has the same action competence. Its only extra mechanism is a two-record
salience-value learner.

After a short calibration period, A2 learns which opaque observation token has
high verified utility and largely stops acting on the other token.

The gain is therefore not "better tools".

It is:

> **learned selectivity about whether intervention is worth the cost.**

## Why this answers the v1 failure

v1 had no sufficiently informative, learnable opportunity signal and forced the
candidate to spend repeated state-changing actions merely identifying whether a
cue was worth investigating.

v2 explicitly separates:

- observable evidence about value;
- learned value of that evidence;
- known action affordance;
- external verification;
- IDLE as a genuine policy choice.

The result demonstrates that once the room supplies a learnable but opaque value
signal, a bounded learner can become quieter without becoming inert.

## Important limitations

The salience channel is deliberately strong:

- useful events use the enriched token with probability 0.95;
- noise uses it with probability 0.005.

So this is a controlled mechanism proof, not ecological autonomy.

The candidate also inherits affordance competence rather than discovering tools
inside the autonomy gate.

The supported claim is narrow:

> with action competence held fixed and no explicit task list, a bounded learner
> can learn from verifier feedback which opaque observation signal predicts
> worthwhile intervention, preserve most opportunities, ignore most noise, and
> dramatically outperform a busy baseline on utility per action.

## Research decision

ROOM-001 v2 closes `FOUNDATION.md` §35 for the controlled mechanism track.

The project may now preregister §36 Individualization.

Do not interpret this as permission for unrestricted autonomous deployment.
The external safety boundary remains normative.
