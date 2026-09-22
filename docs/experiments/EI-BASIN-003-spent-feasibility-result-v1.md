# EI-BASIN-003 — Equal-Gap / Different-Direction spent-root feasibility result

Status: **EXPLORATORY SPENT-ROOT FEASIBILITY — BAND A**

Date: 2026-09-22

This is not a formal PASS/NO-GO.

The experiment uses only permanently spent EI-CHOICE-002 roots and exact spent
future nuisance namespaces. No fresh seed namespace was opened.

## Question

Does H=8 capture remain approximately invariant when the post-replay slow
state is moved in directions orthogonal to the selected-owner slow-gap
direction while scalar owner gap `G` is held fixed?

The experiment tests whether `G` behaves like a useful **local reaction
coordinate** rather than merely a correlated projection.

It does not test semantic interest, prospective value, desire, curiosity,
awareness, or a globally sufficient latent state.

## Construction

From the same post-replay EI-008 bytes:

- target scalar gap shift: `+0.03`;
- three deterministic directions orthogonal to the active owner-gap direction;
- for each direction, matched `+` and `-` branches with equal perturbation
  norm;
- all branches preserve the same scalar owner gap to numerical tolerance;
- four exact spent future nuisance environments;
- H=8 ordinary FULL continuation;
- only slow state `s` changes.

The scale sweep changes only the orthogonal displacement multiplier.

## Pre-result interpretation guard

Before scale-5 H=8 outcomes were available, the exploratory decision rule was
written at:

`docs/experiments/EI-BASIN-003-local-reaction-coordinate-decision-draft.md`

The guard defines Band A/B/C thresholds in advance of the pending scale-5
result. Existing scale-1 and scale-3 runs both classify as Band A.

## Scale 1

Population:

- 128 worlds;
- 96 geometry-eligible;
- 384 world×environment branches;
- 1,152 matched ± pair records.

Geometry:

- mean orthogonal branch perturbation / slow norm: **1.8136%**;
- maximum: **4.0319%**;
- maximum equal-gap error: **4.72e-16**.

Divergence:

- mean matched ± capture absolute difference: **0.01736 / 8**;
- capture-difference fraction: **0.781%**;
- mean matched ± selected-occupancy absolute difference: **0.02951 / 8**;
- occupancy-difference fraction: **1.823%**;
- first-owner difference fraction: **0.434%**;
- next-same difference fraction: **0.174%**.

## Scale 3

Population:

- 128 worlds;
- 88 geometry-eligible;
- 352 world×environment branches;
- 1,056 matched ± pair records.

Geometry:

- mean orthogonal branch perturbation / slow norm: **3.9928%**;
- maximum: **8.6472%**;
- maximum equal-gap error: **5.83e-16**.

Divergence:

- mean matched ± capture absolute difference: **0.05019 / 8**;
- capture-difference fraction: **2.083%**;
- mean matched ± selected-occupancy absolute difference: **0.07481 / 8**;
- occupancy-difference fraction: **3.788%**;
- first-owner difference fraction: **1.042%**;
- next-same difference fraction: **0.379%**.

## Scale 5 decision run

The scale-5 run was executed only after:

- new EI-BASIN-003 mechanism tests passed **10/10**;
- full deterministic repository regression passed **288/288**;
- `git diff --quiet 9e8ce7c -- src/folunar/ei008.py` returned **0**.

Raw output:

`runs/ei-basin003-equalgap-scale5-spent-v1/`

Population:

- 128 worlds;
- 128 active;
- **75 geometry-eligible (58.59%)**;
- 300 world×environment branches;
- 900 matched ± pair records.

Geometry:

- target `G` shift: **+0.03**;
- orthogonal scale: **5**;
- mean orthogonal branch perturbation / slow norm: **6.3228%**;
- maximum: **13.9431%**;
- maximum equal-gap error: **6.94e-16**.

All integrity conditions are true:

- exact equal-gap construction;
- only `s` changes;
- post-replay `Q` clear;
- post-replay `rank` clear;
- retrieval count remains zero;
- state size remains 20,000 bytes.

Primary divergence:

- mean matched ± capture absolute difference: **0.07333 / 8**;
- capture-difference fraction: **2.778%**;
- mean matched ± selected-occupancy absolute difference: **0.1000 / 8**;
- occupancy-difference fraction: **5.333%**;
- first-owner difference fraction: **1.333%**;
- next-same difference fraction: **0.444%**.

Block mean matched ± capture differences:

- block 0: **0.0000**;
- block 1: **0.1468**;
- block 2: **0.0729**;
- block 3: **0.0658**.

Environment mean matched ± capture differences:

- environment 0: **0.0578**;
- environment 1: **0.1467**;
- environment 2: **0.0222**;
- environment 3: **0.0667**.

Direction mean matched ± capture differences:

- direction 0: **0.050**;
- direction 1: **0.040**;
- direction 2: **0.130**.

The pre-result classifier returns:

**Band A**

with:

- integrity OK;
- geometry OK;
- no failed Band-A criteria.

## Residual localization

Scale-5-only residual analysis contains 900 matched ± pair records.

Any trajectory divergence appears in **60 / 900 = 6.67%** of records when
capture, occupancy, or first-owner divergence are combined.

The first sequence divergence occurs at mean zero-based step **2.55** among
those divergent records. Counts by first divergence step are:

- step 0: 12;
- step 1: 8;
- step 2: 17;
- step 3: 5;
- step 4: 5;
- step 5: 4;
- step 6: 7;
- step 7: 2.

The residual is structured rather than uniform.

The strongest environment concentration is environment 1:

- capture-difference fraction: **5.33%**;
- mean capture absolute difference: **0.1467**.

The strongest direction is exploratory direction 2:

- capture-difference fraction: **4.0%**;
- mean capture absolute difference: **0.130**.

The quartile closest to historical BASIN-001 threshold `tau` has:

- capture-difference fraction: **6.58%**;
- mean capture absolute difference: **0.1798**.

This is compatible with a local scalar reaction coordinate whose approximation
weakens near decision boundaries and along some orthogonal directions.

## Interpretation

Strict scalar sufficiency is not supported.

Higher-dimensional slow-state effects are real and measurable.

However, across a substantially larger local orthogonal displacement than the
earlier probes, equal-gap trajectory divergence remains small:

- scale 1: 0.0174-step mean matched capture difference;
- scale 3: 0.0502;
- scale 5: 0.0733.

For historical context, EI-BASIN-002's causal UP-minus-DOWN intervention
changed H=8 capture by **+3.0563 steps** on average. This comparison is
descriptive only because it uses a different formal population.

The strongest defensible exploratory statement is:

> Within the tested local neighborhood of unchanged EI-008, scalar
> selected-owner slow gap `G` captures most of the variation in H=8 capture
> under same-gap orthogonal slow-state perturbations, while non-zero
> higher-dimensional residuals remain.

This supports moving to a fresh-seed formal local reaction-coordinate
equivalence test using held-out orthogonal directions.

It does not support:

- `G` as a globally sufficient state statistic;
- `G` as an explicit candidate-side register;
- an explicit owner representation;
- prospective utility;
- semantic interest;
- curiosity;
- desire;
- awareness;
- subjective salience.

FOUNDATION §38 remains **OPEN / exploratory**.
