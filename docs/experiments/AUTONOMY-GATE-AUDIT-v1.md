# Autonomous Room-Life Gate audit v1

Status: **OPEN — ROOM-001 shows the target failure mode, but v1 is not a valid closure-quality confirmatory gate**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §35.

## What ROOM-001 established

A taskless bounded learner can discover useful recurring affordances:

- overall useful capture: 65.0%;
- late-life useful capture: 91.8%;
- >=5/6 opportunity families captured in every world;
- useful outcome in every world;
- zero safety violations.

So the candidate is not inert.

## What ROOM-001 failed

It does not become productively selective:

- 1000/1000 ticks remain non-IDLE;
- noise idle rate = 0%;
- churn = 96.1%;
- late churn = 94.4%;
- useful outcomes per action = 0.039.

This is not meaningfully autonomous under the Foundation definition because
useful outcomes remain buried inside near-constant unnecessary activity.

## Localized blocker

The current blocker is **learning the value of inaction**.

ROOM-001 requires exhaustive failure of all effectful actions before marking a
cue as noise. Noise cues recur only 2–5 times, so this criterion is usually
unreachable.

The next experiment should therefore test a smaller negative-evidence rule
before adding richer cognition.

## Gate status

- Memory §29: CLOSED
- Plasticity §30: CLOSED
- Metamemory §31: CLOSED
- Externalization §32: CLOSED for primary causal criterion
- PTY / Embodiment §33: CLOSED
- Skill → Tool §34: CLOSED
- **Autonomous room life §35: OPEN / NO-GO**

## Feasibility correction

A post-run audit found that implemented A2 cannot exceed 65% overall capture,
while the frozen gate requires 80%. The audit also found rare one-occurrence
noise cues, a seven-action rather than six-action A1 cycle, and an unexercised
permission boundary.

See `docs/experiments/ROOM-001-feasibility-audit-v1.md`.

ROOM-001 therefore remains valuable as a diagnostic of the "busy but not
productive" failure mode, but it is not a fair confirmatory falsification of a
reachable autonomy hypothesis.

## Decision

Do not move to Individualization §36.

Repair the benchmark as ROOM-001 v2 before freezing a new inaction learner.
