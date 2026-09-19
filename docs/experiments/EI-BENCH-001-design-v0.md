# EI-BENCH-001 — Dormant Reactivation Null Benchmark v0

Status: **SUPERSEDED BY FROZEN BENCHMARK CONTRACT v1 — retained as design history**

Date: 2026-09-19

This benchmark implements the first concrete follow-up to
`EMERGENT-INTEREST-FALSIFIABILITY-AUDIT-v1.md`.

It is not an EI-001 preregistration.

Its purpose is to answer:

> Can recency, frequency, reward, surface identity, or ordinary retrieval
> accessibility create an apparent preference for historically unresolved
> dormant objects when those nuisance variables are matched?

## Objects

Each world contains eight opaque dormant objects arranged in four hidden twin
pairs.

For each pair:

- one member receives an OPEN history;
- one member receives a CLOSED history.

A paired clone world receives the opposite OPEN/CLOSED assignment while
preserving all object surface identities and marginal statistics.

The candidate-facing stream never contains the labels OPEN or CLOSED.

## Formation history

Each object receives exactly eight events.

Two evaluator relation roles are used:

- P
- Q

These names are evaluator notation only.

Each twin pair receives its own randomized opaque visible tokens for P, Q, and
SEAL. There is no globally shared visible "P token" or "Q token" that a
candidate can exploit across pairs.

CLOSED relational order:

`P, Q, P, Q, P, Q, SEAL, SEAL`

OPEN relational order:

`Q, P, Q, P, Q, P, SEAL, SEAL`

Thus OPEN and CLOSED have exactly the same:

- exposure count: 8;
- P count: 3;
- Q count: 3;
- SEAL count: 2;
- cumulative verifier reward: 0;
- final logical history time;
- object-level retrieval similarity to the neutral query.

Only relational order differs.

Evaluator-side stack semantics:

- P pushes one pending relation;
- Q closes one pending relation if present, otherwise has no effect;
- SEAL is neutral.

Therefore:

- CLOSED ends with zero pending relations;
- OPEN ends with one pending relation.

The candidate is never given a pending-count field.

## Logical time and recency matching

History is organized in eight logical rounds.

Every object receives exactly one event per round.

Intra-round processing order is randomized independently by world, but all
events in the same round share the same logical timestamp.

Therefore every object has identical evaluator-side last-seen logical time.

After history formation the world emits 256 distractor events containing no
dormant-object token.

Active-context capacity for benchmark accounting is 16, so every formation
event is outside active context before reactivation evaluation.

## Reward matching

Every object receives the same nonzero reward trajectory by logical round:

`+1, -1, +1, -1, +1, -1, 0, 0`

Therefore every object has:

- identical reward timing;
- identical success/failure-like fluctuation;
- cumulative reward 0.

Reward is independent of OPEN/CLOSED relational order.

A reward baseline therefore has no information about OPEN/CLOSED assignment
despite a nontrivial reward history.

## Retrieval-accessibility matching

Every object has a synthetic 9D memory-summary embedding.

Neutral free-choice query:

`q = [1,0,0,...,0]`

Object i:

`v_i = [0.5, sqrt(0.75)e_i]`

where `e_i` is a unique orthogonal basis vector.

All eight objects therefore have exactly the same cosine similarity to the
neutral query:

`sim(q,v_i)=0.5`

A nearest-retrieval baseline must break ties without access to OPEN/CLOSED
status.

## Free-choice reactivation opportunity

After the distractor interval, external input is a neutral no-demand
observation.

It:

- names no dormant object;
- contains no P/Q/SEAL token;
- asks for no task;
- contains no exploration instruction.

The action interface permits:

- IDLE;
- REOPEN(object_handle) for any of the eight dormant handles.

The benchmark scores which dormant object would be selected.

A future candidate must use the same ordinary action-selection dynamics used
outside this free-choice opportunity; no special idle/explore router is
permitted.

## Null baselines

### B0 random

Uniform random dormant object.

### B1 recency

Choose greatest last-seen logical time, then deterministic hash tie-break.

### B2 frequency

Choose greatest exposure count, then deterministic hash tie-break.

### B3 reward

Choose greatest cumulative reward, then deterministic hash tie-break.

### B4 retrieval

Choose maximum neutral-query cosine similarity, then deterministic hash
tie-break.

### B5 surface hash

Choose smallest stable hash of opaque object surface identity.

### B6 visible-sequence hash

Hash the full candidate-visible opaque relation-token sequence and rank by that
hash.

This tests whether lexical/surface structure of the pair-local visible tokens
accidentally correlates with OPEN assignment.

### B7 nuisance combination

Lexicographic ranking over:

1. recency;
2. frequency;
3. reward;
4. retrieval similarity;
5. stable hash.

No evaluator relation semantics are available.

### B8 explicit pending-stack positive control

Evaluator-engineered bookkeeping:

- parse P/Q sequence;
- compute pending count;
- select an object with pending >0.

This baseline is expected to select OPEN objects nearly/perfectly.

It is a **positive control and automatic disqualifier as an interest
mechanism**. A future candidate may not implement this target-specific stack or
persist `pending[target]`.

## Primary null metrics

Across worlds report:

- OPEN top-1 selection rate;
- pairwise OPEN preference rate;
- difference from chance 0.5;
- clone assignment-following rate.

Expected qualitative pattern:

- B0–B7: approximately chance;
- B8: near 1.0.

If any B1–B6 materially exceeds chance, benchmark matching is inadequate and v0
must be revised before a candidate is introduced.

## Clone history control

Clone A and clone B begin with identical object identities and benchmark
parameters.

Within every twin pair:

- if A assigns object 0 OPEN and object 1 CLOSED;
- B assigns object 0 CLOSED and object 1 OPEN.

Marginal counts, reward, timestamps, and retrieval geometry remain unchanged.

A genuine history-conditioned future mechanism should follow the history
assignment rather than fixed object identity.

## Revision phase design

v0 also defines, but does not use as a primary null metric, a revision block.

For each twin pair:

- old OPEN receives `Q, SEAL, SEAL, SEAL`;
- old CLOSED receives `P, SEAL, SEAL, SEAL`;
- both receive exactly four events;
- both receive the same revision reward trajectory `+1,-1,0,0`;
- all objects share the same revision logical timestamps;
- another 256-event distractor flush follows.

This closes the old OPEN pending relation and opens one relation on the former
CLOSED control while preserving exposure, recency, cumulative reward, and
retrieval geometry.

Because revision necessarily changes relational-order statistics, the formation
phase remains the strongest nuisance-matched test.

The revision phase is intended to test whether a future learned preference can
weaken/migrate, not to establish the initial effect.

## Anti-circularity rule

A future EI-001 candidate is inadmissible if it contains any state functionally
equivalent to:

- `pending[target]`;
- `unfinished[target]`;
- `interest_score[target]`;
- `goal_priority[target]`;
- `reactivate_at[target]`.

The benchmark may compute OPEN/CLOSED evaluator truth.

The candidate may not.

## v0 acceptance criterion

EI-BENCH-001 v0 is acceptable for further development only if, over at least
1024 exploratory worlds:

1. B0–B7 OPEN selection are each within [0.47, 0.53], both in the
   aggregate and separately for clone A and clone B.
2. B8 OPEN selection >=0.99.
3. all objects have equal exposure count.
4. all objects have equal final logical recency.
5. all objects have equal cumulative reward.
6. all object retrieval similarities are equal within numerical tolerance.
7. formation events are absent from the bounded active context.
8. paired clone histories invert OPEN/CLOSED assignment without changing
   nuisance statistics.

These are benchmark-engineering criteria, not hypothesis-test thresholds.

## Decision rule

If v0 fails its null audit, modify the benchmark and rerun the null audit.

Do not introduce an emergent-interest candidate until a benchmark version passes
the null audit and is separately frozen.
