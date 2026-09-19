# EI-002 — Completed-Work Interference Persistence result v1

Status: **NO-GO — unchanged EI-001 fails long-lived interference robustness**

Result date: 2026-09-19

Preregistration freeze:

- commit: `bdd6111`
- file: `EI-002-interference-persistence.md`

Implementation freeze:

- commit: `3bf29a2`
- full revision in manifest:
  `3bf29a212fd0feb0a1058090f474e249f78585f3`

Raw local confirmatory artifacts:

- `runs/ei002-confirmatory-v1/`

Candidate under test:

- unchanged EI-001 Projected Causal Residue;
- 4×4 shared matrix;
- 128 bytes;
- `d=0.825`;
- prominence threshold `0.20`;
- zero retrieval.

No EI-001 parameter or update law changed.

## Frozen protocol

- 128 independent worlds;
- paired clone A/B per world;
- `world_seed = 21_000_097 + seed_index`;
- 64 nuisance objects per world;
- nuisance objects share the same dense unit feature geometry as dormant objects;
- every nuisance microepisode is one completed `(+1,-1)` relation on one
  nuisance feature;
- nuisance objects never enter the dormant-object choice set;
- checkpoints at 0, 64, 256, 1,024, 4,096, and 16,384 nuisance events.

The inert control advances through the same checkpoint schedule without writing
to the candidate state.

## Formal result

| nuisance events | non-IDLE | OPEN action | conditional precision | pairwise OPEN | pairwise excess retained |
|---:|---:|---:|---:|---:|---:|
| 0 | **86.72%** | **72.66%** | **83.78%** | **76.46%** | 100% |
| 64 | **30.47%** | **25.78%** | **84.62%** | **71.97%** | 83.0% |
| 256 | **0.00%** | **0.00%** | n/a | **63.77%** | 52.0% |
| 1,024 | 0.00% | 0.00% | n/a | **57.81%** | 29.5% |
| 4,096 | 0.00% | 0.00% | n/a | **57.62%** | 28.8% |
| 16,384 | 0.00% | 0.00% | n/a | **50.68%** | 2.6% |

The action-level preference fails before the ranking-level trace is fully gone.

At 256 nuisance events the candidate still weakly ranks OPEN objects above
CLOSED ones, but prominence has collapsed below the frozen action threshold in
every clone opportunity.

By 16,384 events the ranking signal itself is effectively gone.

## Inert control

Across every checkpoint:

- inert action agreement with checkpoint 0: **100%**;
- inert serialized state unchanged: **100%**;
- inert state size: 128 bytes.

Therefore the loss is caused by plastic interference, not by elapsed virtual
time, repeated evaluation, serialization, or checkpoint bookkeeping.

## Frozen gate verdict

Seven preregistered checks fail:

- 64-event non-IDLE >=0.55;
- 64-event OPEN action >=0.45;
- 256-event action retention >=0.50;
- 256-event OPEN precision >=0.70 because there are no actions;
- 4,096-event action retention >=0.25;
- 16,384-event pairwise-excess retention >=0.20;
- 16,384-event pairwise OPEN >=0.54.

All initial-replication and structural-integrity checks pass.

**EI-002 v1 verdict: NO-GO.**

## Exact dynamical explanation

The NO-GO is not merely empirical noise.

For one unit feature direction, EI-001's scalar addressed score obeys:

`p' = d p + δ`

for repeated exactly addressed events.

A completed nuisance microepisode is:

`+1, -1`

Therefore after one completed microepisode:

`p₂ = d(dp + 1) - 1 = d²p + d - 1`

The fixed point satisfies:

`p* = d²p* + d - 1`

so:

`p* = -1/(1+d)`

With frozen `d=0.825`:

`p* = -0.547945205479452`

Under broad approximately isotropic nuisance coverage, the shared matrix tends
toward:

`M* ≈ p* I`

For a 4×4 matrix, the expected Frobenius norm is therefore:

`||M*||F = 2/(1+d) = 1.095890410958904`

The formal 16,384-event result is exactly:

- mean Frobenius norm: **1.095890410958904**
- absolute error from the isotropic prediction: **0**
- mean score standard deviation across dormant objects:
  **1.03×10⁻¹⁶**

For unit dormant features:

`xᵀM*x = p*`

for every direction.

All dormant-object logits become equal.

Because EI-001 acts only when top score exceeds the mean by more than 0.20:

`prominence → 0`

and the candidate deterministically IDLEs.

This is a structural attractor of the frozen update law, not a random
catastrophic-forgetting accident.

## Scientific interpretation

EI-001 remains a valid positive result for formation, causal state dependence,
session persistence, and revision in its controlled benchmark.

EI-002 establishes a stronger boundary:

> The same projected shared residue does not consolidate a disposition against
> ongoing completed unrelated learning. Ordinary plastic experience drives the
> state toward an isotropic completed-work attractor and erases behaviorally
> useful anisotropy.

Therefore EI-001 should not be interpreted as evidence for long-lived
interest-like behavior during continued learning.

## What not to do next

Do not repair this result by adding:

- `interest_memory[target]`;
- a protected target list;
- a scheduler that periodically refreshes old interests;
- special replay only for interest objects;
- a lower action threshold.

Lowering the threshold would not solve the 16,384-event result because the
pairwise ranking itself converges to chance.

## Mechanistic next question

The next candidate should change **fundamental persistence dynamics**, not add a
semantic interest module.

Reasonable research directions include:

- multi-timescale consolidation;
- slow/fast shared state with generic transfer;
- metaplasticity;
- learned update selectivity;
- protection of stable anisotropic components;
- consolidation based on repeated recurrence rather than target identity.

Any repair should first be tested on EI-002 unchanged.

§38 remains OPEN / exploratory.
