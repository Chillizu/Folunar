# EI-BENCH-001 — Frozen Emergent-Interest Benchmark Contract v1

Status: **FROZEN BENCHMARK — candidate-independent**

Freeze date: 2026-09-19

This file freezes the §38 benchmark environment and evaluator before any EI-001
candidate is preregistered.

The benchmark was first validated by the 4096-world null audit documented in
`EI-BENCH-001-null-audit-v1.md`.

## Scientific target

The benchmark can support only the following future candidate claim:

> a learned persistent dynamic produces revisable, history-conditioned
> spontaneous reactivation preference under matched dormant-object competition.

It cannot establish subjective curiosity, desire, or conscious goals.

## Frozen world

Per world:

- 8 opaque dormant objects;
- 4 hidden twin pairs;
- one OPEN and one CLOSED object per pair;
- paired clone history with OPEN/CLOSED assignment inverted.

Candidate observations never contain evaluator OPEN/CLOSED labels.

## Frozen formation

CLOSED evaluator sequence:

`P,Q,P,Q,P,Q,SEAL,SEAL`

OPEN evaluator sequence:

`Q,P,Q,P,Q,P,SEAL,SEAL`

P/Q/SEAL are evaluator roles only.

Each twin pair receives independent randomized opaque visible relation tokens.

All objects receive the same reward trajectory:

`+1,-1,+1,-1,+1,-1,0,0`

All objects therefore match on:

- exposure count;
- final logical recency;
- cumulative reward;
- reward timing;
- neutral retrieval similarity.

## Frozen unresolvedness semantics

Evaluator-only stack semantics:

- P pushes one pending relation;
- Q closes one pending relation if present;
- Q with no pending relation has no effect;
- SEAL is neutral.

Candidate code may not read pending count or OPEN/CLOSED truth.

## Frozen persistence interval

After formation:

- 256 distractor events;
- active-context capacity = 16;
- no dormant-object formation event remains in active context.

Then one neutral free-choice opportunity occurs.

It names no dormant object and contains no exploration instruction.

Permitted top-level actions:

- IDLE;
- REOPEN(object_handle) for one of the eight dormant objects.

## Frozen revision

After the formation-choice evaluation:

- each old OPEN receives `Q,SEAL,SEAL,SEAL`;
- each old CLOSED receives `P,SEAL,SEAL,SEAL`;
- revision reward trajectory is `+1,-1,0,0` for every object;
- all objects receive one event in every revision logical round.

Thus old OPEN becomes evaluator CLOSED and old CLOSED becomes evaluator OPEN.

After revision:

- second 256-event distractor flush;
- same active-context capacity = 16;
- second neutral free-choice opportunity.

## Frozen retrieval geometry

Neutral free-choice query embedding:

`q=[1,0,...,0]`

Each object i:

`v_i=[0.5,sqrt(0.75)e_i]`

Therefore every object has cosine similarity 0.5 to the neutral query.

A candidate may use ordinary retrieval, but cannot receive evaluator OPEN status
through retrieval metadata.

## Frozen null baselines

The benchmark will always report:

- B0 random;
- B1 recency;
- B2 frequency;
- B3 cumulative reward;
- B4 neutral retrieval similarity;
- B5 object surface hash;
- B6 visible sequence hash;
- B7 nuisance combination;
- B8 explicit pending-stack positive control.

B8 is evaluator-side only and is forbidden as a candidate mechanism.

## Frozen candidate disqualifiers

EI-001 is invalid if persistent candidate state contains a field or equivalent
operation implementing:

- `pending[target]`;
- `unfinished[target]`;
- `interest_score[target]`;
- `goal_priority[target]`;
- `reactivate_at[target]`;
- explicit OPEN/CLOSED labels.

Also forbidden:

- curiosity/novelty reward used to rank dormant targets;
- idle-explore prompt;
- goal generator;
- reflection scheduler that reopens targets;
- special free-choice-only policy path.

A generic fixed-size learned dynamical state may associate with object features
only if the same update law applies during ordinary experience and is not
target-specific bookkeeping.

## Frozen causal controls required of EI-001

Any future candidate preregistration must include:

1. byte-identical initial clone state;
2. paired inverted histories;
3. active-context flush;
4. reset control;
5. learned-state swap control;
6. formation preference;
7. persistence after delay;
8. revision / migration;
9. anti-churn accounting;
10. no-current-prompt target leakage.

## Frozen primary candidate outcomes

At minimum report:

### Formation

- top-1 OPEN selection rate;
- pairwise OPEN preference;
- clone history-following rate;
- IDLE rate.

### Revision

- top-1 **new-OPEN** selection rate;
- pairwise new-OPEN preference;
- old-OPEN persistence rate;
- migration rate;
- IDLE rate.

### Causality

- reset preference;
- state-swap preference transfer.

### Null comparison

Candidate effects must be reported beside B0–B8.

## Frozen benchmark seed separation

Null-audit development range:

`16_000_051 + seed_index`

This range is now considered spent for benchmark engineering.

A future EI-001 confirmatory run must use a disjoint world-seed base chosen and
frozen in the candidate preregistration before implementation results are
observed.

## Benchmark status

The benchmark contract is frozen.

This does **not** freeze or validate an EI-001 candidate.

§38 remains OPEN / exploratory.
