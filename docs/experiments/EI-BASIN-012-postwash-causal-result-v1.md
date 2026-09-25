# EI-BASIN-012 post-wash decision-time causal intervention result v1

Status: **NO-SUPPORT**

This is the fresh held-out causal experiment preregistered in:

- `docs/experiments/EI-BASIN-012-postwash-causal-preregister-v1.md`
- preregistration commit:
  `8c30aa5 Preregister EI-BASIN-012 decision-time causal test`

Development:

- `docs/experiments/EI-BASIN-012-postwash-causal-development-v1.md`
- commit:
  `4260b71 Develop EI-BASIN-012 post-wash causal intervention`

Held-out runner:

- `experiments/ei_basin012_postwash_causal.py`
- commit:
  `7e6f715 Implement EI-BASIN-012 decision-time causal runner`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

EI-BASIN-011 remains formally closed as **NO-SUPPORT**.

## Causal question

EI-BASIN-011 applied a q50-targeted shared-fast intervention before the first
future wash. A spent-state diagnostic showed that the first wash usually
destroyed or reversed that treatment geometry before the first future decision.

EI-BASIN-012 removes that specific washout pathway.

For every candidate future environment:

1. the natural shared step-0 wash happens first;
2. the post-wash baseline must still be dormant;
3. the frozen q50-targeted intervention is then applied immediately before the
   decision;
4. low/high arms must retain the same post-wash owner;
5. the common step-0 owner chapter is executed normally;
6. downstream re-expression is followed over matched steps 1..3.

The preregistered expected direction was:

    lower decision-time q50 -> higher downstream re-expression

## Fresh naturalistic population

Exactly 128 fresh worlds were instantiated under frozen roots:

- 1100726735
- 1110247077
- 1120860509
- 1130745466

Naturally arising dormant states found:

    **98 / 128**

Operational occurrence rate:

    **0.765625**

A primary causal state also required at least four intervention-eligible
post-wash environments out of the frozen 16 candidate environments.

Primary causal states:

    **67**

Block counts:

- block 0: **17**
- block 1: **14**
- block 2: **16**
- block 3: **20**

The preregistered population gate required:

- at least 48 primary causal states total;
- at least 10 primary states in every block.

Both conditions passed.

Primary state-level exclusions:

- no natural dormant state: **30**
- fewer than four post-wash intervention-eligible environments: **31**
- insufficient finite canonical rays: **0**

No extra roots, environments, alternate ray, alternate alpha or relaxed q50
gap were added.

## Frozen decision-time treatment

For every selected environment:

1. apply the step-0 shared natural wash;
2. require the post-wash pair to remain dormant;
3. compute post-wash q50 q0;
4. select the canonical finite ray whose first-exposure radius is closest to q0;
5. use the inherited frozen symmetric dose:
       alpha = 0.25
6. construct equal-distance plus/minus shared-fast interventions;
7. require both endpoints retain the post-wash baseline owner;
8. require:
       q_low < q0 < q_high
9. require:
       (q_high - q_low) / q0 >= 0.05
10. label low/high q50 before the common-owner chapter and before all downstream
    outcomes.

Each primary state used exactly the first four eligible environments by
environment index.

Thus every primary state contributed exactly four matched low/high treatment
comparisons.

## Geometry manipulation achieved

Across the selected primary environments, relative q50 separation:

- minimum: **0.05241**
- median: **0.24220**
- mean: **0.30408**
- maximum: **1.21749**

Therefore the decision-time treatment did not fail because q50 geometry moved
only negligibly.

Low-q50 endpoint orientation:

- plus endpoint: **153**
- minus endpoint: **115**

The low-q50 treatment was therefore not mechanically tied to one fixed
canonical sign.

## Primary causal result

For each primary state:

    Delta_i =
      downstream_reexpression_rate_low_q50
      - downstream_reexpression_rate_high_q50

Each rate is based on exactly four matched environments and downstream future
steps 1..3 after the treatment-time common-owner decision/chapter.

Observed arm means:

- low-q50 arm: **0.18657**
- high-q50 arm: **0.17164**

Observed state-level mean contrast:

    **mean Delta = +0.0149253731**

The point estimate is in the preregistered direction, but small.

The preregistered one-sided state-level sign-flip test used:

- **100,000** permutations;
- RNG seed **608250207**.

Permuted mean contrasts at least as large as observed:

    **20,260 / 100,000**

Corrected one-sided p-value:

    **p = 0.2026079739**

The frozen SUPPORT rule required:

- population gate passes;
- mean Delta > 0;
- one-sided p <= 0.05.

The population and directional criteria passed, but the preregistered
significance criterion did not.

Therefore:

# **EI-BASIN-012 = NO-SUPPORT**

## State-level effect distribution

Across the 67 primary causal states:

- Delta > 0: **4**
- Delta = 0: **61**
- Delta < 0: **2**

The high zero count reflects the deliberately fixed four-environment
state-level design and the relatively low downstream event rate.

This was part of the frozen design and cannot be altered after the result.

## Matched environment discordance

Across the 268 selected matched environments:

- low-q50 arm re-expressed while high-q50 did not: **7**
- high-q50 arm re-expressed while low-q50 did not: **3**

This secondary environment-level count is directionally consistent with the
preregistered hypothesis, but it is not the preregistered inferential unit and
cannot rescue the state-level NO-SUPPORT verdict.

## Step-0 common-owner chapter

The treatment was applied after the shared wash and immediately before the
common-owner decision/chapter.

Mean change in within-pair slow separation across the step-0 chapter:

- low-q50 arm: **-0.15896**
- high-q50 arm: **-0.15851**

Median change:

- low-q50 arm: **-0.04992**
- high-q50 arm: **-0.04593**

These secondary summaries are extremely similar across arms.

They suggest that the q50-targeted fast-context difference does not obviously
produce a large differential effect on the magnitude of the latent slow-state
pair during the common-owner chapter.

This is descriptive only and not a preregistered mediation test.

## Interpretation

EI-BASIN-012 materially sharpens the causal picture.

EI-BASIN-011 could plausibly fail because the treatment was applied before a
natural wash that largely destroyed the treatment geometry.

EI-BASIN-012 removes that specific explanation:

- the shared natural wash happens first;
- q50 is then deliberately separated at the actual decision-time context;
- the treatment arms enter the same immediate owner decision;
- the treatment is allowed to propagate through the normal common-owner chapter;
- only subsequent matched dynamics are scored.

Even under this timing, the frozen causal claim is not supported.

Therefore the evidence now weighs more strongly against a simple interpretation
in which q50 itself is a directly manipulable fast-context mediator of later
re-expression.

## Relationship to predictive evidence

EI-BASIN-012 does not invalidate the predictive results.

The established predictive findings remain:

- q50 prospectively ranks re-expression risk;
- q50 transfers across context and memory-generation families;
- q50 adds information beyond slow-separation/history;
- frozen q50-augmented probability scores improve fresh held-out log loss.

The two causal interventions now show:

- EI-BASIN-011:
  pre-wash fast-context q50 treatment -> **NO-SUPPORT**
- EI-BASIN-012:
  post-wash decision-time fast-context q50 treatment -> **NO-SUPPORT**

The strongest current synthesis is therefore:

> q50 is a robust predictive observability coordinate, but two preregistered
> attempts to make q50 itself the manipulated fast-context causal treatment
> have not supported a simple direct-mediator interpretation.

## Remaining plausible mechanisms

At least three explanations remain compatible with the full evidence.

### 1. q50 is primarily a predictive marker of slow-pair geometry

The fixed latent slow-state pair may contain the causal structure that governs
future susceptibility. q50 summarizes how that structure is expressed under a
current context but manipulating fast context alone does not reproduce it.

### 2. q50 is one readout of a broader decision landscape

The intervention moves q50 along one frozen canonical ray, but other features
of the high-dimensional decision landscape may be the actual causal variables.

### 3. the causal effect exists but is smaller / more conditional than this
frozen design can resolve

The primary point estimate is positive and environment-level discordance is
directionally positive, but the preregistered state-level test is not
significant.

This possibility cannot be upgraded to support without a new prospective
experiment.

## What should not happen next

Do not:

- reinterpret EI-BASIN-012 as SUPPORT;
- switch to environment-level inference post hoc;
- increase environments/state and rerun the same fresh roots;
- relax the four-environment state gate;
- tune alpha, q50 gap or canonical ray using the observed causal outcome;
- treat the positive point estimate as causal confirmation.

EI-BASIN-012 is closed as NO-SUPPORT.

## Highest-information next diagnostic

The next step should discriminate **slow-geometry marker** versus
**fast-context mediator** rather than perform another nearby fast-context
intervention.

A useful spent-state diagnostic is to measure whether the step-0 q50 treatment
produces any meaningful corresponding **arm-to-arm slow-state divergence after
the common-owner chapter**.

If corresponding low/high branch slow vectors remain nearly identical after the
chapter, then the decision-time fast-context treatment has little persistent
pathway into the latent state before the next wash.

That would strongly motivate a future causal design that manipulates or matches
the **slow-state geometry itself**, rather than another q50-only fast-context
treatment.

Any such causal experiment requires a new preregistration and fresh namespace.

## Integrity

Post-run integrity checks are green:

- EI-008 candidate diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-012 preregistration diff from `8c30aa5`: empty;
- fresh roots disjoint from prior EI-BASIN roots;
- fresh discovery/future spaces disjoint from each other and checked spent
  EI-BASIN-004 through EI-BASIN-011 spaces;
- fresh discovery seeds: **16384**
- fresh future seeds: **8192**
- treatment occurs after the step-0 shared wash;
- treatment changes only shared fast context at assignment;
- treatment displacement is symmetric;
- endpoint shared owner preserved;
- low/high labels fixed before chapter/outcomes;
- exactly four eligible environments/state used;
- downstream seeds matched across low/high arms;
- tracked deterministic regression suite:
  **294 / 294 PASS**.

The current shared workspace also had **303 / 303** discoverable tests passing,
including 9 unrelated untracked PTY tests from parallel work. Those additional
tests are not part of the historical Folunar tracked regression baseline.

Unrelated concurrent workspace changes were deliberately left untouched.

## Files

- development:
  `experiments/ei_basin012_postwash_causal_dev.py`
- development report:
  `docs/experiments/EI-BASIN-012-postwash-causal-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-012-postwash-causal-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin012_postwash_causal.py`
- raw held-out result:
  `runs/ei-basin012-postwash-causal-heldout-v1/`
