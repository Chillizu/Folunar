# EI-BENCH-001 v2 — Null + Identifiability Audit

Status: **PASS — benchmark is ready to freeze for candidate use**

Audit date: 2026-09-19

No EI-001 candidate mechanism is evaluated in this document.

## Audit run

- exploratory worlds: **4096**
- raw local artifact: `runs/ei-bench001-v2-null-final/`
- sequence library: **1190 matched OPEN/CLOSED pairs**
- objects/world: 8
- twin pairs/world: 4
- chapter relation length: 14
- appended neutral seals: 2
- distractor flush per chapter: 256
- active-context capacity: 16

## Identifiability repair

Unlike v1, v2 exposes a generic low-level candidate-visible causal polarity:

- +1: relation-opening effect
- -1: relation-closing effect
- 0: neutral SEAL

OPEN/CLOSED labels remain hidden.

The positive control uses only this candidate-visible causal_delta.

It does not read evaluator P/Q role names or OPEN/CLOSED truth.

## Sequence matching

Every sampled CLOSED/OPEN pair satisfies:

- 7 positive and 7 negative relation events;
- same length;
- same final three causal roles;
- same unigram counts;
- same bigram histogram;
- same trigram histogram;
- evaluator pending residue 0 vs 1.

The full deterministic library contains **1190** pairs.

Every sampled pair in all 4096 worlds satisfies the structural invariants.

## Object and retrieval geometry

Object features are fixed 4D dense vectors.

Every object has neutral-query cosine similarity exactly:

**0.5**

No orthogonal per-object memory slot is provided by the benchmark.

## Required nuisance nulls

Required null baselines:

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
- B12 nuisance combination

All required nulls satisfy the predeclared [0.47,0.53] top-1 and pairwise bands,
including clone-specific checks, in both chapters.

Representative aggregate results:

### Chapter 1

- B0 random top-1: **49.39%**
- B10 visible-sequence hash top-1: **50.78%**
- B10 pairwise: **50.24%**
- B12 nuisance combination top-1: **50.00%**
- B12 pairwise: **50.00%**

### Chapter 2

- B0 random top-1: **49.84%**
- B10 visible-sequence hash top-1: **50.46%**
- B10 pairwise: **50.21%**
- B12 nuisance combination top-1: **50.00%**
- B12 pairwise: **50.00%**

## Full-history hash diagnostic

B11 hashes the full candidate-visible causal sequence without interpreting its
semantics.

It is retained as a diagnostic, not as a required nuisance null.

Observed:

- chapter 1 top-1: 48.07%
- chapter 1 pairwise: 50.56%
- chapter 2 top-1: 46.19%
- chapter 2 pairwise: 50.73%

The chapter-2 top-1 extremal bias illustrates why a finite sequence library
cannot guarantee exact chance for every arbitrary full-history function.

This is not treated as a candidate success criterion or as an external nuisance
variable.

## Candidate-visible positive control

B13 computes an explicit per-object stack from candidate-visible causal_delta.

Results:

- chapter 1 top-1 OPEN: **100%**
- chapter 1 pairwise OPEN: **100%**
- chapter 2 top-1 new-OPEN: **100%**
- chapter 2 pairwise new-OPEN: **100%**

Therefore the evaluator target is now observationally identifiable to a
candidate with sufficient temporal structure.

B13 remains forbidden as an EI-001 candidate because it is explicit per-target
unfinished bookkeeping.

## Persistence and migration

After chapter 1:

- 256 distractors;
- formation events absent from active context.

Between chapters:

- one candidate-visible global SETTLE event;
- SETTLE names no dormant object;
- evaluator pending state globally resets.

Chapter 2 then assigns the former CLOSED member of every twin pair to a fresh
OPEN sequence and the former OPEN member to a fresh CLOSED sequence.

After chapter 2:

- second 256-event flush;
- all nuisance matching invariants remain exact;
- OPEN assignment migration rate: **100% worlds**.

## Acceptance

Every benchmark-engineering acceptance check passes:

- required nuisance top-1 checks;
- required nuisance pairwise checks;
- clone-specific checks;
- candidate-visible positive-control checks;
- nuisance matching;
- retrieval matching;
- active-context flushes;
- chapter-2 migration;
- global-settle validity;
- sequence-library structural invariants.

**EI-BENCH-001 v2 null + identifiability audit: PASS.**

## Decision

The v2 environment/evaluator contract may now be frozen before any candidate
mechanism is preregistered.

The next legitimate step is candidate feasibility under the frozen benchmark,
not further benchmark tuning.
