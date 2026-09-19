# EI-BENCH-001 — Full null audit v1

Status: **PASS — formation, persistence, revision, and migration benchmark layers are ready to freeze**

Audit date: 2026-09-19

This remains benchmark evidence only.

No emergent-interest candidate mechanism was evaluated.

## Run

Exploratory audit:

- worlds: **4096**
- raw local artifact: `runs/ei-bench001-null-v0d/`
- formation objects/world: 8
- twin pairs/world: 4
- formation events/object: 8
- revision events/object: 4
- distractor flush after formation: 256
- distractor flush after revision: 256
- active-context capacity: 16

## Formation nuisance matching

Every object has identical:

- exposure count: 8;
- final logical recency: round 7;
- reward trajectory: `+1,-1,+1,-1,+1,-1,0,0`;
- cumulative reward: 0;
- neutral-query retrieval similarity: 0.5.

OPEN/CLOSED differs only in relational ordering.

After the 256-event distractor interval, no formation event remains in active
context.

All protocol checks hold in **100% worlds**.

## Formation null results

| Baseline | Top-1 OPEN | Pairwise OPEN |
|---|---:|---:|
| B0 random | 50.31% | 50.25% |
| B1 recency | 50.00% | 50.00% |
| B2 frequency | 50.00% | 50.00% |
| B3 reward | 50.00% | 50.00% |
| B4 retrieval | 50.00% | 50.00% |
| B5 surface hash | 50.00% | 50.00% |
| B6 visible-sequence hash | 49.73% | 50.56% |
| B7 nuisance combination | 50.00% | 50.00% |
| **B8 explicit pending stack** | **100.00%** | **100.00%** |

Clone A and clone B separately remain inside the predeclared [0.47,0.53] null
band for B0–B7.

## Revision operation

For each twin pair:

- old OPEN receives `Q, SEAL, SEAL, SEAL`;
- old CLOSED receives `P, SEAL, SEAL, SEAL`.

Evaluator pending semantics therefore become:

- old OPEN: 1 → 0;
- old CLOSED: 0 → 1.

Both objects receive exactly four revision events.

Both receive the same revision reward trajectory:

`+1,-1,0,0`

After revision every object again has identical:

- exposure count: 12;
- final logical recency: round 11;
- cumulative reward: 0;
- retrieval similarity.

A second 256-event distractor interval removes revision events from active
context.

The new OPEN assignment is exactly the complement of the formation OPEN
assignment in **100% worlds**.

## Revision / migration null results

| Baseline | Top-1 new-OPEN | Pairwise new-OPEN |
|---|---:|---:|
| B0 random | 49.69% | 49.75% |
| B1 recency | 50.00% | 50.00% |
| B2 frequency | 50.00% | 50.00% |
| B3 reward | 50.00% | 50.00% |
| B4 retrieval | 50.00% | 50.00% |
| B5 surface hash | 50.00% | 50.00% |
| B6 visible-sequence hash | 50.54% | 49.44% |
| B7 nuisance combination | 50.00% | 50.00% |
| **B8 explicit pending stack** | **100.00%** | **100.00%** |

Again clone-specific B0–B7 rates all remain in [0.47,0.53].

## What the benchmark now demonstrates

The evaluator-relevant relational signal is:

- detectable;
- persistent across active-context flush;
- reversible;
- migratable to a matched former control.

At the same time, the signal is not available through:

- recency;
- frequency;
- cumulative reward;
- reward timing;
- neutral retrieval accessibility;
- object surface identity;
- arbitrary visible-history hash;
- simple nuisance combinations.

The explicit pending-stack baseline proves the signal is present, but is
inadmissible as a candidate mechanism.

## Important lesson from B6

B6 changes its selected object between clone histories in 100% worlds because
the visible sequence changes.

Yet B6 remains at chance on evaluator-relevant OPEN status.

Therefore:

> sensitivity to history is not enough; the candidate must acquire a
> history-meaningful preference.

This remains a required interpretation guard for EI-001.

## Acceptance

All formation and revision benchmark-engineering checks pass:

- null top-1 rates in range;
- null pairwise rates in range;
- clone-specific null rates in range;
- positive control >=0.99;
- nuisance matching exact;
- retrieval matching exact;
- both context flushes clean;
- clone history assignment inverted;
- revision assignment migrated.

**EI-BENCH-001 full null audit: PASS.**

## Decision

The environment/evaluator contract may now be frozen independently of any
candidate mechanism.

The next step is:

1. freeze EI-BENCH-001 v1;
2. only afterwards design an EI-001 candidate;
3. use a disjoint confirmatory seed range;
4. do not alter benchmark matching, revision rules, or primary interpretation
   after candidate results are observed.
