# PG-005 — Error-Gated Projected Plasticity preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PG-005 v1
preregistration freeze point. Later threshold, seed-plan, representation,
candidate, generator, or primary-analysis changes require a new version.

## Why this experiment exists

PG-004 localized decay to the row-space direction addressed by the current
context cue and materially improved the revision/retention trade-off, but it
still missed the frozen gate:

- revised A': 78.9%;
- retained B: 71.9%;
- B regression: 13.3pp;
- joint A' AND B success: 57.8%.

The remaining failure is narrower than PG-003. Projected decay still makes the
addressed shared-state component labile on **every** labeled experience,
including experiences that the current disposition already predicts correctly.

PG-005 tests the smallest next hypothesis:

> Can the same projected decay become selective enough if lability is triggered
> only by an actual pre-update prediction error?

No replay, episodic memory, context-indexed slot, larger state, tuned decay,
optimizer state, surprise threshold, learned gate, or learned update network is
introduced.

## Frozen world

PG-005 reuses the PG-003/PG-004 generator family and lifetime protocol:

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

PG-005 uses new independent world seeds rather than reusing PG-003 or PG-004
confirmatory worlds.

## Frozen candidates

Both candidates use exactly the same four-float matrix Φ, the same
`d = 0.5`, and receive identical experience streams.

### S2 — unconditional context-projected decay baseline

Frozen PG-004 candidate:

`Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`

on every labeled experience.

### S3 — error-gated context-projected decay

Before any update, S3 predicts the action using the current Φ and current
observation.

If that **pre-update prediction is wrong**:

`Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`

If that **pre-update prediction is correct**:

`Φ ← Φ + y c xᵀ`

The prediction/error comparison is made only after the external world supplies
the label for the current experience. It uses no future information.

At exactly zero score, the inherited deterministic fallback action defines the
pre-update prediction, exactly as in S0/S1/S2.

## Why this is still one bounded shared state

S3 persists only the same four floats of Φ plus the inherited update counter.

It does **not** retain:

- context IDs;
- per-context weights;
- an error history;
- episode lists;
- replay buffers;
- a learned threshold;
- a learned gating network;
- per-context decay coefficients.

Whether decay fires is recomputed from the current observation, current Φ, and
the current supervised label. The gate itself has no persistent memory.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 6_000_013 + seed_index`;
- S2 and S3 are paired within every world;
- one fresh A' primary probe and one fresh B retention probe per world.

No aggregate PG-005 performance run may occur before the freeze commit.

## Frozen statistics

For binary rates:

- 95% Wilson intervals.

For paired S3-S2 comparisons:

- deterministic paired bootstrap;
- 10,000 resamples;
- bootstrap seed `20260923`.

Define per-world **joint post-revision success** as:

`J = 1[A'_correct AND B_correct]`

The primary paired comparison uses S3-J versus S2-J.

## Co-primary endpoints

After five A' contradictory experiences:

1. A' revision success;
2. unchanged-B retention success.

A candidate fails if it preserves B by refusing to revise A, or revises A by
erasing B.

## Frozen go / no-go

PG-005 v1 passes only if all checks hold:

1. S3 initial A success >= 0.75.
2. S3 initial B success >= 0.75.
3. S3 post-revision A' success >= 0.75.
4. S3 post-revision B success >= 0.75.
5. S3 B regression
   `initial_B - post_B <= 0.10`.
6. `min(S3_post_A', S3_post_B) >= 0.75`.
7. S3 joint post-revision success >= 0.60.
8. S3 joint success exceeds S2 by >= +0.05 absolute.
9. Paired-bootstrap 95% CI lower bound for S3-J minus S2-J > 0.
10. S3 explicit episodic retrieval count = 0.
11. Initial and contradictory adaptation IDs are outside active context at
    their primary evaluations.
12. Exact adaptation/evaluation surface overlap = 0.
13. S2 and S3 serialized state size are identical and fixed.
14. Across the complete confirmatory run, the S3 error gate fires at least once
    and fewer times than the total number of S3 updates.
15. Neither candidate can alter the external capability boundary.

The 75%, 60%, 5pp, and 10pp-regression thresholds are engineering criteria
frozen before results. The +5pp paired criterion is deliberately smaller than
PG-004's +10pp S2-vs-S1 criterion because PG-005 begins from a near-miss
baseline; the absolute gate still must be passed.

## Secondary diagnostics

Report:

- S2/S3 initial A/B success;
- immediate post-flip A success;
- A' revision curve after 1/2/3/5 contradictory experiences;
- B retention curve at 1/2/3/5;
- per-world joint-success curve;
- S3-S2 deltas on A, B, and joint success;
- total S3 error-gate trigger count and trigger fraction;
- trigger fraction during initial learning versus contradictory A' learning;
- cue-overlap distribution;
- serialized state bytes;
- update count and mean update magnitude;
- wall-clock time.

## Mechanism audit

The implementation must include direct unit tests showing that, with an
axis-aligned context cue `c = [1,0]`:

1. a **correct** pre-update prediction receives the rank-1 update without
   projected decay;
2. an **incorrect** pre-update prediction receives projected decay before the
   same rank-1 update;
3. neither case decays the orthogonal second row of Φ.

The implementation must also show that S2 and S3 serialize to the same fixed
40-byte state representation.

## Capability-boundary review

S3 may mutate only:

- the four floats of Φ;
- its inherited update counter/checkpoint metadata.

It must not modify permissions, world hidden rules, evaluation targets, run
configuration, or the external verifier.

Diagnostic gate counts are runner-side measurements, not persisted cognitive
state.

## Disconfirming outcomes we accept

- error gating preserves B but slows A revision below threshold;
- error gating does not materially improve joint success over S2;
- non-orthogonal cue overlap still causes too much cross-talk when errors occur;
- correct-prediction Hebbian updates themselves accumulate harmful interference;
- the gate fires too rarely or too often to improve the trade-off;
- a fixed one-bit correctness gate is insufficient and a richer bounded update
  law is needed.

Any of these is a valid result.

## Interpretation boundary

Passing PG-005 v1 would support only:

> in this controlled shared-state mechanism world, a fixed update law can use
> current prediction error as a lability signal to improve the
> revision/retention trade-off without adding memory capacity or replay.

It would not establish:

- a complete catastrophic-forgetting solution;
- foundation-model-scale continual learning;
- learned Uθ;
- replay or consolidation;
- optimal context geometry;
- optimal error/surprise signals;
- metamemory;
- autonomy, personality, or selfhood.

If PG-005 fails, diagnose whether the remaining problem is unbounded Hebbian
accumulation or cue overlap before adding replay or architectural memory.
