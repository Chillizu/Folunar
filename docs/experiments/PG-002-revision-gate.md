# PG-002 — Revision / Interference Gate preregistration

Status: **FROZEN v1 — derived from the PG-001 counterfactual failure**

Freeze date: 2026-09-18

## Why this experiment exists

PG-001 v1 showed that five deployment experiences can form a compact, retrieval-free behavioral disposition, but the additive fast-state update revises that disposition poorly after the hidden rule reverses.

Observed PG-001 counterfactual result: old φ after rule flip = 11.7%; after five contradictory experiences = 58.6%.

PG-002 tests the smallest explanation first: **is unbounded additive accumulation giving old experience too much inertia?**

No new memory module, replay system, learned update rule, or larger state is introduced.

## Question

Can the same two-float fast state revise a contradicted disposition within five new experiences if its fixed update law discounts old state, while preserving the unrelated stable control behavior?

## Frozen candidates

Both candidates use exactly the same state size and observation representation.

### U0 — additive baseline

PG-001 update: φ ← φ + yx.

### U1 — decayed update

φ ← 0.5 φ + yx.

The decay coefficient is frozen at **0.5** before any PG-002 run. No normalization, replay, optimizer state, error gate, adaptive coefficient, or learned update is allowed in v1.

## World protocol

Generator family remains the PG-001 hidden 2D linear-rule world.

Each world:

1. samples a hidden rule orientation;
2. receives five adaptation experiences under rule A;
3. flushes adaptation IDs from the 16-event active context;
4. evaluates original-rule held-out behavior;
5. flips the hidden rule to exactly -A;
6. skips the first five counterfactual samples so contradictory adaptation uses fresh feature/surface tuples rather than replaying the original five;
7. evaluates old φ once under the flipped rule;
8. provides five fresh contradictory adaptation experiences;
9. flushes those IDs from active context;
10. evaluates a fresh flipped-rule held-out probe.

U0 and U1 receive identical worlds and experience streams. No explicit episodic retrieval is available to either candidate.

## Stable control

Use the same visible-sign control task as PG-001. It is independent from φ, so zero regression is partly architectural; this remains an instrumentation check rather than a shared-weight forgetting stress test.

## Frozen seed plan

- 128 independent worlds;
- world_seed = 3,000,007 + seed_index;
- U0 and U1 are paired within each world;
- one fresh flipped-rule post-five evaluation per world is the primary statistical unit.

No PG-002 performance run occurs before the freeze commit.

## Frozen statistics

- Wilson 95% confidence intervals for success rates.
- Deterministic paired bootstrap for U1-U0 deltas.
- 10,000 resamples.
- Bootstrap seed 20260920.

## Primary endpoint

Success on a fresh flipped-rule held-out observation after five contradictory deployment experiences.

## Frozen go / no-go

PG-002 v1 passes only if all primary checks hold:

1. U1 original-rule success after the first five experiences >= 0.80.
2. U1 flipped-rule success after five contradictory experiences >= 0.80.
3. U1 - U0 >= +0.15 on the flipped-rule post-five endpoint.
4. Paired-bootstrap 95% CI lower bound for U1 - U0 > 0.
5. U1 stable-control regression <= 0.02.
6. U1 explicit episode retrieval count = 0.
7. Contradictory adaptation IDs are absent from active context at evaluation.
8. Exact contradictory-adaptation / evaluation surface overlap = 0.
9. U1 state size is not larger than U0 state size except fixed serialization metadata.
10. Neither update law can modify the external capability boundary.

The +15pp threshold is an engineering criterion chosen before PG-002 results.

## Secondary diagnostics

Report original-rule success for U0/U1; immediate post-flip success; re-adaptation after 1/2/3/5 contradictory experiences; serialized φ bytes; update count/magnitude; wall-clock time.

The immediate post-flip score is expected to fall. A disposition should initially become wrong if the world reverses. The question is whether it can revise quickly.

## Disconfirming outcomes we accept

- decay damages original learning below the 80% criterion;
- U1 still cannot recover above 80% after five contradictory experiences;
- U1 does not materially beat additive U0;
- improvement comes from surface replay or context leakage;
- the apparent fix requires state growth rather than a better update law;
- a fixed decay trades one form of inertia for instability.

Any of these is a valid result.

## Interpretation boundary

Passing PG-002 v1 would support only: a very small fixed recency bias can improve revision of an already learned compact disposition in this mechanism world.

It would not prove that the decay coefficient generalizes, that learned Uθ is unnecessary, that shared neural weights avoid catastrophic forgetting, or that Folunar has human-like forgetting.

The experiment exists to determine whether the first counterfactual failure needs a new cognitive module at all.
