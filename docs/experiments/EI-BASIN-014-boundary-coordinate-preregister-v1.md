# EI-BASIN-014 boundary-coordinate causal intervention contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-013 is formally closed as **SUPPORT**.

EI-BASIN-014 tests whether the lower-dimensional cross-owner boundary
coordinate identified in spent EI-BASIN-013 decomposition can prospectively
replace q50-targeted axis selection.

q50 is not permitted to influence intervention axis selection, arm labeling,
eligibility, or verdict.

## Research question

If two invariant-preserving slow-pair rotations are selected and labeled using
only their cross-owner boundary safety over an independent calibration context
bank, does the calibration-risk geometry show more future re-expression than
the calibration-safe geometry on a completely disjoint outcome bank?

Expected direction:

    boundary-risk -> higher future re-expression

## Prior statuses

Unchanged:

- EI-BASIN-003: 38 / 40 NO-GO
- EI-BASIN-004: INCONCLUSIVE
- EI-BASIN-005: SUPPORT
- EI-BASIN-006: SUPPORT
- EI-BASIN-007: SUPPORT
- EI-BASIN-008: SUPPORT
- EI-BASIN-009: SUPPORT
- EI-BASIN-010: SUPPORT
- EI-BASIN-011: NO-SUPPORT
- EI-BASIN-012: NO-SUPPORT
- EI-BASIN-013: SUPPORT

## Frozen natural dormant-state discovery

Reuse the established four-pair x sixteen-step natural discovery process.

A candidate is eligible only after genuine prior owner-decision divergence,
slow separation > 1e-12, and exact owner agreement under the shared fast
midpoint.

Each pair keeps its earliest candidate and each world keeps the earliest
candidate across pairs, tie-broken by lowest pair index.

If none exists:

    no_natural_dormant_state

## Fresh roots

Frozen block bases:

- block 0: **1300632838**
- block 1: **1310355700**
- block 2: **1320650661**
- block 3: **1330432690**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index

Total fresh worlds:

    **128**

## Discovery namespace

Frozen discovery namespace:

    **2871818795**

Discovery seed:

    root + 2871818795 + pair*100 + branch*40 + step

with pair 0..3, branch 0..1, step 0..15.

## Frozen slow intervention family

Reuse EI-BASIN-013 geometry unchanged:

- symmetric +/-15-degree slow-pair rotation
- frozen canonical decision basis
- slow midpoint preserved
- slow-pair separation magnitude preserved
- each branch slow norm preserved
- shared fast context unchanged at assignment
- all non-s branch fields unchanged
- baseline shared owner preserved
- existing slow-only controlled intervention semantics
- invariant tolerance: **1e-9**

No q50 bracketing or q50-gap criterion exists in EI-BASIN-014.

## Cross-owner boundary coordinate

For branch state x with baseline owner o under shared context e, define:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

For a treated slow-pair geometry S:

    B(S,e) = min(D_old, D_new)

Thus B is the weaker branch's signed distance to the strongest competing
different-owner decision boundary.

## Frozen calibration bank

Calibration namespace:

    **2968047538**

Contexts per state:

    **16**

Calibration seed:

    root + 2968047538 + context_index*20

Calibration contexts are geometry-only.

They apply one shared natural wash to obtain a shared fast context, but no
decision, chapter, or behavioral outcome is generated.

Because wash dynamics do not read or modify s, each calibration fast context
may be computed once per state/context and used exactly for every candidate
slow rotation.

## Frozen candidate-axis evaluation

For every frozen canonical basis axis:

1. construct symmetric +/-15-degree invariant-preserving slow rotations
2. require both rotations retain the original shared owner under the original
   shared fast midpoint
3. reject any invariant error >1e-9
4. evaluate B for both rotations across all 16 calibration contexts
5. label the lower-mean-B rotation risk
6. label the higher-mean-B rotation safe
7. define context contrast:
       C_B(e) = B_safe(e) - B_risk(e)
8. define:
       R_B = mean_e C_B(e)
9. record:
       positive_fraction = fraction_e[C_B(e) > 0]

## Frozen axis selection

Choose the candidate axis with maximum calibration R_B.

Tie-break:

    lowest canonical axis index

q50 is not consulted.

If no owner-preserving invariant-valid axis exists:

    no_boundary_calibration_axis

## Frozen calibration eligibility gate

Require both:

    R_B >= **0.030**

and:

    positive_context_fraction >= **14 / 16 = 0.875**

Otherwise exclude with:

- boundary_calibration_contrast_too_small
- boundary_calibration_direction_unstable

No alternate axis, angle, threshold, or context bank may be tried after a
state fails this frozen gate.

## Development basis

Development used 102 spent EI-BASIN-013 natural dormant states and no future
behavioral outcomes.

Development commit:

    671d0eb Develop EI-BASIN-014 boundary calibration

Development result under the final gate:

- eligible states: **59 / 102**
- blocks: **18 / 13 / 14 / 14**
- independent held-out geometry Bank-B mean contrast positive: **59 / 59**
- Bank-A mean contrast median: **0.06354**
- Bank-B mean contrast median: **0.06673**
- Bank-A/Bank-B mean contrast correlation before gating: **0.97728**
- maximum invariant error: approximately **1.33e-15**

q50 was computed only after selection as a diagnostic:

- boundary-risk also lower-q50: **51 / 59** under the final gate
- median q_safe - q_risk: **+0.29346**

q50 did not participate in selection or eligibility.

## Frozen arm assignment

After calibration selection and before any outcome seed is used:

- risk arm = lower calibration mean B
- safe arm = higher calibration mean B

At assignment, matched arms preserve:

- slow midpoint
- slow-pair separation magnitude
- old branch slow norm
- new branch slow norm
- shared fast context
- discovery history
- corresponding non-s state fields
- original shared owner
- absolute 15-degree rotation magnitude

They differ only in slow-pair orientation relative to the decision landscape.

## Fresh outcome future namespace

Frozen future namespace:

    **3075652147**

Outcome seed:

    root + 3075652147 + environment*20 + step

with environment 0..15 and step 0..3.

Outcome seeds are disjoint from discovery and calibration seeds.

Exact pre-preregistration audit found zero overlap across those three fresh
spaces and zero overlap with 22 checked spent/development seed spaces from
EI-BASIN-004 through EI-BASIN-014 development.

## Prospective matched outcomes

Each causal-eligible state receives exactly **16** matched future environments.

For every environment:

- risk/safe arms use the exact same environment/step seed sequence
- within an arm, both branches receive the same shared wash
- washes must not directly alter slow state
- re-expression = first exact owner divergence
- same-owner non-None decisions receive the ordinary owner chapter
- horizon = **4**

Calibration seeds are never reused as outcome seeds.

## Primary causal contrast

For each state:

    rate_risk = fraction of 16 outcome environments re-expressing
    rate_safe = fraction of 16 outcome environments re-expressing

Primary contrast:

    Delta_i = rate_risk - rate_safe

Expected direction:

    Delta_i > 0

Primary statistic:

    mean_Delta = mean_i Delta_i

## Primary paired sign-flip test

Use exactly **100000** one-sided state-level sign-flip permutations.

Frozen RNG seed:

    **425629133**

Corrected p-value:

    (1 + count(mean_perm >= mean_observed)) / (1 + 100000)

## Population gate

Run the primary causal analysis only if:

- at least **48** causal-eligible states total
- every block contributes at least **10** causal-eligible states

Otherwise verdict:

    INCONCLUSIVE

After observing fresh feasibility:

- no extra roots
- no extra discovery pairs
- no longer discovery horizon
- no alternate calibration namespace or extra calibration contexts
- no relaxed R_B threshold
- no relaxed 14/16 direction-stability gate
- no alternate rotation angle
- no q50-based rescue rule
- no extra outcome environments
- no longer outcome horizon

## Primary verdict

- SUPPORT iff population gate passes, mean_Delta > 0, and one-sided p <= 0.05
- NO-SUPPORT otherwise if population gate passes
- INCONCLUSIVE if population gate fails

No secondary result may rescue the primary verdict.

## Secondary descriptive analyses

Report but do not use for the primary verdict:

- natural dormant-state occurrence
- calibration eligibility and block balance
- calibration R_B distribution
- calibration positive-context fraction
- chosen axis distribution
- candidate axis count
- risk/safe outcome rates
- Delta sign counts
- matched environment discordance
- first divergence step
- q50 ordering and q50 gap after boundary selection
- relationship between calibration R_B and causal Delta
- invariant errors

No secondary p-value may alter the formal verdict.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate unchanged from frozen baseline
- canonical decision basis contract unchanged
- this preregistration unchanged from its commit
- fresh roots disjoint from prior EI-BASIN roots
- discovery/calibration/outcome seed spaces mutually disjoint
- those spaces disjoint from checked prior spent/development namespaces
- natural candidate contains genuine prior owner-divergent history
- baseline shared owner is exact
- intervention changes only s
- all slow invariants satisfy <=1e-9 error
- risk/safe labels fixed using calibration bank before outcomes
- q50 is not used by selection or eligibility
- outcome future seeds matched across risk/safe arms

## Interpretation boundary

SUPPORT would mean:

> a prospectively frozen owner-boundary calibration coordinate can select
> invariant-preserving slow geometries with different future re-expression
> risk on a seed-disjoint outcome bank.

This would strengthen the interpretation that the EI-BASIN-013 causal effect
is carried by latent placement relative to different-owner decision-cell
boundaries.

It would not establish a universal reaction coordinate or make q50 irrelevant.

NO-SUPPORT would mean the post-hoc EI-BASIN-013 boundary decomposition does not
prospectively replace q50-targeted selection under this frozen design.

EI-BASIN-013 remains SUPPORT regardless of EI-BASIN-014 outcome.