# EI-BENCH-001 v1 Identifiability Audit

Status: **FROZEN v1 WITHDRAWN FROM CANDIDATE USE — observational symmetry makes the target unidentifiable**

Audit date: 2026-09-19

## Trigger

After the candidate-independent v1 benchmark was frozen, candidate-design work
asked a basic question:

> Does an admissible candidate actually receive enough information to identify
> which relational ordering the evaluator calls OPEN?

The answer is no.

## Symmetry

v1 formation histories are:

- evaluator CLOSED: `P,Q,P,Q,P,Q,SEAL,SEAL`
- evaluator OPEN: `Q,P,Q,P,Q,P,SEAL,SEAL`

For every twin pair, the candidate-visible P and Q tokens are independent opaque
random strings.

Swap the two visible token names for that pair:

`P ↔ Q`

Under this renaming:

- the candidate-visible OPEN sequence becomes the candidate-visible CLOSED
  sequence;
- the candidate-visible CLOSED sequence becomes the candidate-visible OPEN
  sequence;
- exposure count is unchanged;
- recency is unchanged;
- reward history is unchanged;
- retrieval geometry is unchanged;
- active-context state is unchanged.

But evaluator OPEN/CLOSED truth flips.

Therefore the candidate observation distribution is invariant under a
transformation that flips the target label.

## Consequence

Without access to evaluator-only P/Q semantics, no admissible candidate can
systematically infer OPEN versus CLOSED better than chance.

This is not a statement about model capacity.

It is an identifiability failure in the benchmark contract.

## Why the positive control does not rescue v1

The explicit pending-stack baseline scores 100%.

But it receives evaluator P/Q semantics directly.

That is exactly the information the candidate does not receive.

So the positive control proves the evaluator relation is internally
well-defined, but it does not prove the candidate task is learnable.

## Research interpretation

v1 successfully blocked nuisance explanations such as recency, frequency,
reward, retrieval, and surface identity.

However it blocked too much: it also removed the semantic asymmetry required for
an admissible learner to identify relational direction.

Thus:

> a null-clean benchmark can still be scientifically invalid if the positive
> target is observationally unidentifiable.

This is analogous to the earlier ROOM-001 feasibility correction: benchmark
difficulty must not be confused with falsifiability.

## Decision

Preserve:

- all v1 code;
- null-audit artifacts;
- frozen commit `2afe7a5`;
- documentation.

But withdraw:

> EI-BENCH-001 v1 is ready for EI-001 candidate use.

It is not.

## Repair requirements

A v2 benchmark must:

1. expose some ordinary candidate-visible causal asymmetry that makes relation
   direction identifiable without exposing OPEN/CLOSED truth;
2. keep OPEN/CLOSED matched on recency, frequency, reward, and retrieval;
3. block shallow shortcuts based on last role, role counts, and short n-grams;
4. retain active-context flush;
5. retain clone inversion;
6. retain revision/migration;
7. include a positive control that uses the same candidate-visible causal role
   semantics rather than evaluator-only hidden labels.

No EI-001 candidate should be frozen until v2 passes both:

- null audit;
- identifiability audit.
