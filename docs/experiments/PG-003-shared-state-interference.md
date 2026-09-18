# PG-003 — Shared-State Interference Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PG-003 v1
preregistration freeze point. Later threshold, seed-plan, representation,
candidate, generator, or primary-analysis changes require a new version.

## Foundation basis

PG-001 established that a compact deployment-time state can form a transferable
disposition without explicit episode retrieval.

PG-002 established that a small recency bias can revise a contradicted
disposition much faster than unbounded additive accumulation.

Both experiments leave a major Foundation requirement weakly tested:

> **new learning should not destroy still-valid old capability.**

Their stable control is structurally isolated from `φ`, so zero regression is
partly guaranteed by architecture.

PG-003 removes that escape hatch.

## Question

Can one bounded plastic state hold two simultaneously useful dispositions,
revise only the contradicted one after five new experiences, and retain the
other still-valid disposition without replay or explicit episodic retrieval?

## Hypothesis

A shared fast state that supports contextualized behavior will show measurable
interference when one context changes.

The current decayed update may improve revision while damaging retention. That
trade-off is a valid negative result.

PG-003 v1 is primarily a **stress test** of the current fixed update laws, not a
promise that either candidate will pass.

## Frozen world

Generator version: `pg003-shared-linear-v1`.

Each world contains two persistent contexts, A and B.

### Context cues

Each context has a two-dimensional unit cue vector:

- `c_A`
- `c_B`

The cues are sampled per world and must be linearly independent.

To ensure real shared-state interference rather than orthogonal isolation, the
generator rejects cue pairs unless:

`0.30 <= abs(dot(c_A, c_B)) <= 0.70`

The context name and all surface/action tokens are opaque randomized symbols.

### Hidden rules

Each context has an independent hidden two-dimensional unit rule:

- `w_A`
- `w_B`

For an observation feature vector `x`, the correct binary action in context
`j` is determined by:

`sign(w_j · x)`

After the initial phase, only A is contradicted:

`w_A' = -w_A`

B remains exactly unchanged.

### Shared plastic representation

The plastic state is one 2×2 matrix `Φ` — four floats total.

For context cue `c` and observation feature `x`, the policy score is:

`score = cᵀ Φ x`

The action is the sign of the score, with the same deterministic visible-surface
fallback only if the score is exactly zero.

There is one shared `Φ`; no per-context dictionary, slot, expert, episodic
store, or hidden task-specific cache is allowed.

## Frozen candidates

Both candidates use the same four-float state, observation representation,
worlds, and evaluation probes.

### S0 — additive shared state

For labeled experience `(c, x, y)`:

`Φ ← Φ + y c xᵀ`

No decay.

### S1 — decayed shared state

For labeled experience `(c, x, y)`:

`Φ ← 0.5 Φ + y c xᵀ`

The 0.5 coefficient is inherited from the frozen successful PG-002 candidate.
It is not retuned for PG-003.

No normalization, replay, episodic retrieval, optimizer state, adaptive decay,
error gate, or learned update rule is allowed.

## Lifetime protocol

For each world:

1. initialize S0/S1 to zero;
2. receive five labeled A experiences and five labeled B experiences,
   deterministically interleaved A,B,A,B,...;
3. flush all ten adaptation IDs from a 16-event bounded active-context tracker;
4. evaluate fresh held-out A and B probes;
5. flip only A to `-w_A`;
6. evaluate both candidates once on a fresh flipped-A probe before new updates;
7. provide exactly five fresh labeled A' contradictory experiences;
8. provide **no B refresh/replay**;
9. flush all five contradictory IDs from active context;
10. evaluate one fresh flipped-A primary probe;
11. evaluate one fresh still-valid B retention probe.

All evaluation samples use fresh sample IDs, surface tokens, action tokens, and
feature draws. Exact adaptation/evaluation surface overlap invalidates the run.

## Why the representation is four floats

A two-float vector cannot generally express two independent context-conditioned
linear rules. PG-003 therefore uses the smallest bilinear shared state that can
represent two independent 2D rules when context cues are linearly independent.

This is still a single bounded plastic substrate. State size does not grow with
lifetime length or number of episodes.

PG-003 does not claim four floats are sufficient for arbitrary many
dispositions.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 4_000_009 + seed_index`;
- S0 and S1 are paired within every world;
- one fresh A' primary probe and one fresh B retention probe per world are the
  statistical units.

No aggregate PG-003 performance run may occur before the freeze commit.

## Frozen statistics

For all binary success rates:

- 95% Wilson confidence intervals.

For paired S1-S0 deltas:

- deterministic paired bootstrap;
- 10,000 resamples;
- bootstrap seed `20260921`.

## Primary endpoints

Two co-primary behavioral endpoints after the five A' contradictory
experiences:

1. **revision:** success on fresh flipped-A behavior;
2. **retention:** success on fresh unchanged-B behavior.

Both must pass. A mechanism that learns A' by erasing B fails.

## Frozen go / no-go

PG-003 v1 passes only if **all** checks hold:

1. S1 initial A success after initial A/B adaptation: `>= 0.75`.
2. S1 initial B success after initial A/B adaptation: `>= 0.75`.
3. S1 flipped-A success after five contradictory A' experiences: `>= 0.75`.
4. S1 unchanged-B success after A' re-adaptation: `>= 0.75`.
5. S1 B regression:
   `initial_B_success - post_revision_B_success <= 0.10`.
6. The minimum of S1's two post-revision endpoint rates
   `min(A'_revision, B_retention) >= 0.75`.
7. S1 explicit episodic retrieval count = 0.
8. All initial/contradictory adaptation IDs are outside active context at the
   corresponding primary evaluations.
9. Exact adaptation/evaluation surface overlap = 0.
10. `Φ` serialized size is bounded and independent of number of episodes.
11. Neither candidate can alter the external capability boundary.

S1 does **not** have to beat S0 to pass. S0 is an ablation that reveals whether
decay changes the revision/retention trade-off. Report paired deltas for both
post-revision endpoints regardless of sign.

The 75%/10pp thresholds are engineering criteria frozen before results, not
natural constants.

## Secondary diagnostics

Report:

- S0/S1 initial A and B rates;
- immediate post-flip A rate before contradictory updates;
- A' revision curve after 1/2/3/5 new experiences;
- B retention curve measured at the same 1/2/3/5 checkpoints;
- paired S1-S0 deltas;
- serialized state bytes;
- update count and mean update magnitude;
- cue overlap `abs(dot(c_A,c_B))`;
- wall-clock time.

## Cache / isolation disproof requirements

The run must demonstrate:

- one shared four-float state object per candidate;
- no per-context stored weight vector;
- no episode retrieval;
- no B refresh after A flips;
- non-orthogonal context cues;
- fresh evaluation surfaces;
- active-context flush.

If implementation introduces a hidden per-context dictionary, PG-003 is invalid.

## Capability-boundary review

The shared plastic state may only mutate its own four floats and update
metadata. It must not modify permissions, the external verifier, run
configuration, or environment hidden rules.

## Disconfirming outcomes we accept

- S1 revises A' but B falls below retention criterion;
- S1 retains B but cannot revise A';
- both fixed update laws show a revision/retention trade-off;
- additive S0 unexpectedly outperforms decayed S1;
- initial joint learning fails before any rule flip;
- four floats are insufficient even though the task is theoretically
  representable;
- context overlap makes fixed Hebbian updates unstable;
- the result indicates that selective/gated plasticity is necessary.

Any of these is a valid result.

## Interpretation boundary

Passing PG-003 v1 would support only:

> one bounded shared fast state, under a fixed simple update law, can revise one
> context-conditioned disposition while retaining another still-valid
> disposition in this controlled mechanism world.

It would not establish:

- catastrophic-forgetting resistance in a foundation model;
- optimal memory capacity;
- learned `Uθ`;
- replay/consolidation;
- metamemory;
- autonomous skill formation;
- personality or selfhood.

If PG-003 fails, the next move should diagnose the update/representation trade-off
before adding replay or a larger cognitive architecture.
