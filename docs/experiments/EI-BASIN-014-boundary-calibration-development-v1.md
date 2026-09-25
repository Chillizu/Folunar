# EI-BASIN-014 boundary-coordinate calibration-bank development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-013 STATES ARE SPENT**

EI-BASIN-013 is formally closed as **SUPPORT**.

Its spent-state mechanism decomposition identified a lower-dimensional candidate
reaction coordinate based on cross-owner decision-boundary placement under
shared future contexts.

EI-BASIN-014 development asks whether that boundary coordinate can replace
q50-targeted axis selection prospectively.

No future behavioral outcome is inspected during this development phase.

## Motivation

EI-BASIN-013 established a causal effect for invariant-preserving slow-pair
orientation changes.

Spent decomposition showed:

- q50 relative gap does not scale causal effect:
  rho approximately **-0.078**
- wash-robust owner-boundary contrast does:
  rho approximately **+0.389**
- most low-only excess begins at the first future decision
- environment-level step-0 discordance direction is almost completely localized
  by the sign of the pre-decision cross-owner boundary contrast

This suggests a more direct mechanism hypothesis:

> slow geometry matters because it changes how the two branch states sit
> relative to different-owner decision-cell boundaries under shared contexts.

## Candidate reaction coordinate

For a slow geometry S and shared context e, define branch-level signed distance
from baseline owner o to its strongest different-owner competitor:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

Define pair safety:

    B(S,e) = min(D_old, D_new)

For matched candidate slow rotations A and B:

    C_B(e) = B(S_safe,e) - B(S_risk,e)

The calibration-bank mean contrast is:

    R_B = mean_e C_B(e)

The arm with smaller mean B over the calibration bank is labeled **risk**.

The arm with larger mean B is labeled **safe**.

This definition does not use q50 or any future behavioral outcome.

## Fixed slow intervention family

Reuse the EI-BASIN-013 intervention geometry unchanged:

- symmetric +/-15-degree slow-pair rotations
- slow midpoint preserved
- slow-pair separation magnitude preserved
- each branch slow norm preserved
- shared fast context unchanged at assignment
- all non-s branch state fields unchanged
- baseline shared owner preserved
- frozen canonical decision basis
- existing `_apply_s_only` intervention semantics

Thus EI-BASIN-014 development changes only the **axis-selection coordinate**.

## Development population

Use all q50-eligible naturally discovered EI-BASIN-013 states:

    **102 spent natural dormant states**

The formal EI-BASIN-013 outcomes are not used in calibration-bank selection or
feasibility.

## Independent calibration banks

Two geometry-only banks are used.

### Bank A

Namespace:

    **2463844588**

Contexts per state:

    **16**

Seed:

    root + 2463844588 + context_index*20

Bank A is used to:

- evaluate every owner-preserving canonical slow-rotation axis
- label +/- rotation as risk/safe from mean B
- choose the axis with maximum mean boundary contrast

### Bank B

Namespace:

    **2554113669**

Contexts per state:

    **16**

Seed:

    root + 2554113669 + context_index*20

Bank B does not participate in selection.

It is used only to evaluate geometry generalization of the frozen Bank-A
selection.

The two banks are disjoint.

An exact development collision audit found:

- Bank A / Bank B overlap: **0**
- Bank A collisions with checked EI-BASIN-004..013 seed spaces: **0**
- Bank B collisions with checked EI-BASIN-004..013 seed spaces: **0**

Each bank contains 2048 distinct seeds over the 128 EI-BASIN-013 root family.

## Efficient but exact context evaluation

The shared wash implementation changes fast/Q/rank but does not read or modify
slow state.

Therefore, for one state and calibration seed, the post-wash shared fast
context is identical for all candidate slow rotations.

Development computes each calibration wash exactly once per state/context, then
evaluates each candidate slow geometry analytically under that exact post-wash
fast context.

This is semantically equivalent to separately washing every treated arm and is
substantially cheaper.

## Bank-A candidate selection

For every canonical basis axis:

1. construct symmetric +/-15-degree invariant-preserving slow rotations
2. require both rotations retain the baseline shared owner under the original
   shared fast midpoint
3. evaluate B for both rotations over all 16 Bank-A contexts
4. label the lower-mean-B rotation risk
5. label the higher-mean-B rotation safe
6. define:
       mean_contrast_A = mean(B_safe - B_risk)
7. choose the axis with maximum mean_contrast_A
8. tie-break by lowest canonical axis index

No q50 value is used in this choice.

## Basic feasibility

All spent states had at least one owner-preserving candidate rotation:

    **102 / 102**

Maximum slow-invariant error:

    **1.33e-15**

Bank-A selected mean contrast:

- q10: **0.00258**
- median: **0.03661**
- q90: **0.10168**

Bank-B held-out mean contrast for the Bank-A-selected axis:

- q10: **0.00218**
- median: **0.03429**
- q90: **0.09938**

Bank-B mean contrast remains positive in:

    **101 / 102**

states.

Pearson correlation between selected Bank-A and Bank-B mean contrasts:

    **0.97728**

This indicates very strong geometry generalization across independent context
banks.

## Context-direction stability

Across all eligible states:

Bank-A positive-context fraction:

- median: **1.0**
- q10: **0.9375**

Bank-B positive-context fraction:

- median: **1.0**
- q10: **0.9375**

Thus the selected risk/safe labeling is usually stable across nearly all
calibration contexts rather than being driven by a few outliers.

## Frozen development gate recommendation

Prelisted absolute Bank-A mean-contrast thresholds gave:

### >=0.005

- states: 88
- blocks: 26 / 19 / 20 / 23
- Bank-B mean positive: 88 / 88

### >=0.010

- states: 77
- blocks: 23 / 16 / 18 / 20
- Bank-B mean positive: 77 / 77

### >=0.020

- states: 66
- blocks: 20 / 13 / 16 / 17
- Bank-B mean positive: 66 / 66

### >=0.030

- states: **59**
- blocks: **18 / 13 / 14 / 14**
- Bank-B mean positive: **59 / 59**
- Bank-A positive-context fraction minimum: **0.875**
- Bank-B positive-context fraction minimum: **0.8125**
- Bank-B positive-context fraction >=0.875: **58 / 59**
- Bank-A mean contrast median: **0.06354**
- Bank-B mean contrast median: **0.06673**

### >=0.050

- states: 43
- blocks: 11 / 11 / 10 / 11

The 0.050 threshold falls below the existing 48-state primary population gate
in spent development.

Freeze the recommended prospective calibration gate:

    mean_contrast_A >= **0.030**

and additionally require:

    positive_context_fraction_A >= **14/16 = 0.875**

The second condition prevents an axis from passing because of a small number of
extreme calibration contexts.

On spent development, all 59 states passing the 0.030 mean-contrast threshold
also pass the 14/16 direction-stability rule.

Final development yield:

    **59 / 102**

Block counts:

    **18 / 13 / 14 / 14**

Independent Bank-B mean contrast remains positive:

    **59 / 59**

## Relationship to q50

q50 is not used for selection or eligibility.

As a post-selection geometry diagnostic only:

Across all 102 states, the Bank-A boundary-risk arm is also lower-q50 in:

    **89 / 102**

states.

Under the recommended 0.030 calibration gate:

    **51 / 59**

boundary-risk arms are also lower-q50.

Median:

    q_safe - q_risk = **+0.29346**

under the 0.030 gate.

Therefore the boundary coordinate overlaps strongly with q50 ordering but is not
identical to it.

This is the intended decomposition:

- q50 = broader observability summary
- R_B = more local owner-boundary mechanism candidate

## Proposed fresh causal design

A future EI-BASIN-014 experiment should use:

- fresh natural dormant states
- fresh discovery seeds
- one frozen **16-context calibration bank**
- a completely disjoint **16-environment outcome future bank**

For each state:

1. enumerate invariant-preserving +/-15-degree canonical slow rotations
2. preserve original shared owner at assignment
3. evaluate each candidate on the calibration bank only
4. choose the candidate axis maximizing mean R_B contrast
5. label risk/safe using calibration mean B only
6. require:
       mean calibration contrast >= 0.030
       positive calibration contexts >= 14/16
7. freeze arms before any outcome seed is generated/read
8. run risk/safe arms through a disjoint 16 x 4-step shared-natural future bank
9. test:
       rate_risk - rate_safe > 0
   using state-level paired sign-flip inference

q50 may be reported descriptively but must not influence axis selection, labels,
eligibility, or verdict.

## Interpretation boundary

A future SUPPORT result would show that a lower-dimensional owner-boundary
calibration coordinate can prospectively select slow geometries with different
future re-expression risk.

That would materially strengthen the mechanistic interpretation of
EI-BASIN-013.

It would still not establish:

- a universal reaction coordinate
- transfer to unrelated architectures
- q50 as irrelevant
- subjective or anthropomorphic properties

A future NO-SUPPORT result would show that the spent-state boundary
decomposition does not prospectively replace q50-targeted selection under the
frozen calibration-bank design.

## File

- development runner:
  `experiments/ei_basin014_boundary_calibration_dev.py`
