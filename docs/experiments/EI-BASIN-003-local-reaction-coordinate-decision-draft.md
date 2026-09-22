# EI-BASIN-003 — local reaction-coordinate decision draft

Status: **EXPLORATORY DECISION DRAFT — NOT A FORMAL PREREGISTRATION**

Prepared before the scale-5 H=8 spent-root outcome run is available.

This document does **not** open a fresh formal seed namespace and does not
create a PASS/NO-GO claim. Its purpose is to prevent post-hoc interpretation
of the pending spent-root scale-5 probe.

## Question

When the post-replay slow state is changed in directions orthogonal to the
selected-owner slow-gap direction while scalar owner gap `G` is held exactly
fixed, how invariant are H=8 capture trajectories?

The intended interpretation is local and mechanistic:

- near invariance supports `G` as a useful **local reaction coordinate**;
- measurable but small divergence implies higher-dimensional residual state
  while preserving the usefulness of `G`;
- large divergence rejects the scalar-coordinate approximation in the tested
  neighborhood.

No result here can establish semantic interest, prospective value, curiosity,
desire, awareness, or a globally sufficient state statistic.

## Evidence available before scale 5

Spent EI-CHOICE-002 roots only.

### orth_scale = 1

- eligible worlds: 96 / 128;
- mean orth-branch perturbation / slow norm: 1.8136%;
- max: 4.0319%;
- mean matched ± capture absolute difference: 0.01736 / 8;
- capture-difference fraction: 0.781%;
- mean matched ± occupancy absolute difference: 0.02951 / 8;
- occupancy-difference fraction: 1.823%;
- first-owner difference fraction: 0.434%;
- next-same difference fraction: 0.174%.

### orth_scale = 3

- eligible worlds: 88 / 128;
- mean orth-branch perturbation / slow norm: 3.9928%;
- max: 8.6472%;
- mean matched ± capture absolute difference: 0.05019 / 8;
- capture-difference fraction: 2.083%;
- mean matched ± occupancy absolute difference: 0.07481 / 8;
- occupancy-difference fraction: 3.788%;
- first-owner difference fraction: 1.042%;
- next-same difference fraction: 0.379%.

The observed increase from scale 1 to scale 3 is small but non-zero, so strict
scalar sufficiency is already too strong a narrative.

For context, EI-BASIN-002's preregistered UP-vs-DOWN causal intervention
produced mean capture separation `D_C = +3.0563 / 8`. Equal-gap orthogonal
divergence should therefore also be interpreted relative to that causal scale.

## Pending scale-5 run

Exact intended command:

```bash
cd /home/data/Projects/Folunar
PYTHONPATH=src python experiments/ei_basin003_equalgap_scale.py \
  --scale 5 \
  --workers 4 \
  --output runs/ei-basin003-equalgap-scale5-spent-v1
```

The run uses only spent roots and exact spent future nuisance namespaces. It
must remain exploratory.

## Pre-result decision rule

First require all integrity conditions:

- all equal-gap checks true;
- all interventions modify only `s`;
- post-replay `Q` clear;
- post-replay `rank` clear;
- retrieval count remains zero;
- state size remains exactly 20,000 bytes.

Require at least 50% of active worlds to remain geometry-eligible. Failure is a
geometry-domain boundary, not evidence for or against trajectory sufficiency.

### Band A — strong local reaction-coordinate feasibility

Treat a fresh-seed formal local-sufficiency contract as scientifically
plausible only if scale 5 satisfies all of:

- mean matched ± capture absolute difference <= **0.10 step**;
- capture-difference fraction <= **5%**;
- mean matched ± selected-occupancy absolute difference <= **0.15 step**;
- occupancy-difference fraction <= **8%**;
- first-owner difference fraction <= **2.5%**;
- next-same difference fraction <= **1.0%**;
- no block mean matched ± capture absolute difference > **0.25 step**;
- no environment mean matched ± capture absolute difference > **0.25 step**.

These are feasibility thresholds, not future confirmatory thresholds.

### Band B — useful scalar coordinate with visible higher-dimensional residue

If integrity and geometry hold but one or more Band-A thresholds fail while:

- mean matched ± capture absolute difference remains <= **0.25 step**, and
- capture-difference fraction remains <= **10%**, and
- first-owner difference fraction remains <= **5%**,

then do **not** preregister scalar sufficiency. Instead characterize the
boundary of the approximation and probe which orthogonal components predict
the residual divergence.

### Band C — scalar approximation materially breaks

If mean matched ± capture absolute difference > **0.25 step**, or
capture-difference fraction > **10%**, or first-owner difference fraction >
**5%**, treat the scale-5 neighborhood as materially higher-dimensional.

The next experiment should then target residual-coordinate identification,
not a scalar-sufficiency confirmation.

## Formal-claim boundary

Even a Band-A scale-5 result remains spent-root exploratory evidence.

A later formal claim would require:

1. a separately committed preregistration on fresh roots;
2. a separately frozen implementation;
3. thresholds fixed before fresh-world instantiation;
4. held-out directions and/or a broader orthogonal basis, not only the three
   deterministic directions used here;
5. reporting the full divergence distribution, block/environment robustness,
   eligibility, perturbation norm, and integrity checks.

The strongest defensible prospective wording, if Band A holds, is:

> Within a preregistered local neighborhood of the post-replay slow state,
> scalar selected-owner gap `G` captures most of the causal variation in H=8
> capture trajectories under equal-gap orthogonal perturbations.

Do not use:

> `G` is the complete state,
> `G` is globally sufficient,
> or the system has an explicit owner/interest representation.
