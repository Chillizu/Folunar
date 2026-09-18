# PG-004 — Selective Projected Plasticity Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PG-004 v1
preregistration freeze point. Later threshold, seed-plan, representation,
candidate, generator, or primary-analysis changes require a new version.

## Why this experiment exists

PG-003 produced a decisive shared-state interference No-Go.

The globally decayed shared state relearned the contradicted A disposition
quickly, but damaged still-valid B:

- revised A: 82.0%
- retained B: 53.9%
- B regression: 28.1pp

The failure mechanism is simple: every A update multiplies **all** of Φ by 0.5,
so even components unrelated to the current context become labile.

PG-004 tests the smallest next hypothesis:

> Can decay be localized to the state component addressed by the current
> context cue, while keeping one shared bounded matrix?

No replay, episodic memory, per-context slot, larger state, optimizer state,
error gate, or learned update network is introduced.

## Frozen world

PG-004 reuses the PG-003 generator family and lifetime protocol:

- generator family: `pg003-shared-linear-v1`;
- one shared 2×2 matrix / four floats;
- two persistent contexts A and B;
- non-orthogonal context cues with
  `0.30 <= abs(dot(c_A,c_B)) <= 0.70`;
- independent hidden A/B linear rules;
- five A + five B initial experiences, interleaved;
- active-context flush;
- flip only A;
- five fresh contradictory A' experiences;
- **no B refresh or replay**;
- active-context flush;
- fresh A' revision and B retention probes.

PG-004 uses new independent world seeds rather than reusing the PG-003
confirmatory worlds.

## Frozen candidates

Both candidates use exactly the same four-float matrix Φ and receive identical
experience streams.

### S1 — global decay baseline

Frozen PG-003 candidate:

`Φ ← 0.5 Φ + y c xᵀ`

### S2 — context-projected decay

Frozen PG-004 candidate:

`Φ ← Φ - (1-d)(c cᵀ)Φ + y c xᵀ`

with:

`d = 0.5`

and unit context cue `c`.

Interpretation:

- `c cᵀ` projects onto the row-space direction selected by the current context;
- only that projected component receives decay;
- the orthogonal row-space component is not globally faded;
- the experience update itself remains the same rank-1 Hebbian term
  `y c xᵀ`.

This is still one shared matrix. The candidate may not create a dictionary,
context-indexed slot, expert, or additional persistent state.

## Why this is not a hidden per-context memory

S2 stores only Φ and update metadata.

It does **not** retain:

- context IDs;
- a map from context to weights;
- episode lists;
- replay buffers;
- per-context decay coefficients.

The current context cue is part of the present observation and only determines
which direction of the shared state receives decay pressure.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 5_000_011 + seed_index`;
- S1 and S2 are paired within every world;
- one fresh A' primary probe and one fresh B retention probe per world.

No aggregate PG-004 performance run may occur before the freeze commit.

## Frozen statistics

For binary rates:

- 95% Wilson intervals.

For paired S2-S1 comparisons:

- deterministic paired bootstrap;
- 10,000 resamples;
- bootstrap seed `20260922`.

Define per-world **joint post-revision success** as:

`J = 1[A'_correct AND B_correct]`

The paired bootstrap primary comparison uses S2-J versus S1-J.

## Co-primary endpoints

After five A' contradictory experiences:

1. A' revision success;
2. unchanged-B retention success.

Both must remain useful. A mechanism that preserves B but cannot revise A fails;
a mechanism that revises A by erasing B also fails.

## Frozen go / no-go

PG-004 v1 passes only if all checks hold:

1. S2 initial A success >= 0.75.
2. S2 initial B success >= 0.75.
3. S2 post-revision A' success >= 0.75.
4. S2 post-revision B success >= 0.75.
5. S2 B regression
   `initial_B - post_B <= 0.10`.
6. `min(S2_post_A', S2_post_B) >= 0.75`.
7. S2 joint post-revision success >= 0.60.
8. S2 joint success exceeds S1 by >= +0.10 absolute.
9. Paired-bootstrap 95% CI lower bound for S2-J minus S1-J > 0.
10. S2 explicit episodic retrieval count = 0.
11. Initial and contradictory adaptation IDs are outside active context at
    their primary evaluations.
12. Exact adaptation/evaluation surface overlap = 0.
13. S1 and S2 serialized state size are identical and fixed.
14. Neither candidate can alter the external capability boundary.

The 75%, 60%, 10pp, and 10pp-regression thresholds are engineering criteria
frozen before results.

## Secondary diagnostics

Report:

- S1/S2 initial A/B success;
- immediate post-flip A success;
- A' revision curve after 1/2/3/5 contradictory experiences;
- B retention curve at 1/2/3/5;
- per-world joint-success curve;
- S2-S1 deltas on A, B, and joint success;
- cue-overlap distribution;
- serialized state bytes;
- update count and mean update magnitude;
- wall-clock time.

## Mechanism audit

The implementation must include a direct unit test that, for an axis-aligned
context cue `c = [1,0]`, the projected-decay term does not decay the orthogonal
second row of Φ.

That test verifies the intended mathematical distinction from global decay.

## Capability-boundary review

S2 may mutate only:

- the four floats of Φ;
- its update counter/checkpoint metadata.

It must not modify permissions, world hidden rules, evaluation targets, run
configuration, or the external verifier.

## Disconfirming outcomes we accept

- S2 still forgets B beyond the frozen tolerance;
- S2 preserves B but loses A revision speed;
- S2 fails initial joint learning;
- S2 joint success does not materially beat global decay;
- non-orthogonal cue overlap still causes too much cross-talk;
- projected decay merely shifts the interference trade-off;
- a context-selective update is insufficient and a richer update law is needed.

Any of these is a valid result.

## Interpretation boundary

Passing PG-004 v1 would support only:

> a context-selective fixed update law can improve the revision/retention
> trade-off of one bounded shared plastic matrix in this controlled mechanism
> world.

It would not establish:

- shared-weight continual learning at foundation-model scale;
- learned Uθ;
- replay/consolidation;
- optimal context representation;
- metamemory;
- autonomy, personality, or selfhood.

If PG-004 fails, diagnose representation/update interference before adding
replay or increasing cognitive architecture.
