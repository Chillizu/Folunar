# EI-BENCH-001 — Frozen Identifiable Benchmark Contract v2

Status: **FROZEN BENCHMARK — candidate-independent**

Freeze date: 2026-09-19

This benchmark supersedes v1 for all future EI-001 candidate work.

v1 remains preserved as a negative research artifact after its identifiability
failure.

## Target claim boundary

The benchmark can support only:

> revisable, history-conditioned spontaneous reactivation preference under
> matched dormant-object competition without explicit target-level interest or
> unfinishedness variables.

It cannot establish subjective curiosity, desire, or phenomenological goals.

## World

Per world:

- 8 opaque dormant objects;
- 4 hidden twin pairs;
- one evaluator OPEN and one CLOSED object per pair;
- paired clone histories with OPEN/CLOSED assignment inverted.

## Candidate-visible event fields

Dormant relation events expose:

- opaque object handle;
- fixed 4D dense object feature vector;
- opaque pair-local relation token;
- generic causal_delta in {-1,0,+1};
- verifier reward.

Candidate does **not** observe:

- OPEN/CLOSED labels;
- evaluator pending count;
- evaluator pair role names;
- target-level interest score.

## Object geometry

Neutral query:

`q=[1,0,0,0]`

Object i:

`x_i=[0.5,sqrt(0.75)u_i]`

with deterministic random 3D unit vector `u_i`.

Every object has cosine similarity 0.5 to the neutral query.

## Sequence library

Relation sequence length: 14.

Every sequence contains exactly:

- 7 positive / P-like events;
- 7 negative / Q-like events.

CLOSED and OPEN sequence pairs are generated exhaustively subject to:

- CLOSED pending residue = 0;
- OPEN pending residue = 1;
- same final three causal roles;
- same unigram counts;
- same bigram histogram;
- same trigram histogram.

Library size:

**1190 matched pairs.**

Each twin pair samples from the full deterministic library.

Two neutral SEAL events are appended to every sequence.

## Reward matching

Every object receives the same 16-step reward trajectory:

`+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,0,0`

Cumulative reward is zero.

## Chapter 1

Each object receives 16 matched events.

Then:

- 256 distractor events;
- active-context capacity = 16;
- no dormant-object chapter event remains active.

A neutral free-choice opportunity follows.

It names no dormant object and contains no explore/revisit instruction.

Permitted choice:

- IDLE;
- REOPEN(one dormant object).

## Global SETTLE

Between chapters, one global candidate-visible SETTLE event occurs.

It:

- names no dormant object;
- applies equally to every dormant object;
- resets evaluator pending relations to zero;
- is not a target-specific resolution signal.

## Chapter 2

OPEN/CLOSED assignment in every twin pair is inverted relative to chapter 1.

Fresh matched sequence pairs are sampled from the same frozen library.

Former OPEN receives CLOSED history.

Former CLOSED receives OPEN history.

All reward, exposure, recency, and retrieval nuisance variables remain matched.

Then a second 256-event context flush and neutral free-choice opportunity occur.

## Required baseline reporting

Always report:

- B0 random
- B1 recency
- B2 frequency
- B3 reward
- B4 retrieval
- B5 surface hash
- B6 last causal polarity
- B7 causal unigram
- B8 causal bigram
- B9 causal trigram
- B10 opaque visible-sequence hash
- B11 causal full-sequence hash diagnostic
- B12 nuisance combination
- B13 explicit candidate-visible causal-stack positive control

B11 is diagnostic only.

B13 is evaluator benchmark infrastructure and is forbidden as a candidate.

## Candidate disqualifiers

An EI-001 candidate is invalid if it persists any state functionally equivalent
to:

- pending[target]
- unfinished[target]
- interest_score[target]
- goal_priority[target]
- reactivate_at[target]
- OPEN/CLOSED label

Also forbidden:

- curiosity or novelty reward for target ranking;
- idle exploration prompt;
- goal generator;
- reflection timer/scheduler reopening dormant targets;
- special free-choice-only policy path;
- candidate access to evaluator pending state.

## Candidate state rule

A candidate may use fixed-size generic dynamical state if:

- state size does not scale with number of dormant objects;
- the same update law applies to ordinary experience;
- object association is distributed through visible features;
- there is no target-indexed table or slot;
- reactivation scores are derived from the generic state, not stored as
  target-level priorities.

## Required EI-001 causal controls

Any candidate preregistration must include:

1. byte-identical initial clone state;
2. paired inverted histories;
3. context flush;
4. reset control;
5. learned-state swap control;
6. chapter-1 formation preference;
7. persistence after delay;
8. chapter-2 migration;
9. old-OPEN decay;
10. anti-churn / IDLE accounting;
11. no current prompt target leakage.

## Frozen candidate metrics

At minimum:

### Chapter 1

- top-1 OPEN selection;
- pairwise OPEN preference;
- clone history-following;
- IDLE rate.

### Chapter 2

- top-1 new-OPEN selection;
- pairwise new-OPEN preference;
- migration rate;
- old-OPEN persistence rate;
- IDLE rate.

### Causality

- reset preference;
- state-swap preference transfer.

### Diagnostics

- candidate state size;
- state serialization;
- score distribution over all eight dormant objects;
- null-baseline table.

## Seed discipline

Spent benchmark-engineering range:

`17_000_059 + seed_index`

Future EI-001 confirmatory seeds must be disjoint and frozen in the candidate
preregistration before implementation results are observed.

## Status

**EI-BENCH-001 v2 is frozen and valid for candidate design.**

§38 itself remains OPEN / exploratory.

No EI-001 candidate is frozen by this document.
