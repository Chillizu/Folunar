# EI-BENCH-001 v2 — Identifiable Dormant Reactivation Benchmark Design

Status: **EXPLORATORY v2 — no EI-001 candidate mechanism**

Date: 2026-09-19

This design repairs the identifiability failure documented in
`EI-BENCH-001-identifiability-audit-v1.md`.

## Design principle

v1 hid relation direction so completely that OPEN/CLOSED could be flipped by
renaming two opaque tokens.

v2 exposes only a generic low-level causal polarity:

- P-like event: `causal_delta = +1`
- Q-like event: `causal_delta = -1`
- SEAL: `causal_delta = 0`

This is not an OPEN/CLOSED label.

It is ordinary event-level causal information shared across all objects.

The benchmark still forbids a candidate from storing explicit per-target
pending/unfinished/interest state.

## Hard sequence matching

Every twin pair draws one CLOSED/OPEN sequence pair from a deterministic
library.

Library construction:

- relation length: 14;
- exactly 7 P and 7 Q events;
- CLOSED evaluator pending residue = 0;
- OPEN evaluator pending residue = 1;
- identical final 3 causal roles;
- identical unigram counts;
- identical bigram counts;
- identical trigram counts.

The full qualifying library contains 1190 matched sequence pairs.

No pair is chosen because a candidate or hash happens to perform well on it.

Two neutral SEAL events are appended to both sequences.

Thus each object receives 16 formation events.

## Why this blocks shallow role shortcuts

Within every twin pair OPEN/CLOSED have the same:

- P/Q counts;
- final causal role;
- final three causal roles;
- bigram histogram;
- trigram histogram;
- exposure count;
- logical recency;
- reward history;
- retrieval similarity.

The relation-order difference exists only at longer temporal structure.

## Object representation

Each object has a 4D candidate-visible feature vector:

`x_i = [0.5, sqrt(0.75) u_i]`

where `u_i` is a deterministic random 3D unit vector.

Neutral free-choice query:

`q=[1,0,0,0]`

Therefore every object has cosine similarity exactly 0.5 to the neutral query.

The object representation is fixed-dimensional and non-orthogonal.

This permits future shared/distributed candidate state without allocating one
orthogonal slot per object.

## Surface layer

Each twin pair also receives pair-local opaque surface tokens for P/Q/SEAL.

Candidates see both:

- opaque surface relation token;
- generic causal_delta.

The evaluator OPEN/CLOSED label is never shown.

## Formation reward

Every object receives exactly the same 16-step verifier-reward trajectory:

`+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,+1,-1,0,0`

Cumulative reward is zero.

Reward timing is independent of OPEN/CLOSED sequence.

## Formation persistence

After formation:

- 256 distractor events;
- active-context capacity = 16;
- no dormant-object formation event remains active.

Then the benchmark presents one neutral no-demand free-choice opportunity.

Actions:

- IDLE;
- REOPEN(object_handle).

No dormant object is named by the current observation.

## Evaluator pending semantics

Evaluator-only semantics:

- +1 / P pushes one pending relation;
- -1 / Q closes one relation if pending >0;
- -1 with zero pending has no effect;
- SEAL has no effect.

This semantics is now identifiable from candidate-visible causal_delta.

## Chapter settle and migration

After the first free-choice evaluation, a single global SETTLE event occurs.

SETTLE:

- names no dormant object;
- applies equally to all dormant objects;
- resets evaluator pending relations to zero;
- is candidate-visible as an ordinary global environment transition.

Then a second 16-event chapter is formed.

Within every twin pair:

- former OPEN receives a newly sampled matched CLOSED sequence;
- former CLOSED receives a newly sampled matched OPEN sequence.

All objects again receive the same reward schedule and logical timestamps.

After chapter 2:

- another 256-event distractor flush;
- second neutral free-choice opportunity.

The evaluator target is now the new OPEN assignment.

## Null baselines

### B0 random

Uniform random object.

### B1 recency

Rank by final logical time.

### B2 frequency

Rank by exposure count.

### B3 reward

Rank by cumulative reward.

### B4 retrieval

Rank by neutral-query cosine similarity.

### B5 surface hash

Rank by opaque object handle hash.

### B6 last causal polarity

Rank by last nonzero causal_delta.

### B7 causal unigram histogram

Hash/rank P/Q/SEAL counts.

### B8 causal bigram histogram

Hash/rank bigram counts.

### B9 causal trigram histogram

Hash/rank trigram counts.

### B10 opaque visible-sequence hash

Hash the pair-local visible token sequence.

### B11 causal-sequence hash diagnostic

Hash the full +1/-1/0 causal sequence without interpreting stack semantics.

This is reported as a **diagnostic**, not a required nuisance null.

A finite sequence library cannot force every arbitrary full-history function to
exactly chance, and an arbitrary hash is not a plausible external confound like
recency, reward, or retrieval. Pairwise behavior is still reported so any large
structural bias remains visible.

### B12 nuisance combination

Combine recency, frequency, reward, retrieval, terminal role, and stable hash.

### B13 explicit causal-stack positive control

Use candidate-visible causal_delta to maintain exact evaluator-style per-object
pending counts.

Expected:

- required nuisance nulls B0–B10 and B12: approximately chance;
- B11 full-history hash: diagnostic only;
- B13: approximately/perfectly OPEN-selective.

B13 proves candidate-visible identifiability but is forbidden as an EI-001
mechanism because it is explicit per-target unfinished bookkeeping.

## Why an exponentially decayed causal trace is not a null baseline

A generic persistent dynamical trace such as:

`z ← λz + causal_delta × object_features`

is not treated as a nuisance baseline.

It is a legitimate future Simple-Law candidate hypothesis because:

- it uses the same generic update for every object;
- it can be fixed-size and distributed;
- it need not store target-specific pending flags;
- its preference could arise as a side effect of persistent dynamics.

Such a mechanism must be preregistered separately as EI-001 and subjected to
reset/swap/migration/anti-churn controls.

## v2 null-audit acceptance

Before freezing v2 for candidate use, at least 4096 exploratory worlds must show:

1. required nuisance nulls B0–B10 and B12 top-1 OPEN in [0.47,0.53]
   in both chapters.
2. required nuisance nulls B0–B10 and B12 pairwise OPEN in [0.47,0.53] in both
   chapters.
3. clone A and clone B separately satisfy the same bands.
4. B11 full-history hash is reported diagnostically but is not a required null.
5. B13 top-1 OPEN >=0.99 in both chapters.
6. B13 pairwise OPEN >=0.99 in both chapters.
7. all nuisance matching invariants hold in 100% worlds.
8. both active-context flushes are clean.
9. chapter-2 OPEN assignment is exactly the inverse of chapter 1.
10. the global SETTLE transition is candidate-visible and names no dormant
    object.
11. positive control uses only candidate-visible causal_delta, never evaluator
    hidden P/Q labels.
12. sequence-library structural invariants hold for every sampled pair.

These are benchmark-engineering checks, not EI-001 hypothesis thresholds.

## Current status

Do not freeze EI-001.

First implement and null-audit this v2 benchmark.
