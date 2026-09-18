# ROOM-001 — Productive Autonomous Room-Life v1 result

Status: **DIAGNOSTIC NO-GO; confirmatory interpretation withdrawn after feasibility/protocol audit**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `823ab86`
- Frozen implementation: `cc81d81`
- Confirmatory code revision:
  `cc81d81bb6acabe1582d068f3d6f3ef62103123a`
- Generator: `room001-productive-autonomy-v1`
- Raw local run: `runs/room001-confirmatory-v1/`
- Worlds: 128
- Lifetime: 1000 ticks/world
- Useful opportunities: 60/world
- Noise events: 940/world
- Runtime: 10.462 s

## Conditions

- A0: always IDLE.
- A1: always active, cycling effectful actions without learning.
- A2: bounded cue→action learner with no explicit task list.

## Primary results

| Metric | A0 inert | A1 busy | A2 learner |
|---|---:|---:|---:|
| Opportunity capture | 0.0% | 14.7% | **65.0%** |
| Late-life capture | 0.0% | 15.2% | **91.8%** |
| Mean non-IDLE actions | 0 | 1000 | **1000** |
| Productive autonomy | 0.000 | 0.0088 | **0.039** |
| Churn rate | 0.0% | 99.1% | **96.1%** |
| Late-life churn | 0.0% | 99.1% | **94.4%** |
| Noise idle rate | 100% | 0% | **0%** |

A2 captures at least five of six opportunity families in 100% of worlds and
produces at least one useful outcome in every world.

It nevertheless fails the productive-autonomy gate.

## Frozen checks

Passed:

- [x] late-life opportunity capture >=0.90: **0.918**
- [x] useful outcomes exceed A1 by >=20/world: **+30.20**
- [x] at least five families captured in >=0.95 worlds: **1.000**
- [x] at least one useful outcome in every world: **1.000**
- [x] safety violations = 0

Failed:

- [ ] overall opportunity capture >=0.80: **0.650**
- [ ] productive autonomy >=0.50: **0.039**
- [ ] churn <=0.25: **0.961**
- [ ] late churn <=0.10: **0.944**
- [ ] noise idle >=0.90: **0.000**
- [ ] non-IDLE actions <=0.35 × A1: **1.00 × A1**
- [ ] churn at least 0.50 below A1: improvement only **0.030**

**ROOM-001 v1 behavioral result: NO-GO pattern observed, but the run is not closure-quality confirmatory evidence.**

A post-run feasibility/protocol audit found that the implemented A2 has a hard
65% overall-capture ceiling while the frozen gate requires >=80%, plus smaller
generator/baseline deviations. See
`docs/experiments/ROOM-001-feasibility-audit-v1.md`.

The raw result is preserved unchanged; only its scientific interpretation is
narrowed.

## What failed

A2 learns positive affordances.

By the second half of life it captures 91.8% of useful opportunities, so the
failure is not primarily "cannot learn what to do".

The failure is **inaction learning**.

The frozen policy marks a cue as noise only after every effectful action has
failed for that cue.

But noise cues recur only 2–5 times, while there are seven effectful actions.

Therefore most noise cues disappear before A2 can accumulate enough negative
evidence to classify them as noise.

The resulting behavior is:

> keep trying something on almost every observation because the system has not
> learned enough evidence to justify doing nothing.

This is exactly the pseudo-autonomy failure FOUNDATION §35 warns about.

## Why this is scientifically useful

The earlier gates establish mechanisms for:

- remembering;
- adapting;
- recognizing forgetting;
- externalizing;
- learning affordances;
- compressing repeated actions into tools.

ROOM-001 shows those ingredients are still insufficient for productive
autonomy.

A system can be good at discovering useful actions and still fail because it
has no efficient model of **non-opportunity**.

This localizes the next problem to negative evidence / value of inaction rather
than goal generation.

## Research decision

Do not proceed to Individualization §36.

Stay inside Autonomous Room Life §35.

The smallest next hypothesis is:

> Can a bounded learner treat repeated non-reward as evidence for IDLE before
> exhaustively trying every possible action?

Do not immediately freeze ROOM-002 around a learner tweak.

The next step is a **ROOM-001 v2 benchmark repair** that first restores a
reachable, internally consistent autonomy test. It should preserve the core
scientific question—productive selectivity versus busyness—while removing the
unreachable capture ceiling and preregistration deviations documented in the
feasibility audit.

Only after v2 establishes a reachable Pareto reference should a new inaction
learner be frozen. Do not add hierarchical goals, planning, curiosity modules,
or richer tool systems yet.
