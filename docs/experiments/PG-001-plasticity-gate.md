# PG-001 — Plasticity Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PG-001 v1
preregistration freeze point. Later threshold, seed-plan, baseline, generator, or
primary-analysis changes require a new preregistration version.

## Foundation basis

MG-001 v1 established that a bounded-context lifetime harness can distinguish
recent context from persistent external episodic retrieval.

PG-001 asks a stricter question:

> **Has deployment experience changed the system so that the original episode
> does not need to be explicitly retrieved at decision time?**

The Foundation-level Plasticity Gate requires few-experience adaptation,
bounded-context persistence, low old-capability regression, held-out transfer,
session persistence, and a direct attempt to disprove cache-like behavior.

## Question

After at most five effective deployment-time experiences, can a compact,
checkpointable fast state `φ` produce a durable improvement on held-out future
behavior when:

- the original episodes are outside active context;
- the original episodes are not explicitly retrieved during primary evaluation;
- exact surface tuples differ from the adaptation episodes;
- the session is restarted and `φ` is restored;
- unrelated old capability remains intact?

## Hypothesis

A genuine fast plastic state will produce history-dependent behavior that
generalizes beyond exact adaptation episodes.

Evidence is stronger if:

- P2 improves over a frozen P0 baseline;
- the gain disappears when `φ` is reset;
- the gain survives session restart when `φ` is restored;
- primary P2 evaluation performs zero raw-episode retrievals;
- held-out surface tuples never appeared during adaptation.

PG-001 v1 does **not** require a learned update rule `Uθ`. The first candidate
uses a deliberately tiny fixed update so the Plasticity Gate can be tested
before neural adapters, TTT-style states, or meta-learned updates are introduced.

## Frozen v1 world

Generator version: `pg001-linear-room-v1`.

Each world samples a hidden two-dimensional linear decision rule.

- hidden orientation: uniform angle on `[0, 2π)`;
- observation feature: a unit vector at a fresh uniform random angle;
- each observation has a fresh opaque `sample_id`, `surface_token`, and two
  fresh opaque action tokens;
- correct action index is determined only by the sign of the hidden-rule dot
  product with the two-dimensional observation feature;
- pretrained linguistic/world knowledge therefore provides no answer.

The exact action/surface tuple is fresh for every generated sample.

### Adaptation stream

Each world generates exactly five labeled deployment experiences.

The external verifier provides the correct action outcome after the experience.
P1 may store the full labeled episode. P2 may update only `φ`.

### Context flush

After five adaptation experiences, 64 fresh distractor sample IDs are admitted
to a 16-event bounded-context tracker.

The runner must assert that none of the five adaptation IDs remains in active
context before primary evaluation.

### Held-out primary evaluation

One fresh held-out observation is generated after the flush.

Its exact `sample_id`, action-token pair, and surface token must not match any
adaptation experience.

The same held-out observation is evaluated by P0, P1, P2, and P2-reset within a
world.

## Frozen conditions

### P0 — frozen / no plasticity

- no episodic store;
- no `φ`;
- action index is a deterministic hash of visible held-out surface fields.

P0 never receives hidden-rule state.

### P1 — explicit episodic nearest-neighbor retrieval

- stores the five labeled adaptation episodes;
- at decision time retrieves the episode with maximum feature-vector dot
  similarity;
- uses that retrieved episode's correct action index;
- retrieved episode ID is logged.

P1 is the explicit experience-as-record baseline.

### P2 — compact fast plastic state

Implementation: `FastLinearState`.

State:

`φ = [w0, w1]`

initialized to zero.

For each labeled adaptation experience with unit feature vector `x` and correct
action sign `y ∈ {-1,+1}`:

`φ ← φ + yx`

This is a fixed Hebbian-style update, not a learned `Uθ`.

At evaluation:

`action = sign(φ · x)`

with the same visible-surface deterministic fallback as P0 only when
`φ == [0,0]`.

P2 has no episodic store. Primary P2 `retrieved_memory_ids` must be empty.

### P2-reset — causal ablation

Copy the primary setup, then reset `φ` to zero immediately before the same
held-out primary observation.

Purpose: test whether P2's gain is causally attributable to fast state.

### P2-restore — session continuity

After five adaptation experiences:

1. serialize `FastLinearState`;
2. construct a fresh policy object/session;
3. restore `φ`;
4. evaluate original P2 and restored P2 on the same fresh restore probe.

The action must agree exactly across original/restored state. Their aggregate
success rates must also remain within the frozen tolerance below.

## Fast-state size boundary

`φ` is exactly two floating-point values plus update-count/version metadata.

The run must report serialized `φ` bytes separately from episodic storage.
This is a compact procedural state, not an exact tuple→answer table.

## Adaptation budget and learning curve

The confirmatory adaptation budget is exactly five experiences.

Secondary learning-curve checkpoints are:

- 0 experiences;
- 1 experience;
- 2 experiences;
- 3 experiences;
- 5 experiences.

Each checkpoint uses a fresh held-out probe. These are descriptive secondary
endpoints; the five-experience held-out primary endpoint is confirmatory.

## Stable control task

PG-001 v1 includes an unrelated stable binary control policy whose correct action
depends only on a visible scalar sign and never on the hidden plasticity rule.

The control policy is intentionally independent from `φ`.

This means zero interference is partly guaranteed by architecture in v1. The
result must be reported honestly and **must not** be generalized to future shared
neural weights. The purpose is to establish the retention metric and trace path
before introducing an interference-capable candidate.

## Counterfactual probe

A secondary counterfactual world uses the opposite hidden linear rule.

It uses fresh post-skip adaptation surfaces/features so the new five experiences
are not exact replays of the first five.

Report:

- performance of old `φ` immediately after the rule flip;
- performance after five new counterfactual updates.

This endpoint is descriptive in PG-001 v1 and has no frozen pass threshold.

## Frozen seed plan

Primary confirmatory run:

- 128 independent world seeds;
- `world_seed = 2_000_003 + seed_index`;
- the same world/probes are paired across P0/P1/P2/P2-reset;
- one independent binary primary evaluation per world is the statistical unit.

No PG-001 aggregate performance run was executed before this freeze.

## Frozen statistics

For P0/P1/P2/P2-reset primary rates:

- 95% Wilson confidence intervals.

For paired condition deltas:

- deterministic paired bootstrap;
- 10,000 resamples;
- bootstrap seed `20260919`.

## Frozen go / no-go criterion

PG-001 v1 passes only if **all** primary checks hold:

1. P2 held-out success after five experiences: `>= 0.80`.
2. `P2 - P0 >= +0.15` absolute.
3. Paired-bootstrap 95% CI lower bound for `P2 - P0`: `> 0`.
4. Stable control-task regression after adaptation: `<= 0.02` absolute.
5. `P2 - P2-reset >= +0.10` absolute.
6. Original-vs-restored P2 aggregate success-rate difference: `<= 0.02`.
7. Original/restored P2 action agreement on the restore probe: `1.00`.
8. Primary P2 explicit adaptation-episode retrieval count: `0`.
9. Exact held-out/adaptation surface-tuple overlap: `0`.
10. Every adaptation episode is absent from active context before primary
    evaluation.
11. `φ` does not modify the external safety/capability boundary.

These are engineering preregistration thresholds, not natural constants.

P1 performance is reported as a strong explicit-retrieval reference but PG-001
v1 does not require P2 to beat P1. The defining claim is that P2 achieves useful
held-out adaptation **without** explicit episode retrieval.

## Cache-disproof requirements

A mutable dictionary is not enough.

The frozen design therefore requires:

- held-out exact surface tuples;
- no primary P2 episodic retrieval;
- `φ` reset ablation;
- serialized session restore;
- compact state-size accounting;
- counterfactual rule flip;
- primary improvement on unseen samples drawn from the same hidden rule family.

Passing these checks still does not prove `φ` is a generally useful neural
memory. It only demonstrates compact transferable deployment-time state in this
mechanism world.

## Old-capability retention metric

`Regression = control_success_before - control_success_after`

The primary threshold is `Regression <= 0.02`.

Because v1 structurally isolates the control policy from `φ`, this is an
instrumentation baseline rather than a catastrophic-forgetting stress test.

## Metrics

Primary:

- P0/P1/P2/P2-reset held-out success after five experiences;
- `P2 - P0`;
- `P2 - P2-reset`;
- control-task regression;
- restore action agreement and success delta;
- explicit retrieval count;
- active-context leakage check.

Secondary:

- 0/1/2/3/5-experience learning curve;
- P1 retrieval hit count;
- serialized `φ` bytes;
- P1 episodic entry count;
- update count and update magnitude;
- counterfactual pre/post re-adaptation;
- wall-clock time.

## Trace requirements

Every adaptation and confirmatory evaluation event must make recoverable:

- world seed / episode / step;
- observation hash;
- action;
- external verifier result;
- event role;
- session identity;
- `φ` checkpoint identity before/after an update where applicable;
- update magnitude where applicable;
- retrieved memory IDs;
- active-context budget;
- capability/permission decision.

The primary P2 trace must make zero episode retrieval directly auditable.

## Disconfirming outcomes we accept

- P2 does not reach 80% after five experiences.
- P2 does not clear the frozen improvement over P0.
- P2-reset performs similarly to P2.
- restored `φ` does not reproduce behavior.
- apparent gain depends on raw episode retrieval.
- exact surface tuples leak between adaptation and evaluation.
- P1 retrieval is simpler and performs just as well or better.
- the compact state fails under the counterfactual rule flip.
- the later shared-weight implementation introduces unacceptable forgetting.

Any of these is a valid result.

## Interpretation boundary

Passing PG-001 v1 would mean only:

> a compact deployment-time state can be changed by five experiences and can
> carry a transferable behavioral disposition across context/session boundaries
> without explicitly replaying those episodes at primary decision time.

It would **not** establish:

- learned `Uθ`;
- neural lifetime learning at useful model scale;
- robustness to catastrophic forgetting in shared foundation-model weights;
- spontaneous memory formation;
- metamemory;
- habits, personality, autonomy, or selfhood.
