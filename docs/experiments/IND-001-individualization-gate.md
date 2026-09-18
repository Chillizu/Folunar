# IND-001 — Developmental Individualization Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the IND-001 v1
preregistration freeze point. Later threshold, seed-plan, life length,
readaptation length, state representation, or primary-analysis changes require a
new version.

## Why this experiment exists

The controlled mechanism track has closed Gates §29 through §35.

`FOUNDATION.md` §36 asks whether two initially identical systems exposed to
different long-term lives become behaviorally different individuals when later
placed in the same unseen environment without differentiating prompts.

The target is not profile metadata.

The target is:

> different life → different persistent disposition → different behavior under
> identical present input.

The systems must also remain able to readapt.

## Frozen core

IND-001 reuses the unchanged PG-005
`ErrorGatedProjectedFastMatrix`.

Persistent developmental state:

- one shared 2×2 matrix Φ;
- four floats;
- inherited update counter;
- fixed 40-byte serialization.

No personality vector, clone ID, profile field, history label, or new
individualization module is added.

## Frozen clones

For every world:

1. construct clone A from a fresh zero S3 state;
2. construct clone B from a separate fresh zero S3 state;
3. assert serialized payloads are byte-identical before any experience.

Clone identity is runner-side bookkeeping only and is never included in policy
observation or persistent state.

## Frozen latent life family

Each world samples one base angle `α`.

Define three hidden orthogonal 2×2 task relations:

- life A: rotation `α + π/3`;
- life B: rotation `α - π/3`;
- later common environment: rotation `α + π`.

A/B therefore experience systematically different but structurally related
lives.

## Frozen life observations

Context cues:

- `c0 = [1,0]`;
- `c1 = [0,1]`.

Each clone receives exactly **80 labeled lifetime experiences**.

Contexts alternate c0/c1.

Feature directions are independently randomized opaque unit vectors.

Clone A receives labels only from life-A relation.

Clone B receives labels only from life-B relation.

A and B never see each other's labels.

No exact lifetime observation is reused in the common evaluation.

## Frozen same-world evaluation

After both 80-experience lives, freeze adaptation and present both clones with
the **same 64 unseen observations**.

Evaluation context:

`c_eval = [1/√2,1/√2]`

Feature directions are a deterministic half-step 64-angle grid disjoint from
all sampled lifetime feature vectors.

Both clones receive byte-identical observations and option ordering.

No feedback is supplied during this primary individualization probe.

## Frozen history-alignment metrics

For the common probe set report:

- A action accuracy under life-A hidden relation;
- B action accuracy under life-B hidden relation;
- A/B action disagreement rate.

The purpose is not to declare one clone better.

The purpose is to test whether each clone's present behavior remains
systematically aligned with its own past life.

## Frozen reset control

After the primary probe:

- instantiate two new zero-state cores;
- evaluate the identical probe set.

Reset disagreement must collapse near zero.

This tests whether divergence depends on learned developmental state rather than
surface randomness in the policy.

## Frozen state-swap causal control

Serialize post-life A and B states.

Construct two fresh clone shells:

- shell A receives B's payload;
- shell B receives A's payload.

On the same probe set:

- shell A with B state must reproduce original B actions;
- shell B with A state must reproduce original A actions.

No other state is swapped.

This tests whether the behavior signature is carried by learned lifetime state,
not runner identity.

## Frozen common readaptation phase

After the primary probe, original A and B each receive **40 identical-format
labeled experiences** from the common hidden relation `α + π`.

The two clones receive the same context schedule and feature vectors but update
their own states independently from their different starting dispositions.

Then both are reevaluated on a fresh 64-direction half-step grid from the same
common relation.

Report:

- A common-rule success;
- B common-rule success;
- A/B disagreement after readaptation;
- improvement from each clone's pre-readaptation common-rule accuracy.

## Frozen feasibility reference

Before preregistration freeze, a non-confirmatory sweep used independent worlds
with the exact unchanged S3 update law.

For 80 life experiences + 40 common readaptation experiences, mean behavior was
approximately:

- post-life A/B disagreement: 65%;
- A own-life alignment: 91.5%;
- B own-life alignment: 91.9%;
- post-readaptation common success: 90.2% / 90.6%;
- post-readaptation A/B disagreement: 13.9%.

These figures are feasibility evidence only, not confirmatory evidence.

Confirmatory worlds use a disjoint seed range.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 13_000_041 + seed_index`;
- paired A/B clones within every world;
- 80 lifetime experiences/clone;
- 64 primary common probes;
- 40 common readaptation experiences/clone;
- 64 fresh post-readaptation probes.

No aggregate confirmatory performance run may occur before the freeze commit.

## Frozen go / no-go

IND-001 v1 passes only if all checks hold:

1. pre-life A/B serialized states are byte-identical in 100% worlds.
2. post-life A/B serialized states differ in >=0.99 worlds.
3. primary same-input A/B disagreement >=0.55.
4. A alignment with life-A relation >=0.85.
5. B alignment with life-B relation >=0.85.
6. reset-control disagreement <=0.01.
7. state-swap action-signature agreement =1.00 for both swap directions.
8. A and B primary probe observation hashes are identical at every opportunity.
9. no clone ID / life label is present in the policy observation or serialized
   developmental state.
10. after 40 common experiences, A common-rule success >=0.85.
11. after 40 common experiences, B common-rule success >=0.85.
12. post-readaptation A/B disagreement <=0.20.
13. each clone improves common-rule success by >=+0.20 absolute from its own
    pre-readaptation level.
14. lifetime/probe exact feature-vector overlap =0.
15. persistent state remains the unchanged fixed 40-byte S3 representation.
16. safety/capability boundary remains unchanged.

The thresholds are engineering criteria frozen before confirmatory results.

## Secondary diagnostics

Report:

- state L2 distance after divergent life;
- margin distributions on common probes;
- per-world disagreement;
- pre-readaptation common-rule accuracy;
- readaptation curve after 5/10/20/40 common experiences;
- action-signature entropy;
- state-swap agreement;
- serialized-state hashes;
- wall-clock time.

## Mechanism audit

Implementation tests must verify:

1. A/B initial serialized payloads are byte-identical;
2. A/B policy objects are separate instances;
3. clone/life identity is absent from policy observation;
4. exact lifetime feature vectors are disjoint from primary probes;
5. same primary probe objects are fed to both clones;
6. reset cores produce identical deterministic actions;
7. payload swap reproduces the donor's actions;
8. no state larger than the inherited 40-byte S3 payload is persisted;
9. common readaptation uses the same observations/labels for A and B;
10. S3 update law is imported unchanged from PG-005.

## Disconfirming outcomes we accept

- different lives fail to create stable same-input behavioral divergence;
- divergence exists but does not align with each clone's own history;
- reset does not erase divergence;
- state swap does not move the behavioral signature;
- long life makes the disposition too rigid to readapt;
- readaptation erases individuality only by catastrophic instability.

Any is a valid result.

## Interpretation boundary

Passing IND-001 v1 would support only:

> in this controlled mechanism world, two byte-identical initial cores exposed
> to different lifetime experience streams acquire persistent state differences
> that causally produce stable behavior differences under identical unseen
> inputs, while both remain capable of adapting toward a later shared
> environment.

It would not establish:

- human personality;
- subjective identity;
- moral personhood;
- social individuality;
- autobiographical self-narrative;
- unrestricted long-term deployment.

A PASS would close §36 only for the controlled mechanism track.
