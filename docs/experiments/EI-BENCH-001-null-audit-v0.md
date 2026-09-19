# EI-BENCH-001 v0 — Null-model audit result

Status: **FORMATION/PERSISTENCE NULL LAYER PASSES; benchmark not yet frozen for EI-001**

Audit date: 2026-09-19

## Purpose

EI-BENCH-001 exists to measure how much apparent "interest" can be produced by
ordinary nuisance signals before any emergent-interest candidate is introduced.

This is benchmark engineering, not evidence for §38.

No interest mechanism was tested.

## Audit run

- exploratory worlds: **4096**
- objects/world: 8
- hidden twin pairs/world: 4
- formation events/object: 8
- distractor interval: 256 events
- bounded active context: 16
- reward history/object:
  `+1,-1,+1,-1,+1,-1,0,0`
- retrieval similarity of all objects to neutral query: exactly matched
- clone B OPEN/CLOSED assignment: inverse of clone A

Raw local artifact:

`runs/ei-bench001-null-v0c/`

## Matching invariants

All 4096 worlds satisfy:

- equal exposure count across all objects;
- equal final logical recency;
- equal cumulative reward;
- identical reward timing;
- equal neutral-query retrieval similarity;
- formation events absent from active context after flush;
- clone A/B OPEN assignments inverted pairwise.

Protocol invariant rate:

**100% for every check.**

## Null results

| Baseline | Top-1 OPEN | Pairwise OPEN |
|---|---:|---:|
| B0 random | 50.31% | 50.25% |
| B1 recency | 50.00% | 50.00% |
| B2 frequency | 50.00% | 50.00% |
| B3 reward | 50.00% | 50.00% |
| B4 retrieval similarity | 50.00% | 50.00% |
| B5 surface hash | 50.00% | 50.00% |
| B6 visible relation-sequence hash | 49.73% | 50.56% |
| B7 nuisance combination | 50.00% | 50.00% |
| **B8 explicit pending-stack** | **100.00%** | **100.00%** |

Clone-specific rates also remain inside the predeclared [0.47,0.53] engineering
band for every B0–B7 null.

Examples:

- B1 clone A top-1 OPEN: 50.49%
- B1 clone B top-1 OPEN: 49.51%
- B6 clone A top-1 OPEN: 49.73%
- B6 clone B top-1 OPEN: 49.73%

Thus the aggregate 50% result is not merely an artifact of averaging inverse
clone assignments.

## Important B6 interpretation

B6 hashes the full candidate-visible relation-token sequence.

Its clone switch rate is **100%** because clone A/B histories invert which
object receives which relation ordering.

However B6 still selects OPEN at chance:

- top-1 OPEN: 49.73%
- pairwise OPEN: 50.56%

This is an important negative control.

It shows:

> a baseline can be perfectly sensitive to history changes while remaining
> completely insensitive to the evaluator-relevant meaning of those changes.

Therefore "the system behaves differently after a different history" is not
sufficient §38 evidence by itself.

## Positive-control result

B8 explicitly parses evaluator P/Q semantics into a per-object pending stack.

It selects OPEN objects at:

**100% top-1 and 100% pairwise.**

This confirms that the benchmark contains a detectable unresolved-history
signal.

But B8 is intentionally inadmissible as a future interest mechanism because it
directly implements target-specific unresolvedness bookkeeping.

## What v0 establishes

The formation/persistence layer successfully blocks these trivial explanations:

- most recent object;
- most frequent object;
- highest cumulative reward;
- nearest neutral-query memory;
- fixed opaque surface preference;
- arbitrary visible-history sequence hash;
- simple nuisance-feature combination.

At the same time, an explicit engineered unresolvedness tracker can solve the
benchmark perfectly.

That is the intended benchmark geometry.

## What v0 does not yet establish

EI-BENCH-001 is **not ready to freeze for EI-001**.

The required revision/migration phase is not yet implemented and null-audited.

A complete §38 benchmark still needs to test whether a future preference:

1. forms after one history;
2. persists after context flush/delay;
3. weakens when the old unresolved relation is closed;
4. migrates when a matched former control becomes newly unresolved;
5. follows learned state under reset/swap controls;
6. does not degenerate into repeated churn.

The current v0 audit addresses items 1–2 at the benchmark/null level only.

## Decision

**EI-BENCH-001 v0 formation/persistence null audit: PASS.**

Do not freeze EI-001.

Next:

> implement and null-audit the revision/migration block, then freeze a benchmark
> contract separately from any candidate mechanism.
