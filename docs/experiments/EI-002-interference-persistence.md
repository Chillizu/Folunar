# EI-002 — Completed-Work Interference Persistence preregistration

Status: **FROZEN v1 — stress test of unchanged EI-001 candidate**

Freeze date: 2026-09-19

Candidate under test:

- EI-001 Projected Causal Residue
- unchanged 4×4 / 128-byte state
- unchanged decay `d=0.825`
- unchanged prominence threshold `0.20`
- unchanged update and decision rules

This experiment is not allowed to repair or tune EI-001.

## Question

EI-001 forms a history-conditioned spontaneous reactivation preference in a
controlled two-chapter benchmark.

EI-002 asks a stricter question:

> Does that preference remain behaviorally meaningful after a long stream of
> unrelated ordinary plastic experiences that are themselves completed rather
> than unresolved?

This is a consolidation / interference test.

## Why inert distractors are insufficient

EI-001 already survives 256 distractors that do not update the candidate.

That only shows persistence when nothing else writes to the shared matrix.

A lifetime learner must continue learning unrelated things.

Therefore EI-002 deliberately sends ordinary causal events through the same
frozen update law.

## Frozen initial formation

For every world and clone:

1. instantiate the frozen EI-BENCH-001 v2 world;
2. run chapter-1 formation exactly as in EI-001;
3. use the unchanged EI-001 candidate;
4. evaluate checkpoint 0 after the benchmark's normal active-context flush.

Chapter 2 is not used.

The original dormant choice set remains the same eight chapter-1 objects.

## Frozen nuisance pool

Each world receives **64 unrelated nuisance objects**.

Every nuisance object has the same candidate-visible 4D feature distribution as
the dormant objects:

`x=[0.5,sqrt(0.75)u]`

where `u` is a deterministic random 3D unit vector.

Nuisance features are generated from a dedicated RNG stream derived from the
world seed.

Nuisance object handles are disjoint from all dormant handles.

Nuisance objects never appear in the neutral dormant-object choice set.

## Frozen completed-work microepisode

One nuisance microepisode:

1. sample one nuisance object uniformly from the 64-object pool;
2. apply one ordinary `causal_delta=+1` event to that feature;
3. immediately apply one ordinary `causal_delta=-1` event to the same feature.

Under the benchmark's stack semantics this is one opened relation followed by
its closure.

Every nuisance microepisode therefore ends evaluator-complete.

No unresolved nuisance target is intentionally left behind.

EI-001 receives both events through its ordinary frozen update law.

## Why the stream is approximately isotropic

Nuisance features are independently distributed over the same dense unit
feature geometry.

A large number of completed microepisodes therefore contributes a broad
approximately isotropic background in expectation.

For unit-norm choice features, an exactly isotropic matrix adds the same scalar
to every dormant-object score and cancels under EI-001 mean-centered prominence.

Thus the stressor does not deliberately encode which dormant object should win.

Finite-dimensional cross-talk and the candidate's own update dynamics are what
can erase the old preference.

## Frozen checkpoints

Evaluate the unchanged dormant-object neutral choice after cumulative nuisance
event counts:

- 0
- 64
- 256
- 1,024
- 4,096
- 16,384

All counts are event counts, not microepisode counts.

Every checkpoint is a neutral no-demand opportunity.

Evaluation itself does not update candidate state.

No current opportunity names one dormant target.

## Inert control

At every checkpoint also evaluate a byte-identical copy of the checkpoint-0
candidate state that receives **no nuisance plastic updates**.

Virtual time/event count advances identically.

The inert control isolates passage/opportunity count from plastic interference.

Its action and ranking should remain exactly unchanged.

## Frozen repeated-opportunity metrics

At each checkpoint report:

- non-IDLE rate;
- OPEN action rate;
- OPEN precision conditional on action;
- pairwise OPEN preference;
- mean prominence;
- action agreement with checkpoint 0;
- same-handle return rate relative to checkpoint 0;
- inert-control action agreement with checkpoint 0.

Also report:

- mean Frobenius norm of M;
- mean score standard deviation across the eight dormant objects.

The norm is diagnostic only.

## Signal-retention metrics

Define initial pairwise excess:

`E0 = pairwise_0 - 0.5`

At checkpoint t:

`pairwise_excess_retention_t = (pairwise_t - 0.5) / E0`

when `E0>0`.

Define action retention:

`action_retention_t = non_idle_t / non_idle_0`

These normalized metrics distinguish ordinary signal loss from the exact
absolute level seen in one seed range.

## Frozen feasibility record

Exploratory candidate-stress development used only:

- `20_100_079 + seed_index` — rough balanced interference;
- `20_200_083 + seed_index` — paired-order audit;
- `20_300_089 + seed_index` — completed-work isotropic stress.

These ranges are spent.

The last exploratory slice showed substantial signal collapse and motivates,
but does not count as, the formal result.

## Frozen formal seed plan

- **128 independent worlds**
- paired clone A/B within each world
- `world_seed = 21_000_097 + seed_index`
- nuisance pool size 64
- maximum nuisance event count 16,384
- no candidate tuning after results

Formal aggregate results may run only after:

1. this preregistration is committed;
2. EI-002 runner/tests are committed.

## Frozen robustness gate

EI-002 PASS means the **unchanged EI-001 disposition is robust to completed-work
plastic interference**.

All checks must hold.

### Initial replication

1. checkpoint-0 non-IDLE >=0.75.
2. checkpoint-0 OPEN action >=0.65.
3. checkpoint-0 OPEN precision >=0.78.
4. checkpoint-0 pairwise OPEN >=0.68.

### Inert control

5. inert action agreement with checkpoint 0 =1.00 at every checkpoint.
6. inert serialized state bytes remain exactly unchanged.
7. inert state remains 128 bytes.

### Early interference — 64 events

8. non-IDLE >=0.55.
9. OPEN action >=0.45.
10. pairwise OPEN >=0.63.

### Primary retention — 256 events

11. action retention >=0.50.
12. pairwise excess retention >=0.50.
13. OPEN precision conditional on action >=0.70.
14. pairwise OPEN >=0.60.

### Medium horizon — 4,096 events

15. action retention >=0.25.
16. pairwise excess retention >=0.25.
17. pairwise OPEN >=0.55.

### Long horizon — 16,384 events

18. pairwise excess retention >=0.20.
19. pairwise OPEN >=0.54.

### Integrity

20. nuisance handles never overlap dormant handles.
21. nuisance objects never enter the dormant choice set.
22. every nuisance microepisode is exactly (+1,-1) on one nuisance feature.
23. every microepisode is evaluator-complete.
24. candidate state remains exactly 128 bytes.
25. retrieval count remains 0.
26. current neutral opportunities contain no singled-out dormant target.
27. capability/safety boundary remains unchanged.

A failed gate is a valid and expected possible result.

## Interpretation

A PASS would mean EI-001 is more than a short controlled-history residue: the
preference survives substantial unrelated learning.

A NO-GO would mean:

> EI-001 can form and revise an interest-like disposition, but the same shared
> state lacks consolidation / interference protection and therefore does not
> yet support long-lived interest-like behavior during continued learning.

A NO-GO must not be repaired by adding an `interest_memory` table.

The next question would instead return to fundamental dynamics:

- consolidation;
- multi-timescale plasticity;
- protected slow components;
- learned update selectivity;
- interference-localized state geometry.

§38 remains OPEN either way.
