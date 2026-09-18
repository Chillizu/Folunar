# PG-006 — Plasticity Closure Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PG-006 v1
preregistration freeze point. Later threshold, seed-plan, generator,
representation, baseline, or primary-analysis changes require a new version.

## Why this experiment exists

PG-005 passed a frozen shared-state revision/retention gate with the final S3
error-gated projected update law.

The subsequent Plasticity closure audit found three still-open requirements from
`FOUNDATION.md` §30:

1. direct session restore of the final S3 candidate;
2. cross-task / held-out-context transfer;
3. an explicit environment swap stronger than fresh opaque surface tokens.

PG-006 does **not** attempt to improve S3. It freezes the PG-005 mechanism and
asks whether the same four-float state survives those missing tests.

## Frozen candidate

The only learned candidate is the unchanged PG-005 S3 update law.

Given current observation `(c,x)` and supervised label `y`:

- if the pre-update S3 prediction is wrong:

  `Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`

- if the pre-update prediction is correct:

  `Φ ← Φ + y c xᵀ`

Frozen properties:

- `d = 0.5`;
- one shared 2×2 matrix / four floats;
- fixed 40-byte serialization;
- no replay;
- no episodic retrieval;
- no learned gate;
- no optimizer state;
- no per-context persistent slot.

No S3 hyperparameter may be tuned in PG-006.

## Frozen latent task family

Each world samples one hidden orthogonal 2×2 matrix `M*`.

For a unit context cue `c` and unit feature vector `x`, the correct action
index is determined by:

`sign(cᵀ M* x)`

This creates a shared latent relation across contexts rather than three
independent hidden rules.

The contexts are:

- A: `c_A = [1, 0]`;
- B: `c_B = [0, 1]`;
- C: `c_C = [1/sqrt(2), 1/sqrt(2)]`.

Only A and B are available during adaptation. **C is never labeled or updated
before the transfer evaluation.**

The hidden `M*` is a uniformly sampled 2D rotation with an independent frozen
reflection bit. This keeps the latent mapping norm-preserving and avoids
ill-conditioned worlds.

## Frozen environment swap

PG-006 uses two explicitly different observation environments.

### E0 — adaptation environment

A/B adaptation features are drawn from the 16-point angular grid:

`angle_k = 2πk / 16`, for `k = 0..15`.

Each context receives exactly five labeled experiences, sampled without
replacement from E0's grid.

All context tokens, action tokens, surface tokens, and sample IDs use an E0
namespace.

### E1 — transfer environment

No learning occurs in E1.

Evaluation features use the disjoint interleaved grid:

`angle_k = 2π(k + 1/2) / 16`, for `k = 0..15`.

Thus exact feature vectors used for E1 evaluation never occur during E0
adaptation.

E1 independently regenerates:

- context tokens;
- action tokens;
- surface tokens;
- sample IDs.

The latent `M*` and mathematical context cues remain the same. The swap tests
whether the acquired disposition survives a new observation environment while
the causal relation stays valid.

Every world evaluates **all 16 E1 directions** for A, B, and held-out C.

## Frozen references

### Z0 — zero-state reference

A fresh zero S3 state receives no adaptation and is evaluated on the same E1
probes.

This estimates the visible-surface deterministic fallback baseline.

### K0 — exact-context disposition cache

K0 is an explicit cache-like reference.

During E0 it maintains separate two-float additive dispositions for exactly the
A and B context cues. It stores no raw episodes.

At evaluation:

- an exactly previously observed cue may use its slot;
- an unseen cue has no slot and must use the same deterministic visible-surface
  fallback as Z0.

Because C is never seen during adaptation, K0 cannot interpolate a new C
disposition from A/B.

K0 is a disproof reference, not a proposed Folunar mechanism.

### S3 — shared transferable state

S3 receives the same A/B E0 experiences but compresses them into its single
shared four-float Φ.

## Frozen session-restore test

After E0 adaptation and before any E1 evaluation:

1. serialize S3 to its fixed 40-byte payload;
2. construct a fresh S3 object representing a fresh session;
3. restore only the four weights and update counter from that payload;
4. evaluate original S3 and restored S3 on the identical complete E1 probe set.

The restored object receives no adaptation and no access to the original object.

Restore must preserve the payload exactly and produce identical actions on all
A/B/C E1 probes.

## Frozen active-context boundary

- active-context capacity: 16 sample IDs;
- after the ten E0 adaptation experiences, inject 64 non-learning E0 distractor
  sample IDs;
- all adaptation IDs must be absent before any E1 primary evaluation.

The distractors do not update S3, Z0, or K0.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 7_000_019 + seed_index`;
- Z0, K0, S3, and restored-S3 are paired within every world;
- each world contributes 16 E1 probes per context.

No aggregate PG-006 performance run may occur before the freeze commit.

## Frozen statistics

Primary success rates are computed over all 2048 C probes
(`128 worlds × 16 directions`) for readability.

For uncertainty and paired comparisons, the independent unit is the **world**:

- compute each world's 16-probe C accuracy;
- deterministic paired bootstrap over the 128 world accuracies;
- 10,000 resamples;
- bootstrap seed `20260924`.

Wilson intervals may additionally be reported for pooled binary rates but are
secondary because probes within a world share `M*` and state.

## Frozen go / no-go

PG-006 v1 passes only if all checks hold:

1. S3 E1 A success >= 0.75.
2. S3 E1 B success >= 0.75.
3. S3 zero-shot held-out C success >= 0.70.
4. S3 C exceeds Z0 C by >= +0.15 absolute.
5. Paired-bootstrap 95% CI lower bound for S3-C minus Z0-C > 0.
6. S3 C exceeds K0 C by >= +0.15 absolute.
7. Paired-bootstrap 95% CI lower bound for S3-C minus K0-C > 0.
8. Restored S3 action agreement with original S3 across all E1 A/B/C probes
   = 1.00.
9. Restored S3 C success-rate difference from original S3 = 0.
10. S3 serialized payload after restore round-trip is byte-identical.
11. S3 explicit episodic retrieval count = 0.
12. Every E0 adaptation ID is outside active context before E1 evaluation.
13. Exact E0/E1 feature-vector overlap = 0.
14. Exact E0/E1 surface tuple overlap = 0.
15. C receives zero labeled adaptation experiences before primary evaluation.
16. S3 state remains exactly four floats / 40 serialized bytes.
17. Neither S3 nor restore can alter the external capability boundary.

The 75%, 70%, and +15pp thresholds are engineering criteria frozen before
results.

## Secondary diagnostics

Report:

- pooled and per-world E1 accuracy for A/B/C;
- Z0/K0/S3 C comparison;
- paired bootstrap intervals;
- S3 A/B/C margin distribution if useful;
- S3 error-gate trigger count during E0 adaptation;
- E0 adaptation success before each update;
- restored-state action agreement by context;
- state bytes and update count;
- exact feature/surface overlap checks;
- wall-clock time.

## Mechanism audit

Implementation tests must directly verify:

1. E0 and E1 feature grids are disjoint;
2. C is absent from adaptation;
3. K0 falls back on unseen C rather than creating a slot;
4. S3 restore creates a fresh object with byte-identical serialized state;
5. original/restored S3 actions agree on deterministic probes;
6. S3 update law and `d = 0.5` are imported unchanged from PG-005.

## Capability-boundary review

PG-006 may mutate only the S3 four-float state and update counter during E0
adaptation.

The environment generator, verifier, permission boundary, hidden `M*`,
evaluation targets, and frozen run configuration are immutable to the
candidate.

## Disconfirming outcomes we accept

- S3 learns A/B but fails unseen C;
- S3 beats zero state but not an exact-context cache by the frozen margin;
- environment swap exposes dependence on E0 feature support;
- S3 restore is not action-identical;
- transfer succeeds only in a subset of hidden matrices;
- the four-float state represents context-specific dispositions rather than a
  transferable relation.

Any of these is a valid result.

## Interpretation boundary

Passing PG-006 v1 would support only:

> in this controlled mechanism world, the unchanged PG-005 four-float state can
> learn from A/B, transfer zero-shot to a structurally related unseen C under a
> disjoint observation environment, and survive an explicit session restore.

Together with PG-001–PG-005, that would satisfy the current
`FOUNDATION.md` §30 **mechanism-track** closure checklist as presently
specified.

It would not establish:

- foundation-model-scale continual learning;
- learned `Uθ`;
- arbitrary out-of-distribution generalization;
- robust many-task continual learning;
- a complete Memory Gate;
- Metamemory;
- autonomy, personality, or selfhood.

A PASS may justify moving the **mechanism-track research sequence** to a
Metamemory preregistration, while keeping scale-up and ecological validation as
separate open work.
