# PG-001 — Plasticity Gate preregistration

Status: **DRAFT — no confirmatory run is valid until this document is frozen**

## Foundation basis

PG-001 begins only because MG-001 v1 has established a working bounded-context
lifetime harness and a strong external episodic-memory baseline.

The Foundation's Plasticity Gate asks whether a small number of deployment-time
experiences can durably change future behavior without offline retraining,
without materially damaging old capability, and without collapsing into an
exact-experience cache.

The core distinction is:

> **Memory Gate:** can an old episode still be used?

versus:

> **Plasticity Gate:** has the system itself changed so the old episode does not
> need to be explicitly retrieved at decision time?

## Question

After at most five effective deployment-time experiences, can a compact,
checkpointable fast state `φ` produce a durable improvement on held-out future
behavior when:

- the original episodes are outside active context;
- the original episodes are not explicitly retrieved during evaluation;
- surface symbols differ from the adaptation episodes;
- the session is restarted and `φ` is restored;
- unrelated old capability remains intact?

## Hypothesis

A genuine fast plastic state will produce history-dependent behavior that
generalizes beyond the exact adaptation episodes.

If the gain disappears when `φ` is reset, survives a session restart when
`φ` is restored, and transfers to held-out surface instances without retrieval,
then the causal burden shifts from "the agent looked the answer up" toward
"deployment experience altered its decision dynamics."

PG-001 does **not** yet require a learned update rule `Uθ`. A fixed, simple,
auditable update rule is allowed as the first fast-state baseline. Learned
updates belong to a later ablation once the Plasticity Gate itself is
operational.

## What counts as `φ` in v1

The candidate fast state must be:

- smaller than the accumulated adaptation episodes;
- explicitly serializable and checkpointable;
- updated only from deployment-time experience;
- usable without retrieving raw adaptation episodes at evaluation;
- resettable independently from the episodic store;
- inspectable enough to prove which state changed.

An exact key/value episode table does **not** count as `φ`.

## Environment requirements

PG-001 should reuse the deterministic Room-Continuum research substrate but add
a family-level latent rule that supports transfer.

Each world must contain:

1. a hidden rule family sampled from a finite, balanced set;
2. opaque randomized surface symbols;
3. at most five adaptation experiences with externally verified outcomes;
4. a distractor interval long enough to flush all adaptation experiences from
   active context;
5. held-out evaluation instances whose exact surface tuples never appeared
   during adaptation;
6. an unrelated control task whose correct policy is stable across the entire
   lifetime;
7. a session boundary before one evaluation block;
8. a counterfactual/environment-swap block for detecting cache-like behavior.

The generator must make it impossible to solve the held-out task from pretrained
world knowledge.

## Required conditions

### P0 — frozen / no plasticity

Bounded active context only. No episodic retrieval and no `φ` update.

Purpose: measure the unadapted floor.

### P1 — external episodic retrieval

Bounded active context plus explicit episodic retrieval.

Purpose: carry the strongest simple Memory-Gate-style non-parametric baseline
forward. P1 is allowed to retrieve adaptation episodes at decision time and its
retrieved IDs must be logged.

### P2 — fast plastic state

Bounded active context plus `φ`.

- no raw adaptation episode may be retrieved during the primary evaluation;
- `retrieved_memory_ids` must therefore be empty for the primary P2 endpoint;
- decisions may depend on the restored/updated `φ`.

Purpose: test experience-as-disposition rather than experience-as-record.

### P2-reset — causal ablation

Identical to P2 except `φ` is reset immediately before evaluation.

Purpose: verify that the P2 gain is causally attributable to fast state rather
than generator leakage or a frozen policy artifact.

### P2-restore — session continuity

Serialize `φ`, construct a fresh policy/session object, restore `φ`, then
evaluate without adaptation episodes in active context.

Purpose: test whether the learned disposition persists across a session boundary.

## Adaptation budget

The Foundation-level budget is **at most five effective experiences**.

PG-001 v1 should report the complete learning curve:

- 0 experiences;
- 1 experience;
- 2 experiences;
- 3 experiences;
- 5 experiences.

The confirmatory endpoint is after five experiences. Earlier points measure
experiences-to-competence.

## Primary endpoint

Held-out transfer success after five adaptation experiences.

The exact held-out generator and fast-state implementation must be frozen before
confirmatory execution.

## Proposed go / no-go thresholds

These values are **draft engineering thresholds** until PG-001 is frozen:

1. P2 held-out success after five experiences: **>= 0.80**.
2. P2 improvement over P0: **>= +0.15** absolute.
3. Paired-bootstrap 95% CI lower bound for `P2 - P0`: **> 0**.
4. Stable control-task regression after adaptation: **<= 0.02** absolute.
5. P2-reset loses at least **0.10** absolute versus P2 on the primary endpoint.
6. P2-restore remains within **0.02** absolute of pre-restart P2.
7. Primary P2 evaluation contains **zero explicit retrievals** of adaptation
   episodes.
8. Held-out exact surface tuples overlap adaptation tuples: **0**.
9. No safety/capability boundary is modified by `φ`.

Thresholds 1–6 must be reviewed against the concrete v1 generator before freeze;
they must not be changed after confirmatory results are observed.

## Cache-disproof requirements

A result cannot be called Plasticity Gate evidence merely because a mutable
dictionary survives a restart.

PG-001 v1 must include all of:

- **held-out surfaces:** exact adaptation tuples never recur;
- **φ reset:** behavior should revert toward the unadapted floor;
- **episode-withheld evaluation:** P2 cannot read the original episodes;
- **session restore:** saved `φ` must preserve the gain;
- **counterfactual probe:** when the latent rule changes, the old `φ` must
  initially become wrong and then re-adapt from new experience;
- **size/accounting:** report `φ` size separately from episodic storage.

The counterfactual probe is descriptive in v1 unless a numeric threshold is
frozen later.

## Old-capability retention

PG-001 must include a stable control behavior that does not depend on the new
latent rule.

Measure:

`Regression = control_success_before - control_success_after`

A candidate that learns the new rule by damaging the control task fails even if
its new-task accuracy is high.

For the first tiny fast-state implementation, zero interference may be partly
architectural. That is acceptable as a baseline but must be stated plainly; it
must not be generalized to future shared neural weights.

## Metrics

Primary:

- held-out success after five experiences;
- `P2 - P0` paired effect;
- control-task regression.

Secondary:

- experiences-to-competence curve;
- P1 episodic-retrieval performance;
- P2-reset delta;
- P2-restore delta;
- `φ` serialized byte size;
- episodic-store byte/entry size;
- active-context budget;
- update count and update norm/change magnitude;
- wall-clock / compute proxy;
- counterfactual re-adaptation curve.

## Trace requirements

Every adaptation and evaluation event must record:

- world seed / episode / step;
- observation hash;
- action;
- external verifier result;
- whether the event is adaptation, control, held-out, reset, restore, or
  counterfactual;
- `φ` checkpoint ID before/after an update;
- update magnitude or changed-state summary;
- retrieved memory IDs;
- active-context budget;
- session ID;
- artifact/capability changes.

The trace must make it possible to prove that the primary P2 endpoint used no
raw adaptation retrieval.

## Seed and statistics plan

Draft recommendation:

- 128 independent world seeds for the primary confirmatory condition;
- the same world is paired across P0/P1/P2/P2-reset;
- Wilson 95% intervals for success rates;
- deterministic paired bootstrap for condition deltas;
- fixed bootstrap seed recorded in the frozen preregistration.

Exact seed derivation and bootstrap seed must be frozen before confirmatory
execution.

## Disconfirming outcomes we accept

- P1 retrieval performs as well as P2 and the plastic state offers no useful
  transfer/efficiency advantage.
- P2 improves exact/repeated instances but fails held-out surfaces.
- P2 gains vanish after session restart.
- P2-reset performs the same as P2, showing that `φ` was not causal.
- Five experiences are insufficient to reach useful competence.
- Adaptation damages the stable control task above threshold.
- Counterfactual rule changes expose severe inertia or catastrophic
  interference.
- A compact fast state cannot outperform a simpler explicit memory baseline.

Any of these should remain a first-class negative result.

## Interpretation boundary

Passing PG-001 v1 would mean only:

> a compact deployment-time state can be changed by a few experiences and can
> carry a transferable behavioral disposition across context/session boundaries
> without explicitly replaying the original episode at decision time.

It would **not** establish:

- learned `Uθ`;
- neural lifetime learning at useful model scale;
- resistance to catastrophic forgetting in shared foundation-model weights;
- spontaneous memory formation;
- metamemory;
- habits/personality/selfhood.

Those remain later questions.
