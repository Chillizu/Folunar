# EI-BASIN-013 slow-geometry mechanism decomposition v1

Status: **SPENT-STATE DIAGNOSTIC / FORMAL SUPPORT UNCHANGED**

EI-BASIN-013 is formally closed as **SUPPORT**.

This document decomposes the 74 already-spent causal states to identify a
lower-dimensional mechanism behind the large slow-geometry intervention effect.

No result in this document changes, rescues, weakens, or reopens the formal
EI-BASIN-013 verdict.

## Formal result being decomposed

EI-BASIN-013 used an invariant-preserving q50-targeted slow-pair rotation.

Held-out primary result:

- causal states: **74**
- low-q50 slow-geometry re-expression mean: **0.73564**
- high-q50 slow-geometry mean: **0.55236**
- mean state-level contrast: **+0.18328**
- 100,000 one-sided state-level sign-flips
- extreme permutations: **0**
- corrected p: **9.9999e-06**
- verdict: **SUPPORT**

The present question is not whether the effect exists.

The question is:

> what geometric quantity most directly carries that causal effect?

## Predeclared first-stage descriptors

Four treatment-time descriptors were fixed before running the first
decomposition:

1. relative q50 gap;
2. weakest-branch cross-owner decision-boundary distance contrast;
3. weakest-branch prominence-threshold slack contrast;
4. projection of the slow treatment onto each branch's baseline nearest
   cross-owner boundary normal.

All descriptors are computed at treatment assignment and use no future outcome.

## First-stage association with state causal effect

### Relative q50 gap

Spearman association with state-level causal Delta:

    rho = **-0.0776**

Bootstrap 95% interval:

    **[-0.292, +0.143]**

Thus the magnitude of q50 separation itself does not explain why some states
show larger causal effects than others.

Fixed q50-gap quartile mean causal Delta:

- Q1: **0.2500**
- Q2: **0.1007**
- Q3: **0.2882**
- Q4: **0.0954**

There is no monotonic effect-size gradient.

### Baseline boundary-normal projection

Spearman:

    rho = **+0.0584**

Bootstrap 95%:

    **[-0.190, +0.297]**

A simple assignment-time projection onto the baseline nearest boundary normal
is therefore not sufficient.

### Prominence slack contrast

Spearman:

    rho = **+0.2230**

Bootstrap 95%:

    **[-0.016, +0.447]**

There is a weak trend, but the interval includes zero.

### Cross-owner boundary-distance contrast

Define branch-level distance to the current owner's strongest competing
different-owner boundary as:

    B =
      (best score of owner0 - best score of any other owner)
      / ||z_owner - z_other||

For an arm, use the weaker of its two branch distances.

Treatment-time contrast:

    C_B = B_high_q50 - B_low_q50

Spearman with state causal Delta:

    rho = **+0.2549**

Bootstrap 95%:

    **[+0.015, +0.471]**

Fixed quartile mean causal Delta:

- Q1: **0.1217**
- Q2: **0.0903**
- Q3: **0.1840**
- Q4: **0.3322**

This was the strongest of the predeclared assignment-time descriptors.

## Second-stage wash-robust boundary diagnostic

The first-stage result motivated one hypothesis-driven follow-up:

> does the cross-owner boundary-distance contrast survive the actual first
> matched future wash, immediately before the first prospective decision?

For every one of the 74 states and all 16 matched future environments:

1. reconstruct low/high EI-BASIN-013 slow-geometry arms;
2. apply the exact same first future wash used in the held-out experiment;
3. verify the wash does not change slow state;
4. before any decision or chapter, compute the weaker-branch signed
   cross-owner boundary distance in each arm;
5. define:
       C_B(e) = B_high(e) - B_low(e)

No outcome is used to construct the coordinate.

Total arm-environment pairs:

    **74 x 16 = 1184**

## Wash-robust state-level coordinate

For each state define:

    mean_C_B = mean over 16 future environments of C_B(e)

Association with the already-observed state causal Delta:

    Spearman rho = **+0.38884**

Bootstrap 95%:

    **[+0.144, +0.592]**

Using the median C_B instead:

    rho = **+0.37724**
    bootstrap95 = **[+0.130, +0.588]**

Using the fraction of environments with C_B > 0:

    rho = **+0.34954**
    bootstrap95 = **[+0.116, +0.551]**

Mean positive-environment fraction across states:

    **0.8421**

Thus the boundary-distance contrast not only survives many shared future
contexts; its wash-robust state-level average tracks causal effect size much
more clearly than the original q50 gap.

## Fixed quartile gradient

Fixed quartiles of mean_C_B produce mean state causal Delta:

- Q1: **0.0362**
- Q2: **0.1215**
- Q3: **0.1979**
- Q4: **0.3750**

This is a monotonic effect-size gradient.

The gradient is descriptive because it was observed on spent EI-BASIN-013
states.

It is nevertheless a strong candidate for a future prospective reaction
coordinate.

## Timing of the causal excess

The formal EI-BASIN-013 matched futures contained:

- 249 environments where the low-q50 arm eventually re-expressed and the
  high-q50 arm did not;
- 32 environments with the reverse eventual discordance.

Among the 249 low-only eventual cases, first divergence occurred at:

- step 0: **212**
- step 1: **23**
- step 2: **7**
- step 3: **7**

Thus approximately **85%** of the low-only eventual excess appears at the very
first future decision.

Among the 32 high-only eventual cases:

- step 0: **23**
- step 1: **5**
- step 2: **3**
- step 3: **1**

The causal effect therefore concentrates at exactly the temporal location where
the wash-robust boundary coordinate is measured.

## Environment-level step-0 directional test

A second descriptive analysis treats every matched environment separately.

Immediately after the first wash and before decision:

    C_B(e) > 0

means the high-q50 arm is farther from the original owner's nearest competing
owner boundary than the low-q50 arm.

Consider environments where exactly one treatment arm re-expresses at step 0.

Count:

    **395**

Of these:

- low-only at step 0: **345**
- high-only at step 0: **50**

Using only the frozen zero threshold:

    C_B(e) > 0 -> predict low-only
    C_B(e) < 0 -> predict high-only

Correct directional predictions:

    **383 / 395 = 96.96%**

No zero ties occurred.

Confusion counts:

- true low-only predicted low-only: **345**
- true low-only predicted high-only: **0**
- true high-only predicted high-only: **38**
- true high-only predicted low-only: **12**

Ranking AUC for C_B(e), low-only versus high-only step-0 discordance:

    **0.94017**

Across all 1184 environments, coding step-0 discordance as +1 low-only,
-1 high-only, and 0 otherwise:

    Spearman rho = **+0.48652**

This is descriptive and partly close to the deterministic decision rule, so it
must not be interpreted as an independent confirmatory test.

Its value is mechanistic localization.

## Prominence / None boundary audit

The 12 zero-threshold misclassifications initially suggested that an
owner-versus-None prominence boundary might be missing.

A follow-up defined the exact local owner stability distance as the smaller of:

1. cross-owner boundary distance;
2. owner-versus-None prominence-boundary distance.

Across all 1184 low-arm contexts:

- cross-owner limiting: **1184**
- prominence limiting: **0**

Across all 1184 high-arm contexts:

- cross-owner limiting: **1184**
- prominence limiting: **0**

Therefore the observed EI-BASIN-013 first-step mechanism is not controlled by
the prominence/None threshold.

The remaining 12 environment-level directional exceptions arise from
two-branch owner-cell geometry rather than an omitted None boundary.

## Mechanistic synthesis

The decomposition supports the following more specific picture.

### What q50 does

q50 remains a useful global/shared-context observability summary:

> how far one typically has to move shared context along frozen canonical
> directions before a dormant slow-state pair becomes behaviorally different.

It successfully identified causal slow rotations in EI-BASIN-013.

### What appears to drive the immediate effect

The effect size is better explained by what those slow rotations do to the
pair's placement relative to **different-owner decision-cell boundaries under
future shared contexts**.

The slow rotation changes the orientation of the latent difference.

A shared future wash then changes fast context while preserving slow state.

Under that context, the lower-q50 slow geometry is typically closer to, or more
likely to straddle, a cross-owner decision boundary than the higher-q50
geometry.

The two branch decisions therefore separate more often.

This explains why:

- q50 gap itself does not scale causal effect;
- wash-robust boundary-distance contrast does;
- most low-only causal excess appears on the first future decision;
- a one-dimensional boundary contrast almost determines the direction of
  step-0 discordance.

## Candidate lower-dimensional reaction coordinate

For a treated slow geometry S under future shared context e, define:

    B(S,e) =
      min over the two branches of
      signed distance from baseline owner0
      to its strongest different-owner decision boundary

For a matched low/high pair:

    C_B(e) = B(S_high,e) - B(S_low,e)

A state-level wash-robust contrast is:

    R_B = mean_e C_B(e)

over a frozen exogenous context ensemble.

On spent EI-BASIN-013 states:

    Spearman(R_B, causal Delta) = **+0.38884**

with bootstrap95:

    **[+0.144, +0.592]**

R_B is therefore the leading current low-dimensional mechanism candidate.

## Important boundary

R_B was identified and evaluated after observing EI-BASIN-013 outcomes.

It is **not** a prospectively validated reaction coordinate.

The 96.96% step-0 directional accuracy is also close to the local deterministic
decision geometry and should not be presented as a new independent discovery
p-value.

The defensible claim is:

> spent-state decomposition localizes the EI-BASIN-013 causal effect to
> cross-owner decision-boundary placement under shared future contexts, with a
> wash-robust boundary-distance contrast providing a substantially better
> effect-size coordinate than q50 gap itself.

## Recommended next experiment

Do not repeat EI-BASIN-013 with another angle or q50 threshold.

A higher-information fresh experiment should prospectively separate
**intervention selection** from **outcome contexts**.

One possible design:

1. discover a fresh natural dormant state;
2. construct invariant-preserving candidate slow rotations;
3. evaluate candidate rotations on a frozen **calibration context bank** that
   is disjoint from all outcome future seeds;
4. select / label slow rotations using only the lower-dimensional boundary
   coordinate R_B computed on that calibration bank;
5. require a prospectively frozen boundary-contrast gate;
6. test the selected low/high slow geometries on a completely independent
   matched future outcome bank;
7. use state-level causal inference exactly as in EI-BASIN-013.

This would ask whether the boundary coordinate can replace q50-targeted
high-dimensional axis search as the intervention-selection mechanism.

Only after geometry-only development on spent states should such an
EI-BASIN-014 contract be frozen.

## Files

- assignment-time decomposition:
  `experiments/ei_basin013_mechanism_decomposition.py`
- first-wash boundary decomposition:
  `experiments/ei_basin013_wash_robust_boundary_decomposition.py`
- environment-level step-0 boundary diagnostic:
  `experiments/ei_basin013_step0_boundary_coordinate.py`
- exact prominence/cross-owner stability audit:
  `experiments/ei_basin013_exact_decision_stability.py`
- raw diagnostic outputs:
  `runs/ei-basin013-slow-geometry-heldout-v1/*decomposition_v1.json`
  and
  `runs/ei-basin013-slow-geometry-heldout-v1/*coordinate_v1.json`
