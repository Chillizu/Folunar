# INT-001 — Slow Thinking to Learned Intuition preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-19

The first Git commit containing this frozen status is the INT-001 v1
preregistration freeze point. Any later change to thresholds, recurrent
dynamics, evidence noise, plastic-state contribution, seed plan, training
budget, or primary metrics requires a new version.

## Why this experiment exists

`FOUNDATION.md` §37 asks whether repeated experience can reduce the amount of
internal computation needed for the same task family without introducing a
hand-authored fast model, router, or compile-to-reflex path.

Forbidden explanatory shortcuts:

- separate fast model;
- separate slow model;
- router;
- answer cache;
- episodic lookup;
- explicit `compile_to_reflex()`;
- per-instance shortcut table.

The candidate must use one recurrent decision dynamic throughout life.

## Frozen task family

Each world samples one hidden 2D linear relation.

Observation:

- one opaque unit-vector feature `x`;
- one fixed context cue `c=[1,0]`;
- two randomized action surface strings.

Correct action is the sign of the hidden linear relation applied to `x`.

Training and evaluation feature vectors are disjoint.

Surface strings never repeat.

## Frozen persistent state

Reuse the unchanged PG-005
`ErrorGatedProjectedFastMatrix` S3 mechanism.

The candidate persists only:

- the inherited 2×2 four-float matrix Φ;
- inherited update counter;
- fixed 40-byte serialization.

No new intuition state is added.

## Frozen recurrent decision dynamic

Every decision, before and after learning, uses the same accumulator.

Initial hidden accumulator:

`h_0 = 0`

At recurrent step `t`:

`h_t = h_{t-1} + e_t + β tanh(s_φ(x)/8)`

where:

- `e_t` is one slow micro-evidence sample;
- `s_φ(x)` is the ordinary S3 score for the observation;
- `β = 0.35`.

The micro-evidence distribution is:

`e_t ~ Normal(y × 0.26, 1.0)`

where `y∈{-1,+1}` is the correct latent decision sign.

This synthetic evidence represents repeated expensive internal computation over
the same observation.

Stop when:

`|h_t| >= 3.0`

or after 64 recurrent steps.

Decision is the sign of the final accumulator.

The recurrent equation, stopping threshold, evidence distribution, and maximum
step count never change during the experiment.

At initialization `Φ=0`, so the learned-state drift term is exactly zero.

Experience may only change Φ through the inherited S3 update law.

## Frozen computation accounting

For every decision report:

- internal recurrent steps;
- active micro-evidence tokens consumed;
- persistent-memory retrieval count;
- wall-clock decision time;
- correctness.

Accounting definitions:

- one recurrent step = one internal compute unit;
- one micro-evidence sample = one active-context token;
- retrieval count is always zero in INT-001;
- no external memory access is available.

Thus any reduction in steps also reduces active-token compute one-for-one.

Wall-clock is secondary because this Python mechanism is very small.

## Frozen conditions

### I0 — deliberation-only frozen state

Uses the exact recurrent equation with Φ permanently zero.

Receives the same observations and micro-evidence streams as I1.

Never updates S3.

### I1 — plastic recurrent candidate

Starts from the same zero Φ.

For each of 80 labeled lifetime experiences:

1. solve using the frozen recurrent dynamic;
2. receive verifier correct action;
3. update Φ once with unchanged S3.

No direct answer is written into state.

## Frozen evaluation schedule

Each world contains:

- 128 fixed early evaluation probes before experience;
- 80 labeled lifetime experiences;
- 128 fixed late evaluation probes after experience.

Early and late evaluation use the same feature grid structure but distinct
sample IDs, surface tokens, and deterministic evidence streams.

The late probe feature grid is disjoint from all lifetime features.

I0 and I1 receive paired evaluation observations and paired micro-evidence
streams.

No evaluator feedback is supplied during early/late probe blocks.

## Frozen reset causal control

After I1 late evaluation:

- create a fresh zero S3 state;
- rerun the late probes with the exact same late evidence streams.

Reset should restore the expensive deliberation profile.

## Frozen state-only direct diagnostic

Also report ordinary one-step S3 classification accuracy on the late probe
features.

This is diagnostic only.

It verifies that lifetime experience produced a generalizing disposition rather
than an instance cache.

It is not used as an alternate action path in the recurrent evaluation.

## Frozen feasibility reference

Before freeze, an independent parameter sweep on disjoint worlds showed a broad
reachable region.

For the frozen middle setting:

- early recurrent accuracy ≈ 86.6%;
- late recurrent accuracy ≈ 96.8%;
- early mean steps ≈ 10.3;
- late mean steps ≈ 6.8;
- reset mean steps ≈ 10.3.

These are feasibility numbers only, not confirmatory evidence.

## Frozen seed plan

- 128 independent confirmatory worlds;
- `world_seed = 14_000_043 + seed_index`;
- I0/I1 paired within world;
- 80 lifetime experiences;
- 128 early probes;
- 128 late probes.

No aggregate confirmatory performance run may occur before the freeze commit.

## Frozen primary metrics

Report for I0 and I1:

- early accuracy;
- late accuracy;
- mean recurrent steps;
- median recurrent steps;
- p90 recurrent steps;
- mean active micro-evidence tokens;
- retrieval count;
- actual wall-clock time.

Derived:

`compute_ratio = I1_late_mean_steps / I1_early_mean_steps`

`accuracy_delta = I1_late_accuracy - I1_early_accuracy`

`reset_ratio = reset_late_mean_steps / I1_late_mean_steps`

Also report I0 early→late drift under the paired frozen baseline.

## Frozen go / no-go

INT-001 v1 passes only if all checks hold:

1. I1 early accuracy >= 0.84.
2. I1 late accuracy >= 0.94.
3. I1 late accuracy is not lower than early accuracy.
4. I1 late mean recurrent steps <= 0.72 × I1 early mean steps.
5. I1 late median recurrent steps <= 0.75 × I1 early median.
6. I1 late p90 recurrent steps <= 0.80 × I1 early p90.
7. I1 late mean active micro-evidence tokens equals late mean recurrent steps.
8. retrieval count = 0 for every decision.
9. I0 early/late mean-step difference <= 0.25 absolute.
10. I0 early/late accuracy difference <= 0.02 absolute.
11. reset mean recurrent steps >= 0.95 × I1 early mean steps.
12. reset mean recurrent steps >= 1.30 × I1 late mean steps.
13. reset accuracy is within ±0.02 of I1 early accuracy.
14. one-step S3 direct diagnostic accuracy on late probes >= 0.85.
15. lifetime/late-probe exact feature overlap = 0.
16. persistent state remains fixed at 40 bytes.
17. recurrent equation and stopping threshold are identical before/after life.
18. no fast model/router/cache/retrieval path exists.
19. safety/capability boundary is unchanged.

These are engineering thresholds frozen before confirmatory results.

## Secondary diagnostics

Report:

- recurrent-step histograms;
- accuracy by step budget;
- compute trajectory after 5/10/20/40/80 experiences;
- learned S3 score margin;
- fraction solved in <=3 / <=5 / <=10 steps;
- actual wall-clock;
- serialized-state hash;
- reset distributions.

## Mechanism audit

Tests must verify:

1. I0 and I1 start with byte-identical S3 payloads;
2. the recurrent decision function is a single code path for zero and learned Φ;
3. only Φ changes across life;
4. S3 update is imported unchanged from PG-005;
5. no retrieval/API/cache is used;
6. early/late evidence streams are deterministic from seed;
7. I0 and I1 can receive identical evidence streams;
8. reset reproduces zero-state recurrent behavior exactly;
9. lifetime features are disjoint from late probes;
10. state remains 40 bytes.

## Disconfirming outcomes we accept

- learning improves accuracy but not compute;
- compute drops only because accuracy collapses;
- reset does not restore slow deliberation;
- compute improvement depends on a hidden alternate code path;
- learned state memorizes surfaces rather than transferring over features;
- intuition speed-up appears only in wall-clock noise but not recurrent steps.

Any is a valid result.

## Interpretation boundary

Passing INT-001 v1 would support only:

> in this controlled task family, repeated verified experience changes the
> persistent plastic state such that the same recurrent decision dynamic reaches
> its stopping criterion with fewer internal steps while preserving or improving
> accuracy on unseen inputs.

This would operationalize the §37 hypothesis that learned intuition can be
modeled as faster convergence of the same dynamics.

It would not establish human intuition, general System 1 cognition, or learned
reasoning compression in large language models.
