# EI-BASIN-008 naturalistic prospective observability result v1

Status: **SUPPORT**

This is the fresh prospective naturalistic validation preregistered in:

- `docs/experiments/EI-BASIN-008-naturalistic-preregister-v1.md`
- preregistration commit:
  `b357d14 Preregister EI-BASIN-008 naturalistic validation`

Development is recorded in:

- `docs/experiments/EI-BASIN-008-naturalistic-development-v1.md`
- commit:
  `3be8836 Develop naturalistic dormant-memory validation`

Held-out runner:

- `experiments/ei_basin008_naturalistic_prospective.py`
- commit:
  `cd02e25 Implement EI-BASIN-008 naturalistic runner`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

Prior experiment statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**

## Naturalistic question

EI-BASIN-008 asks whether q50 remains prospectively predictive when dormant
latent-memory states arise without:

- k45 matched initial slow pairs;
- targeted decision-boundary induction;
- controlled first split;
- exogenous owner assignment.

Instead, each world contains four independent branch pairs.

Both branches in every pair begin byte-identical. At each discovery step each
branch independently receives an untargeted wash, follows its exact decision,
and receives the selected owner chapter when applicable.

A dormant candidate is admitted only after that branch pair has naturally
experienced at least one owner-decision divergence and later reaches a
checkpoint where:

- slow separation is positive;
- both fixed slow states produce the same exact owner under their shared fast
  midpoint.

Each world contributes at most the earliest such candidate by
(discovery_step, pair_index).

## Frozen discovery and future design

Fresh discovery:

- branch pairs/world: **4**
- discovery horizon: **16**
- no targeted owner or boundary manipulation

Primary predictor:

    X = finite canonical first-exposure radius q50

Prospective future evaluation:

- 16 independent shared-natural future rollouts/state;
- each starts from the selected shared dormant midpoint;
- each rollout lasts at most 4 steps;
- both branches receive the exact same future wash at each step;
- if owners remain equal and non-None, both receive that same owner chapter;
- rollout succeeds when exact owner decisions first diverge.

Primary outcome:

    Y = fraction of 16 future rollouts with at least one owner divergence
        within 4 steps

Thus q50 is measured before the prospective future outcomes are generated.

## Fresh naturalistic population

Exactly 128 fresh worlds were instantiated under the frozen block bases:

- 700115105
- 710496078
- 720488194
- 730572813

Naturally arising dormant states found:

    **102 / 128**

Operational occurrence rate under this exact frozen
4-pair x 16-step process:

    **0.796875**

Primary exclusions:

- no natural dormant state within the frozen discovery plan: **26**
- insufficient canonical finite probe rays: **0**

Primary-eligible states:

    **102**

Block counts:

- block 0: **28**
- block 1: **26**
- block 2: **22**
- block 3: **26**

The preregistered population gate required:

- at least 80 primary states total;
- at least 18 primary states in every block.

Both conditions pass.

## Discovery timing

Selected dormant candidate discovery step:

- minimum: **0**
- median: **1**
- mean: **2.43**
- maximum: **15**

Selected pair-index counts:

- pair 0: **40**
- pair 1: **21**
- pair 2: **21**
- pair 3: **20**

Pair 0 is expected to be overrepresented because the frozen world-level
tie-break chooses the lowest pair index when multiple pairs first produce a
candidate at the same discovery step.

Pair index itself has near-zero descriptive association with the prospective
outcome, so it does not explain the primary q50 result.

## Primary prospective result

The preregistered state-level Spearman association is:

    rho = -0.3366737228

The preregistered one-sided block-stratified permutation test used:

- **100,000** permutations;
- RNG seed **1318291173**;
- Y shuffled only within block.

Permutations at least as negative as observed:

    **59 / 100,000**

With the frozen +1 correction:

    p = 0.00059999400006

The preregistered support rule was:

- rho < 0;
- one-sided p <= 0.05.

Both conditions pass.

Therefore:

# **EI-BASIN-008 = SUPPORT**

## Prospective outcome distribution

The 16-rollout, 4-step natural-future outcome remains broad:

- minimum re-expression rate: **0.0**
- median: **0.5625**
- mean: **0.51777**
- maximum: **1.0**

The outcome is therefore neither a floor nor a ceiling process.

The primary effect is weaker in rank magnitude than the controlled
EI-BASIN-005/006/007 results. Cross-experiment rho values are not formal
effect-size comparisons because populations and outcome processes differ.

The important result is that the preregistered direction remains statistically
supported under a substantially less controlled prospective process.

## Naturally generated latent-state difference

Among the 102 primary states, slow separation at selection is:

- minimum: **0.00434**
- median: **0.65904**
- mean: **0.71442**
- maximum: **2.35429**

These differences arise from the ordinary independent discovery trajectories:
untargeted washes, natural decisions, and ordinary owner chapters.

No targeted slow-state perturbation is used.

## Secondary descriptive results

Secondary analyses do not alter SUPPORT.

Selected Spearman associations with the prospective natural re-expression rate:

- R_axis: **-0.3644**
- R_ctx: **-0.3439**
- q10: **-0.3301**
- q25: **-0.3292**
- q75: **-0.3796**
- q90: **-0.3601**
- finite-ray fraction: **+0.3143**
- slow separation: **+0.3984**
- discovery step: **+0.1080**
- number of owner-divergent discovery steps: **+0.0708**
- selected pair index: **-0.0093**

Relative shell exposure again differs from radial accessibility:

- 1x R_ctx shell: approximately **-0.009**
- 2x: **+0.201**
- 4x: **+0.418**
- 8x: **+0.440**
- 16x: **+0.518**

This continues the recurring distinction between:

- radial distance to first behavioral exposure;
- broad context/owner accessibility at larger perturbation scales.

Slow separation is also predictive in this naturalistic population. Therefore a
high-information next question is whether q50 provides predictive information
**beyond** simple slow-separation magnitude and discovery-history variables.

That incremental-validity question was not preregistered here and must not be
answered post hoc from EI-BASIN-008.

## Mechanistic implication

EI-BASIN-005/006/007 established the controlled mechanism and transfer.

EI-BASIN-008 adds the missing prospective naturalistic link:

1. identical branches enter independent untargeted context histories;
2. their ordinary decisions and chapters naturally create different slow-state
   content;
3. some pairs later become behaviorally dormant under a shared context;
4. q50 is measured at that dormant state;
5. only afterward are independent shared-natural futures generated;
6. smaller q50 predicts a larger probability of future behavioral
   re-expression.

This substantially reduces dependence on experimental construction artifacts.

## What the operational occurrence rate means

The observed 102 / 128 rate is an occurrence rate only under the frozen
EI-BASIN-008 search process:

- four independent branch pairs per world;
- maximum 16 discovery steps;
- earliest-candidate selection.

It is **not** a universal natural frequency and should not be extrapolated to
other branching rates, horizons, environments, or real-world agent operation.

The experiment still uses paired counterfactual trajectories and a shared
prospective future for measurement. It is naturalistic relative to the earlier
targeted state generators, not a claim of passive real-world observation.

## Integrity

Post-run integrity checks are green:

- EI-008 diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-008 preregistration diff from `b357d14`: empty;
- fresh root family disjoint from prior EI-BASIN roots;
- discovery and future seed spaces disjoint;
- fresh seed spaces disjoint from checked prior spent namespaces;
- fresh discovery seed count: **16384**
- fresh future seed count: **8192**
- discovery branches byte-identical at initialization;
- discovery/future washes verified not to modify slow state directly;
- every selected candidate has natural owner-divergence history;
- every selected baseline is exact owner-equal at the shared midpoint;
- canonical rank is derived rather than hard-coded;
- deterministic regression suite:
  **294 / 294 PASS**.

## Interpretation boundary

The strongest defensible result is:

> under a fresh preregistered naturalistic paired-trajectory process, naturally
> arising dormant latent-memory states with smaller pre-future canonical q50
> have a higher prospective probability of behavioral re-expression under
> subsequent shared natural context dynamics.

This does not rescue EI-BASIN-003's formal NO-GO result.

It does not change EI-BASIN-004 from INCONCLUSIVE.

It does not establish universal natural occurrence frequency.

It does not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

## Next research question

The strongest next step is **incremental validity**, not another transfer test.

q50 now predicts re-expression across:

- controlled cached-wash outcomes;
- controlled isotropic-pulse outcomes;
- two memory-generation mechanisms;
- a prospective naturalistic process.

However, slow-separation magnitude is also associated with future
re-expression in EI-BASIN-008.

A new preregistered fresh-root experiment should therefore ask:

> Does q50 add prospective predictive information beyond slow-separation
> magnitude and simple discovery-history covariates?

A suitable primary test would freeze a small baseline model before fresh data,
then test the incremental contribution of q50 on a new root family.

EI-BASIN-008 itself must remain closed; its 102 states are now spent held-out
observations.

## Files

- development:
  `experiments/ei_basin008_naturalistic_occurrence_dev.py`
  `experiments/ei_basin008_naturalistic_outcome_dev.py`
- development result:
  `docs/experiments/EI-BASIN-008-naturalistic-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-008-naturalistic-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin008_naturalistic_prospective.py`
- raw held-out result:
  `runs/ei-basin008-naturalistic-heldout-v1/`
