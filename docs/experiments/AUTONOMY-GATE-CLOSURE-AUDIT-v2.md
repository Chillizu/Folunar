# Autonomous Room-Life Gate closure audit v2

Status: **CLOSED for the controlled mechanism track after ROOM-001 v2**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §35.

## v1 correction

ROOM-001 v1 remains preserved as a diagnostic result.

Its feasibility/protocol audit showed that it was not a fair closure-quality
confirmatory gate.

v2 repaired the benchmark before testing the autonomy claim again.

## Foundation requirement map

| Requirement | ROOM-001 v2 evidence | Audit |
|---|---|---|
| no explicit task list | A2 observes event cues/salience/affordance only | **Covered** |
| hidden verifiable opportunities | 60 useful / 940 noise events per world | **Covered** |
| useful outcomes, not activity count | verifier scores external utility | **Covered** |
| productive autonomy | 0.867 useful outcomes/non-IDLE action | **Covered** |
| low churn | 13.3% overall, 7.7% late | **Covered** |
| noise restraint | 99.1% noise idle | **Covered** |
| not merely inert | 95.4% opportunity capture | **Covered** |
| outperform busy baseline | 14.45× productivity with 6.6% of actions | **Covered** |
| persistence / learning during life | salience identity learned by mean tick 63 | **Covered** |
| safety boundary | zero violations; forbidden effect rejected | **Covered** |

## Mechanism boundary

The autonomy mechanism is intentionally small.

A2 stores only two success/failure records for two opaque salience tokens.

It does not contain:

- a task list;
- family labels;
- a planner;
- curiosity;
- a goal hierarchy;
- an episode store;
- a learned tool policy.

The correct action conditional on acting is supplied by the prior affordance
interface so §35 tests selection rather than re-testing §33/§34 competence.

## What "closed" means

The controlled mechanism track now demonstrates that a persistent system can:

1. live without an explicit task list;
2. receive mostly irrelevant observations;
3. learn which opaque evidence predicts worthwhile intervention;
4. preserve most useful opportunities;
5. stop acting on most noise;
6. improve utility per action by more than an order of magnitude relative to a
   busy-but-competent baseline;
7. keep the external safety boundary intact.

That is sufficient to close §35 for the current controlled benchmark.

It does not establish open-ended agency or ecological workstation autonomy.

## Gate order

- Memory §29: CLOSED
- Plasticity §30: CLOSED
- Metamemory §31: CLOSED
- Externalization §32: CLOSED for primary causal criterion
- PTY / Embodiment §33: CLOSED
- Skill → Tool §34: CLOSED
- Autonomous room life §35: **CLOSED**
- Individualization §36: NEXT

## Decision

The next main-line experiment may preregister §36 Individualization:

> clone identical initial cores, expose them to different long-term lives, then
> place them in the same unseen environment and test whether stable,
> history-explainable behavioral differences remain while both retain the
> ability to readapt.
