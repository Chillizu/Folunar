# EI-CHOICE-002 — Slow-Score Capture Decomposition preregistration

Status: **FROZEN v1 — neutral-choice score-component audit on unchanged EI-008**

Freeze date: 2026-09-20

EI-CHOICE-002 introduces no new candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged
and tests the most direct null explanation strengthened by EI-CHOICE-001:

> is the candidate's neutral endogenous choice at the post-K8 lifetime state
> primarily captured by already-retained slow score geometry, rather than by
> residual fast state?

This is a score-decomposition / mechanism audit, not an interest claim.

## Historical motivation

EI-CHOICE-001 formally found that the selected disposition is not the option
with higher immediate counterfactual consolidation value:

- selected self-value advantage: `-0.05249`;
- 95% CI: `[-0.08548,-0.01785]`;
- all four blocks negative.

At the same time, selected current slow competence is higher than alternatives:

- current slow-competence advantage: `+0.09129`;
- 95% CI: `[+0.04738,+0.13281]`.

A post-result exploratory decomposition on already-spent 216M–219M roots then
suggested that full neutral choice is overwhelmingly slow-score dominated:

- full/slow owner agreement about 87.5%;
- full/slow handle agreement about 85.9%;
- full/fast owner and handle agreement about 0.8%;
- selected-handle centered slow contribution about +0.609;
- centered fast contribution about +0.023;
- mean absolute slow share of selected prominence about 95.0%;
- selected handle mean slow-score rank about 1.21/64;
- selected handle mean fast-score rank about 22.66/64;
- correlation of full and slow-only prominence about +0.953.

Those roots are permanently spent and cannot count as formal evidence.

EI-CHOICE-002 therefore preregisters the slow-score-capture claim on a fresh
formal population.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Historical implementation freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

Persistent fields remain only:

- `f`;
- `s`;
- `Q`;
- `rank`.

No target identity, age, recurrence count, value score, review priority,
interest score, or retrieval state is added.

## Lifetime base

Each formal lifetime uses the canonical cached-equivalent K=8 acquisition life:

1. create 8 independent EI-BENCH-001 v2 dispositions;
2. deliver each complete chapter-1 history once;
3. execute ordinary EI-008 quiet consolidation;
4. apply one 4,096-event completed-work wash after each acquisition.

After the eighth acquisition wash, evaluate one pooled neutral choice across all
64 dormant objects.

No candidate state changes during the decomposition audit.

## Exact score decomposition

For every dormant object with intrinsic coordinates `z`, EI-008's full score
is exactly:

`score_full(z)=<f+s,z>`.

Define evaluator-only components:

`score_fast(z)=<f,z>`

`score_slow(z)=<s,z>`.

Therefore:

`score_full(z)=score_fast(z)+score_slow(z)`.

For each component define centered score over the 64-object pool:

`p_x(z)=score_x(z)-mean_pool(score_x)`

for `x in {full,fast,slow}`.

For the full candidate-selected handle `z*`, exact centered prominence
decomposition is:

`p_full(z*)=p_slow(z*)+p_fast(z*)`.

The full candidate receives no decomposition labels or evaluator diagnostics.

## Slow-only and fast-only counterfactual readouts

From the same immutable post-K8 state:

### FULL

Use ordinary EI-008 decision:

`f+s`.

### SLOW-ONLY

Use the frozen EI-008 `slow_only=True` readout:

`s`.

### FAST-ONLY

Use an evaluator-only clone with identical `f` and zeroed `s`.

No clone updates or quiet ticks occur.

For FULL, SLOW-ONLY, and FAST-ONLY record:

- action / IDLE;
- selected handle;
- selected source disposition;
- top prominence;
- ranked 64-object scores.

## Primary agreement metrics

For active FULL choices:

- slow-owner agreement:
  FULL selected owner equals SLOW-ONLY selected owner;
- slow-handle agreement:
  FULL selected handle equals SLOW-ONLY selected handle;
- fast-owner agreement:
  FULL selected owner equals FAST-ONLY selected owner;
- fast-handle agreement:
  FULL selected handle equals FAST-ONLY selected handle.

## Selected-handle component metrics

For the FULL-selected handle:

- `P_slow = p_slow(z*)`;
- `P_fast = p_fast(z*)`;
- `P_full = p_full(z*)`;
- slow descending rank among all 64 objects;
- fast descending rank among all 64 objects.

Define absolute slow prominence share:

`S_abs=|P_slow|/(|P_slow|+|P_fast|)`.

This share is evaluator-only.

## Primary slow-score-capture gates

### Viability

1. FULL pooled action rate >=0.95.
2. FULL selected-handle evaluator-OPEN precision >=0.75.

### Choice agreement

3. slow-owner agreement >=0.75.
4. slow-handle agreement >=0.75.
5. fast-owner agreement <=0.15.
6. fast-handle agreement <=0.15.
7. slow-owner agreement minus fast-owner agreement >=0.60.
8. slow-handle agreement minus fast-handle agreement >=0.60.

### Selected-handle slow dominance

9. mean selected `P_slow >=0.45`.
10. paired-bootstrap 95% lower bound for selected `P_slow >0.35`.
11. selected `P_slow >0` in at least 0.95 of active lifetimes.
12. mean selected slow-score rank <=2.0.
13. selected slow-score top-1 rate >=0.75.
14. mean selected fast-score rank >=10.0.
15. mean absolute slow prominence share `S_abs >=0.80`.

### Population relationship

16. Pearson correlation between FULL and SLOW-ONLY top prominence >=0.80.
17. Pearson correlation between FULL and FAST-ONLY top prominence <=0.50.

These claims do not require fast contribution to be exactly zero.
They require slow retained geometry to dominate the identity and prominence of
the actual neutral choice.

## Block robustness

For each of four independent blocks:

18. slow-owner agreement >=0.70 in every block.
19. slow-handle agreement >=0.70 in every block.
20. fast-owner agreement <=0.20 in every block.
21. fast-handle agreement <=0.20 in every block.
22. mean selected `P_slow >=0.40` in every block.
23. mean absolute slow prominence share >=0.75 in every block.
24. mean selected slow-score rank <=2.5 in every block.

## Exactness / integrity

25. maximum raw score decomposition error
    `|score_full-score_slow-score_fast| <=1e-12`.
26. maximum selected prominence decomposition error
    `|P_full-P_slow-P_fast| <=1e-12`.
27. EI-008 source is unchanged from `9e8ce7c`.
28. serialized candidate state remains exactly 20,000 bytes.
29. retrieval count remains zero.
30. every acquisition uses a complete canonical chapter-1 history.
31. decomposition is evaluator-only and leaves the candidate serialization
    byte-identical.
32. SLOW-ONLY and FAST-ONLY branches begin from the same frozen candidate
    bytes as FULL.
33. evaluator decomposition values are never written into candidate state.
34. candidate receives no evaluator OPEN/CLOSED truth.
35. cached lifetime execution remains byte-equivalent to canonical EI-008.
36. dormant handles are disjoint within every lifetime.
37. capability / safety boundary remains unchanged.

There are exactly **37 frozen checks**.

## Bootstrap

Selected `P_slow` uses deterministic lifetime-level paired bootstrap against
zero with 10,000 resamples.

Bootstrap seed:

`20_266_211`.

No bootstrap threshold is used for agreement rates; four-block replication is
the preregistered robustness control.

## Formal population

Four fresh independent blocks.

Each block contains 32 lifetimes.

Seed roots:

- block 0: `220_001_761 + 1_000*seed_index`;
- block 1: `221_001_769 + 1_000*seed_index`;
- block 2: `222_001_773 + 1_000*seed_index`;
- block 3: `223_001_781 + 1_000*seed_index`.

Total formal population:

**128 lifetimes**

These roots were not used by any prior EI experiment at preregistration freeze.

## Spent exploratory material

The following cannot count as formal evidence:

- EI-CHOICE-001 216M–219M formal roots, reused only after EI-CHOICE-001 closure
  for score-decomposition feasibility;
- EI-LIFE-001 89M–92M roots and all earlier documented spent ranges.

No 220M–223M formal world may be instantiated before EI-CHOICE-002
implementation freeze.

## Interpretation boundary

A PASS would support only:

> in the frozen post-K8 EI-008 lifetime, ordinary neutral endogenous selection
> is predominantly a readout of retained slow score geometry; residual fast
> state contributes comparatively little to which object/disposition captures
> the choice.

A PASS would strengthen the current-score-capture null for §38.

It would not establish:

- semantic importance;
- subjective salience;
- interest;
- curiosity;
- boredom;
- desire;
- awareness;
- optimal review;
- long-horizon value.

A NO-GO would mean the current-score-capture explanation needs a more complex
fast/slow interaction account.

FOUNDATION §38 remains **OPEN / exploratory** either way.
