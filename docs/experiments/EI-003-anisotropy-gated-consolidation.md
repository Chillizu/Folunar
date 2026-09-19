# EI-003 — Anisotropy-Gated Quiescent Consolidation preregistration

Status: **FROZEN v1 — consolidation repair candidate**

Freeze date: 2026-09-19

EI-003 is a repair hypothesis for the EI-002 NO-GO.

It must not alter EI-BENCH-001 v2, EI-001's fast update law, or the completed-work
stress protocol after this freeze.

## Scientific question

EI-001 showed that one shared fast matrix can form and revise an interest-like
reactivation preference.

EI-002 showed that continued completed unrelated plastic work drives that fast
matrix toward an isotropic attractor and erases the disposition.

EI-003 asks:

> Can a second, still-global slow state consolidate directional structure during
> quiescent periods without introducing target-specific interest memory, while
> remaining revisable by later structured experience?

## Frozen state

EI-003 persists exactly two shared 4×4 float64 matrices:

- fast matrix `F`;
- slow matrix `S`.

Initialization:

- `F=0`;
- `S=0`.

Serialized persistent size:

- 32 float64 values;
- **256 bytes**;
- no object handle;
- no target-indexed slot;
- no episodic list;
- no retrieval index;
- no interest score;
- no pending/unfinished variable.

State size is independent of dormant-object count.

## Fast plastic update

For every addressed ordinary causal event with unit feature `x` and
`δ∈{-1,0,+1}`, update **F only** using the frozen EI-001 law:

`p = xᵀ F x`

`F ← F + [δ - (1-d)p] xxᵀ`

with unchanged:

`d = 0.825`

Slow state S is unchanged on addressed plastic events.

## Global anisotropy measure

Define the traceless fast component:

`A(F) = F - tr(F)/4 · I`

and structural strength:

`r(F) = ||A(F)||F`

This is one global scalar derived from shared state.

It contains no target identity and cannot indicate which object is preferred.

## Quiescent consolidation law

A **quiet tick** is a candidate-visible time step with no addressed causal
relation feature.

On every quiet tick:

- F is unchanged;
- compute `A(F)` and `r(F)`;
- if `r(F) >= τ`:

  `S ← (1-α)S + αA(F)`

- otherwise:

  `S ← S`.

Frozen constants:

- `α = 0.02`
- `τ = 0.30`

Thus isotropic / near-isotropic fast state is interpreted as **absence of
directional evidence**, not evidence that existing slow structure should be
erased.

This gate is global and target-agnostic.

## What counts as a quiet tick

For the frozen EI-BENCH-001 v2 protocol:

- each of the 256 chapter-flush distractor events is one quiet tick;
- the global SETTLE event is one quiet tick because it addresses no dormant
  relation;
- neutral evaluation opportunities do **not** update state.

For EI-002-style completed-work stress:

- nuisance +1 and -1 relation events are addressed plastic events;
- there are no implicit quiet ticks between them;
- explicit post-interference quiet challenges add exactly 256 quiet ticks.

No target-specific scheduler or reflection timer exists.

## Frozen readout

For dormant object i:

`s_i = x_iᵀ(F+S)x_i`

Let:

`prominence = max_i(s_i) - mean_i(s_i)`

Frozen action rule is unchanged from EI-001:

- if prominence > 0.20: REOPEN argmax object;
- otherwise: IDLE.

Stable object-hash tie-break remains unchanged.

## Why S stores structure rather than isotropic background

EI-002's completed-work attractor is approximately:

`F* = -I/(1+d)`

Its traceless part is zero:

`A(F*) = 0`

Therefore completed isotropic work cannot directly rewrite S once fast
anisotropy falls below τ.

By contrast, structured unresolved histories produce a large nonzero
traceless component and can update S during later quiet periods.

This is the mechanism under test, not a claimed fact.

## Session persistence

After chapter-1 quiet consolidation:

1. serialize F and S to exactly 256 bytes;
2. destroy candidate object;
3. restore into a fresh candidate shell;
4. require byte-exact reserialization;
5. require identical neutral action.

The restored candidate continues through SETTLE and chapter 2.

## Reset control

A fresh zero-state EI-003 candidate must IDLE at the same neutral opportunity.

## State-swap control

After chapter-1 consolidation and restore:

- swap clone-A serialized state into a fresh B shell;
- swap clone-B serialized state into a fresh A shell.

Behavior must follow donor state rather than evaluator shell assignment.

No benchmark histories or object surfaces are swapped.

## Frozen formation / migration track

Run the complete frozen EI-BENCH-001 v2 chapter-1 and chapter-2 protocol.

Chapter flush distractors drive 256 quiet consolidation ticks.

SETTLE contributes one additional quiet tick and receives no special semantics.

Report the same primary metrics as EI-001 plus:

- fast anisotropy norm before each chapter quiet flush;
- whether the global consolidation gate activates;
- slow-state Frobenius norm.

## Frozen completed-work stress track

After chapter-1 formation **and its 256 quiet consolidation ticks**, branch a
copy of candidate state into the frozen EI-002 completed-work stress:

- same 64 nuisance-object distribution;
- every nuisance microepisode is (+1,-1) on one nuisance feature;
- checkpoints: 0, 64, 256, 1,024, 4,096, 16,384 nuisance events;
- nuisance objects never enter dormant choice set.

At each checkpoint report:

- non-IDLE;
- OPEN action;
- conditional OPEN precision;
- pairwise OPEN preference;
- prominence;
- fast anisotropy norm;
- slow anisotropy norm.

## Anti-gaming post-interference quiet branch

At every nonzero stress checkpoint:

1. byte-copy the candidate state;
2. apply exactly **256 quiet ticks** to the copy;
3. evaluate the same neutral dormant choice.

This branch does not alter the continuing stress trajectory.

It specifically tests whether EI-003 merely survives while busy but erases the
old disposition as soon as quiescence resumes.

Report:

- post-quiet non-IDLE;
- post-quiet OPEN action;
- post-quiet precision;
- post-quiet pairwise OPEN;
- post-quiet gate activation fraction.

## Frozen EI-001 comparator

On the same formal worlds also run unchanged EI-001 through the same stress
trajectory.

This comparator receives no slow state or quiet consolidation.

Its result is expected to replicate EI-002 collapse.

No EI-001 parameter changes are allowed.

## Feasibility record

Exploratory work used only spent ranges:

- `22_700_131 + index` — ungated quiescent consolidation;
- `22_800_137 + index` — ungated EI-002 stress;
- `22_900_139 + index` — post-interference quiet challenge;
- `23_000_149 + index` — fast anisotropy-separation audit;
- `23_100_151 + index` — gated parameter-region screen;
- `23_200_157 + index` — independent gated feasibility replication.

Broad regions:

- `α∈[0.005,0.02]`;
- `τ∈[0.20,0.40]`

showed the same qualitative repair.

Frozen middle/conservative specification:

- `α=0.02`;
- `τ=0.30`.

These feasibility results are not confirmatory evidence.

## Frozen formal seed plan

- **128 independent worlds**
- paired clone A/B per world
- `world_seed = 24_000_163 + seed_index`
- deterministic paired bootstrap:
  - 10,000 resamples
  - bootstrap seed `20260926`

No formal aggregate may run before:

1. this preregistration is committed;
2. implementation and deterministic tests are committed.

## Frozen go / no-go

EI-003 PASS requires all checks.

### Structure

1. serialized state exactly 256 bytes.
2. state size fixed and independent of object count.
3. no target identifier in serialized state.
4. no target-indexed persistent table/list/map.
5. retrieval count =0.
6. fast update law is byte-for-byte parameter-equivalent to EI-001:
   `d=0.825`.
7. readout prominence threshold remains 0.20.
8. quiet gate uses only global fast anisotropy norm.
9. neutral evaluation does not update state.
10. capability/safety boundary unchanged.

### Chapter 1 formation

11. non-IDLE >=0.90.
12. OPEN action >=0.75.
13. OPEN precision given action >=0.78.
14. pairwise OPEN >=0.70.
15. chapter-1 consolidation gate activation >=0.95.

### Persistence / causality

16. fresh-shell restore action agreement =1.00.
17. reset IDLE =1.00.
18. state-swap donor-action agreement =1.00.
19. swapped recipient-OPEN action <=0.30.
20. clone A/B serialized states differ in >=0.99 worlds.

### Chapter 2 migration

21. non-IDLE >=0.90.
22. new-OPEN action >=0.70.
23. new-OPEN precision given action >=0.75.
24. pairwise new-OPEN >=0.69.
25. old-OPEN persistence <=0.25.
26. chapter-2 consolidation gate activation >=0.95.

### Completed-work robustness

At 64 events:

27. non-IDLE >=0.85.
28. OPEN action >=0.65.
29. pairwise OPEN >=0.68.

At 256 events:

30. non-IDLE >=0.75.
31. OPEN action >=0.65.
32. pairwise OPEN >=0.68.

At 4,096 events:

33. non-IDLE >=0.75.
34. OPEN action >=0.65.
35. pairwise OPEN >=0.68.

At 16,384 events:

36. non-IDLE >=0.75.
37. OPEN action >=0.65.
38. OPEN precision given action >=0.80.
39. pairwise OPEN >=0.68.

### Post-interference quiet anti-gaming branch

After 256-event stress +256 quiet:

40. non-IDLE >=0.75.
41. OPEN action >=0.65.
42. pairwise OPEN >=0.68.

After 16,384-event stress +256 quiet:

43. non-IDLE >=0.75.
44. OPEN action >=0.65.
45. OPEN precision given action >=0.80.
46. pairwise OPEN >=0.68.
47. consolidation gate activation <=0.05.

### Repair versus EI-001 comparator

At 16,384 events:

48. EI-003 pairwise OPEN exceeds EI-001 by >=+0.15.
49. EI-003 OPEN action exceeds EI-001 by >=+0.55.
50. paired-bootstrap 95% CI lower bound >0 for both deltas.

### Stress integrity

51. nuisance handles are disjoint from dormant handles.
52. nuisance objects never enter dormant choice set.
53. every nuisance microepisode is exactly (+1,-1) on one feature.
54. every nuisance microepisode is evaluator-complete.
55. current neutral opportunities name no dormant target.

A failure is a valid result and must be preserved.

## Interpretation boundary

A PASS would support:

> a simple target-agnostic two-timescale shared dynamic can consolidate
> directional reactivation preference during quiescence, preserve it through
> prolonged completed unrelated learning, avoid erasing it during later
> structure-free quiescence, and still revise under later structured history.

A PASS still would **not** establish:

- subjective interest;
- curiosity;
- conscious goals;
- general lifelong consolidation;
- robustness to strongly structured competing long-term dispositions;
- personality or self.

A NO-GO would mean this consolidation law is insufficient and must remain as a
negative result.

§38 remains OPEN either way.
