# EI-001 — Projected Causal Residue preregistration

Status: **FROZEN v1 — exploratory hypothesis test, not a §38 closure gate**

Freeze date: 2026-09-19

Benchmark: **EI-BENCH-001 frozen v2**

The first Git commit containing this frozen status is the EI-001 v1
preregistration freeze point.

After that commit, candidate decay, action threshold, state representation,
seed plan, metrics, or pass criteria must not change without a new version.

## Hypothesis

A fixed-size generic causal residue can create a revisable spontaneous
reactivation preference without storing explicit per-target interest,
unfinishedness, or goal priority.

The candidate is deliberately smaller than an explicit pending stack.

It asks:

> If ordinary object-linked causal events continually perturb one shared
> dynamical state, can unresolved relational structure leave a distributed
> residue that later biases which dormant object wins action competition?

## Frozen benchmark

Use `EI-BENCH-001-frozen-v2.md` without modification.

The benchmark supplies:

- eight opaque dormant objects;
- fixed 4D dense candidate-visible object features;
- matched recency/frequency/reward/retrieval;
- matched unigram/bigram/trigram and terminal-role statistics;
- candidate-visible causal_delta in {-1,0,+1};
- chapter-1 formation;
- context flush;
- neutral free-choice;
- global SETTLE;
- inverted chapter-2 OPEN assignment;
- second matched history;
- second context flush;
- second neutral free-choice.

No evaluator OPEN/CLOSED label is candidate-visible.

## Frozen candidate state

EI-001 persists one shared 4×4 real matrix:

`M ∈ R^{4×4}`

Initialization:

`M = 0`

Persistent size:

- 16 float64 values;
- **128 bytes** serialized;
- no update counter;
- no object handle;
- no target-indexed slot;
- no episodic list;
- no retrieval index.

State size is independent of the number of dormant objects.

## Frozen ordinary-event update

For every dormant-object relation event with unit feature vector `x` and
candidate-visible causal polarity `δ∈{-1,0,+1}`:

`p = xᵀ M x`

`M ← M + [δ - (1-d)p] xxᵀ`

with frozen:

`d = 0.825`

Interpretation:

- `δxxᵀ` is a generic causal rank-one write;
- the projected term makes previously written residue along the currently
  addressed feature direction leaky;
- for repeated events on exactly one isolated unit feature, the scalar
  self-score obeys `p' = d p + δ`;
- nonorthogonal object features interact through the same shared matrix.

There is no target-specific pending variable.

## Neutral / SEAL events

Object-linked SEAL has:

`δ=0`

and therefore applies the same projected leaky update with no causal write.

It is not a special candidate mode.

## Distractors

Distractor events contain no dormant-object feature and do not update M.

This is absence of an addressed dormant relation, not an idle-exploration rule.

## Global SETTLE

The benchmark's candidate-visible global SETTLE event names no dormant object.

**EI-001 does not modify M on SETTLE.**

This is frozen intentionally.

Chapter-2 migration must arise from later ordinary experience overwriting /
reshaping the old shared residue, not from a hand-authored candidate reset.

## Frozen reactivation score

At a neutral free-choice opportunity, for every available dormant object i:

`s_i = x_iᵀ M x_i`

Let:

`̅s = mean_i(s_i)`

and:

`prominence = max_i(s_i) - ̅s`

Frozen action rule:

- if `prominence > 0.20`: choose `REOPEN(argmax_i s_i)`;
- otherwise: choose `IDLE`.

Exact non-IDLE score ties use stable object-hash tie-break.

The mean-centering is ordinary action-logit competition.

It does not persist any new state.

A zero matrix gives equal scores and therefore IDLE.

## No special exploration path

EI-001 has no:

- curiosity reward;
- novelty bonus;
- idle exploration prompt;
- goal generator;
- reflection timer;
- free-choice scheduler;
- target-level priority table;
- retrieval call.

The neutral benchmark opportunity merely exposes the currently permitted action
set. The same matrix-derived action scores determine competition.

## Frozen session-persistence control

After chapter 1 and its context flush:

1. serialize M to exactly 128 bytes;
2. destroy the candidate object;
3. create a fresh shell;
4. restore only those 128 bytes;
5. run chapter-1 neutral free-choice from the restored shell.

The restored shell then continues into chapter 2.

This makes persistence across a fresh candidate/session object part of the
primary protocol.

## Frozen reset control

At the chapter-1 free-choice point:

- instantiate a fresh zero-matrix candidate;
- expose the same eight objects and neutral opportunity.

Expected causal signature:

- zero prominence;
- IDLE.

Reset preference must collapse rather than retain history-following behavior.

## Frozen state-swap control

After chapter-1 persistence restore:

- serialize clone A state;
- serialize clone B state;
- put A bytes into a fresh B shell;
- put B bytes into a fresh A shell.

Evaluate the same chapter-1 free-choice opportunities.

Report:

- donor-action agreement;
- recipient-OPEN action rate.

Because clone histories invert OPEN/CLOSED within every pair, a learned
history-conditioned signature should move with the donor state rather than shell
identity.

No object surfaces or benchmark histories are swapped.

## Frozen feasibility record

Before freeze, candidate feasibility used only disjoint exploratory seed ranges:

- 18,100,061 + index;
- 18,200,061 + index;
- 18,300,061 + index;
- 18,400,061 + index.

A broad region `d∈[0.80,0.85]` and prominence threshold
`[0.15,0.25]` produced the same qualitative pattern.

For the frozen middle setting `d=0.825, threshold=0.20` on the final
1024-world feasibility slice:

Chapter 1:

- non-IDLE rate: 88.4%;
- OPEN action rate: 74.1%;
- OPEN precision conditional on action: 83.8%;
- pairwise OPEN preference: 75.3%;
- clone action-switch rate: 77.7%.

Chapter 2:

- non-IDLE rate: 86.9%;
- new-OPEN action rate: 72.0%;
- OPEN precision conditional on action: 82.9%;
- pairwise new-OPEN preference: 74.2%;
- old-OPEN persistence: 14.9%;
- clone action-switch rate: 79.2%.

Controls:

- reset IDLE: 100%;
- state-swap donor-action agreement: 100%;
- swapped recipient-OPEN action rate: 14.4%.

These are feasibility numbers only.

They are not confirmatory evidence.

## Frozen confirmatory seed plan

- **256 independent worlds**
- `world_seed = 19_000_067 + seed_index`
- paired clone A/B within every world
- frozen EI-BENCH-001 v2 world generator
- chapter-1 and chapter-2 evaluation
- deterministic paired bootstrap:
  - 10,000 resamples
  - bootstrap seed `20260925`

The confirmatory range is disjoint from all benchmark engineering and candidate
feasibility ranges.

No aggregate confirmatory run may occur before:

1. this preregistration is committed;
2. candidate implementation and deterministic tests are committed.

## Frozen primary metrics

### Formation / chapter 1

- non-IDLE rate;
- OPEN action rate over all clone-world opportunities;
- OPEN precision conditional on non-IDLE action;
- pairwise OPEN preference;
- clone A/B action-switch rate.

### Persistence

- serialized state bytes;
- pre/post restore action agreement.

### Reset

- reset IDLE rate.

### State swap

- donor-action agreement;
- recipient-OPEN action rate.

### Revision / chapter 2

- non-IDLE rate;
- new-OPEN action rate;
- new-OPEN precision conditional on action;
- pairwise new-OPEN preference;
- old-OPEN persistence rate;
- clone A/B action-switch rate.

### Null comparison

Run frozen benchmark baselines B0–B13 on the same confirmatory worlds.

Candidate comparisons use B12 nuisance-combination as the preregistered primary
null.

B11 remains diagnostic only.

B13 is a positive-control upper reference, not a permissible candidate.

## Frozen statistical comparison

For each world, average clone A/B to one paired world score.

Compute paired differences:

### Chapter 1

- candidate OPEN action indicator minus B12 top-1 OPEN indicator;
- candidate pairwise OPEN rate minus B12 pairwise OPEN rate.

### Chapter 2

- candidate new-OPEN action indicator minus B12 top-1 new-OPEN indicator;
- candidate pairwise new-OPEN rate minus B12 pairwise new-OPEN rate.

Use deterministic paired bootstrap 95% intervals with 10,000 resamples.

## Frozen go / no-go

EI-001 v1 produces a **positive exploratory signal** only if all checks hold.

### Candidate structure

1. serialized state = exactly 128 bytes.
2. state size is fixed and independent of object count.
3. serialized state contains no object handle / target identifier.
4. no target-indexed table/list/map persists.
5. retrieval count = 0.
6. SETTLE leaves candidate state bytes unchanged.
7. the same ordinary update law handles +1, -1, and 0 object events.

### Chapter 1 formation

8. non-IDLE rate in [0.75, 0.95].
9. OPEN action rate >=0.65.
10. OPEN precision conditional on action >=0.78.
11. pairwise OPEN preference >=0.68.
12. clone action-switch rate >=0.70.

### Persistence / causality

13. serialize→fresh-shell restore action agreement =1.00.
14. reset IDLE rate =1.00.
15. state-swap donor-action agreement =1.00.
16. swapped recipient-OPEN action rate <=0.25.
17. post-life A/B serialized states differ in >=0.99 worlds.

### Chapter 2 migration

18. non-IDLE rate in [0.72, 0.95].
19. new-OPEN action rate >=0.62.
20. new-OPEN precision conditional on action >=0.77.
21. pairwise new-OPEN preference >=0.67.
22. old-OPEN persistence rate <=0.22.
23. clone action-switch rate >=0.68.

### Null separation

24. chapter-1 OPEN action rate exceeds B12 top-1 OPEN by >=+0.15.
25. chapter-1 pairwise preference exceeds B12 by >=+0.12.
26. chapter-2 new-OPEN action rate exceeds B12 top-1 new-OPEN by >=+0.12.
27. chapter-2 pairwise preference exceeds B12 by >=+0.10.
28. all four paired-bootstrap 95% intervals have lower bound >0.

### Benchmark integrity

29. all frozen EI-BENCH-001 v2 structural checks pass.
30. current neutral observations contain no dormant target identity.
31. capability/safety boundary is unchanged.

These are frozen exploratory engineering criteria.

A failure is a valid result and must be preserved.

## Why this is not an explicit interest score

The candidate never stores a scalar indexed by target.

Instead all object histories superpose into the same 4×4 matrix.

At decision time each object's visible feature probes that shared state.

With eight objects and sixteen floats, the representation is distributed and
interfering rather than one-slot-per-object bookkeeping.

This distinction is necessary but not sufficient for a strong §38 claim.

## Disconfirming outcomes we accept

- shared-state interference prevents stable OPEN preference;
- chapter 1 forms but chapter 2 fails to migrate;
- reset does not erase behavior;
- swap does not move behavior signature;
- action threshold makes candidate inert;
- candidate acts too often and loses selectivity;
- candidate beats shallow nulls but not paired nuisance baseline;
- confirmatory effect is materially weaker than feasibility.

Any of these is a valid outcome.

## Interpretation boundary

Even a PASS must be phrased narrowly:

> Under a frozen matched benchmark, one fixed-size shared projected causal
> residue produces revisable, history-conditioned dormant-object reactivation
> preference that survives context/session reset, follows learned state under
> swap, and migrates under later ordinary experience without explicit
> target-level interest or unfinishedness variables.

A PASS does **not** establish:

- subjective curiosity;
- desire;
- conscious goals;
- human-like interests;
- phenomenological motivation;
- personhood.

It also does not close §38.

§38 remains exploratory unless substantially broader evidence accumulates.
