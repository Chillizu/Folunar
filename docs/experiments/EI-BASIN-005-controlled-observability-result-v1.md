# EI-BASIN-005 controlled context-observability held-out result v1

Status: **SUPPORT**

This is the first and only fresh-root run under the preregistered contract:

- preregistration:
  docs/experiments/EI-BASIN-005-controlled-observability-preregister-v1.md
- preregistration commit:
  970d1dd Preregister EI-BASIN-005 controlled observability
- canonical probe freeze:
  0324fa4 Freeze shared-context observability probes
- runner:
  experiments/ei_basin005_controlled_observability.py

The preregistration and probe contract were unchanged at fresh-run start and
remain unchanged after the run. EI-008 remains unchanged from 9e8ce7c.

EI-BASIN-003 remains **38 / 40 NO-GO**.
EI-BASIN-004 remains **INCONCLUSIVE** and is not pooled into this result.

## Frozen research question

Among fresh controlled dormant latent-memory states, does a smaller
pre-intervention finite canonical first-exposure radius q50 predict a larger
probability that an independently sampled shared wash context re-expresses the
latent slow-state difference as different endpoint owners?

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary outcome:

    Y = mean re-expression over 32 independent shared-wash probes

Expected association:

    Spearman rho(X, Y) < 0

## Fresh population

Exactly the frozen 128 fresh worlds were instantiated.

Fresh block bases:

- 400297733
- 410124045
- 420116796
- 430720382

Geometry:

- k=45 geometry ok: **111**
- d-norm gate: **17**

Primary exclusions:

- d-norm gate: **17**
- no validated induction boundary: **9**
- no dormant context in the frozen conditioning bank: **6**
- insufficient finite probe rays: **1**

Primary-eligible controlled dormant states:

    **95**

Block counts:

- block 0: **27**
- block 1: **21**
- block 2: **26**
- block 3: **21**

The preregistered population gate required:

- at least 48 primary states total;
- at least 8 primary states in every block.

Both conditions passed decisively.

## Controlled generator behavior

Among selected dormant states before the final finite-ray eligibility filter:

- post-chapter shared midpoint selected directly: **68**
- conditioning wash selected: **28**

Thus most controlled memories became dormant under the shared post-chapter fast
midpoint itself. The remaining selected states used the first dormant context
from the frozen 16-wash conditioning bank.

No outcome probe participated in induction or dormant-context selection.

## Primary result

The preregistered state-level Spearman association is:

    rho = -0.4575774124

The preregistered one-sided block-stratified permutation test used:

- **100,000** permutations;
- RNG seed **2584564008**;
- Y shuffled only within block.

Number of permuted statistics at least as negative as observed:

    **0 / 100,000**

With the preregistered +1 correction:

    p = 9.99990000099999e-06

The frozen support rule was:

- rho < 0
- one-sided p <= 0.05

Both conditions pass.

Therefore:

# **EI-BASIN-005 = SUPPORT**

## Primary effect interpretation

The held-out association is moderate in rank magnitude and in the preregistered
direction:

> controlled dormant states with smaller canonical q50 tend to have larger
> independent shared-wash re-expression rates.

This validates q50 as a held-out state-only observability coordinate for this
controlled latent-memory population.

The independent outcome distribution is non-degenerate:

- minimum re-expression rate: **0.0**
- median: **0.34375**
- mean: **0.42829**
- maximum: **1.0**

Thus the result is not driven by a constant or nearly constant outcome.

## Secondary descriptive results

Secondary components were frozen as descriptive only and do not affect the
SUPPORT verdict.

Selected Spearman associations with independent re-expression rate:

- R_axis: **-0.5378**
- R_ctx: **-0.5265**
- finite-ray q10: **-0.4890**
- finite-ray q25: **-0.4828**
- finite-ray q75: **-0.4323**
- finite-ray q90: **-0.3693**
- induction radius: **-0.2249**
- slow-separation gain: **+0.1989**
- finite-ray fraction: **+0.0524**
- R_axis / R_ctx: **-0.0801**

Fixed-shell exposure fractions do not show a simple monotone relationship to
the independent wash outcome. For example, the 16x shell exposure fraction has
rho approximately **+0.3254**.

These secondary observations are consistent with the earlier development
picture: **radial distance to context exposure is more informative than simply
counting how many directions eventually expose the memory**.

No secondary component is used to rescue or strengthen the primary verdict.

## Integrity

Fresh-run integrity checks are green:

- EI-008 diff from 9e8ce7c: empty;
- canonical probe contract diff from 0324fa4: empty;
- EI-BASIN-005 preregistration diff from 970d1dd: empty;
- fresh root family disjoint from prior EI-BASIN roots;
- conditioning and outcome-probe seed spaces disjoint;
- EI-BASIN-005 seed spaces disjoint from EI-BASIN-004 spent seed spaces;
- conditioning/probe washes verified not to change slow state;
- exact endpoint decisions recomputed;
- canonical rank derived rather than hard-coded;
- deterministic regression suite: **294 / 294 PASS**.

Fresh seed-space counts:

- fresh roots: **128**
- conditioning seeds in frozen envelope: **2048**
- independent probe seeds in frozen envelope: **4096**

## Mechanistic interpretation

The result supports a specific controlled mechanism:

1. a narrow k=45 latent difference is driven across an owner boundary by a
   shared context intervention;
2. different owner-specific chapters consolidate different slow-state content;
3. a shared context is selected in which the resulting latent difference is
   behaviorally dormant;
4. the canonical state-only radial observability profile is measured before
   outcome probing;
5. independent shared washes subsequently expose the latent difference with a
   state-dependent probability;
6. the pre-intervention q50 predicts that probability in held-out fresh states.

This strengthens the distinction between:

- **latent state persistence**, and
- **context-dependent behavioral observability**.

A memory-like slow-state difference can remain behaviorally silent under one
context yet have a measurable geometric susceptibility to re-expression under
other contexts.

## Interpretation boundary

SUPPORT applies only to the controlled EI-BASIN-005 population.

Because first split and dormant-context selection are experimentally
controlled, this result does **not** establish the natural frequency of these
states.

It does not overturn EI-BASIN-003's 38 / 40 NO-GO result.

It does not turn EI-BASIN-004's INCONCLUSIVE result into support.

It does not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

The defensible result is narrower:

> in a fresh held-out population of controlled dormant latent-memory states,
> the preregistered canonical q50 observability coordinate predicts independent
> shared-context re-expression rate in the preregistered direction.

## Next research question

The next question should not be another q50 retest on a similar controlled
population.

A higher-information next step is to test whether the validated observability
coordinate generalizes across a **different context intervention family** or
across a independently defined memory-generation regime.

Examples suitable for a new preregistration include:

- a shared-context intervention not based on the cached wash generator;
- a held-out owner/chapter family;
- a different but mechanism-preserving memory induction procedure;
- prospective prediction of which latent differences remain silent versus
  become visible under a fixed sequence of external contexts.

Any such experiment requires a new root family, namespace, and preregistration.

## Files

- development generator:
  experiments/ei_basin005_generator_dev.py
- development result:
  docs/experiments/EI-BASIN-005-controlled-generator-development-v1.md
- preregistration:
  docs/experiments/EI-BASIN-005-controlled-observability-preregister-v1.md
- held-out runner:
  experiments/ei_basin005_controlled_observability.py
- raw held-out data:
  runs/ei-basin005-controlled-observability-heldout-v1/
