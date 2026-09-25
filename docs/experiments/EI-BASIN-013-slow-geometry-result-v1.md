# EI-BASIN-013 q50-targeted slow-geometry causal intervention result v1

Status: **SUPPORT**

This is the fresh held-out causal experiment preregistered in:

- `docs/experiments/EI-BASIN-013-slow-geometry-preregister-v1.md`
- preregistration commit:
  `949e009 Preregister EI-BASIN-013 slow-geometry causal test`

Development:

- `docs/experiments/EI-BASIN-013-slow-geometry-development-v1.md`
- commit:
  `74eb088 Develop EI-BASIN-013 slow-geometry intervention`

Held-out runner:

- `experiments/ei_basin013_slow_geometry_causal.py`
- commit:
  `346ed70 Implement EI-BASIN-013 slow-geometry causal runner`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

Prior causal statuses remain unchanged:

- EI-BASIN-011: **NO-SUPPORT**
- EI-BASIN-012: **NO-SUPPORT**

## Causal question

EI-BASIN-011 and EI-BASIN-012 both manipulated **fast context** in order to
change q50.

Neither supported a simple fast-context q50 causal-mediator interpretation.

EI-BASIN-013 instead directly manipulates the orientation of the latent
slow-state pair relative to the frozen decision landscape while preserving its
major scalar magnitude properties.

The preregistered question is:

> when two slow-pair geometries have the same midpoint, pair separation,
> individual branch slow norms, shared fast context, non-s branch state and
> baseline owner, does the geometry with lower q50 produce more future
> re-expression?

Expected direction:

    lower-q50 slow geometry -> higher future re-expression

## Intervention invariants

For each natural dormant state define:

    m = (s_old + s_new) / 2
    d = s_new - s_old

The intervention rotates only the component of d orthogonal to m.

The component of d parallel to m is held fixed.

This preserves:

- slow midpoint m;
- slow-pair separation ||d||;
- m dot d;
- ||s_old||;
- ||s_new||.

The rotation angle is frozen at:

    **15 degrees**

The shared fast context is unchanged.

Treatment is applied using the repository's existing:

    folunar.ei_basin002._apply_s_only

which explicitly verifies that f, Q and rank are unchanged and only s is
modified.

## Frozen q50-targeted axis selection

For every frozen canonical decision basis axis:

1. project the axis orthogonal to the slow midpoint direction;
2. project it orthogonal to the current rotatable slow-difference direction;
3. use the normalized residual as a candidate transverse rotation direction;
4. construct symmetric +15 / -15 degree slow-pair rotations;
5. require both rotated pairs:
   - remain dormant;
   - retain the original baseline shared owner;
   - satisfy all invariant guards;
6. compute q50 for both rotated pairs;
7. require:
       q_low < q0 < q_high

Among all viable axes, choose the one maximizing:

    (q_high - q_low) / q0

Tie-break by lowest canonical axis index.

This choice is entirely pre-outcome.

Primary causal eligibility then requires:

    relative q50 gap >= 0.10

## Fresh population

Exactly 128 fresh worlds were instantiated under the frozen roots:

- 1200360618
- 1210248322
- 1220286981
- 1230152815

Naturally arising dormant states found:

    **102 / 128**

Operational occurrence rate:

    **0.796875**

Primary slow-geometry causal states:

    **74**

Block counts:

- block 0: **21**
- block 1: **17**
- block 2: **17**
- block 3: **19**

The preregistered population gate required:

- at least 48 causal states total;
- at least 10 causal states in every block.

Both conditions passed.

Primary exclusions:

- no natural dormant state: **26**
- chosen q50 gap <10%: **28**
- no owner-preserving bracketing axis: **0**
- insufficient finite probe rays: **0**

Thus every q50-eligible fresh natural state had at least one owner-preserving
bracketing slow-rotation axis; 74 of 102 met the stronger frozen 10% q50-gap
gate.

## Treatment geometry achieved

Chosen relative q50 gap:

- minimum: **0.10346**
- median: **0.47594**
- mean: **0.71800**
- maximum: **6.55613**

Absolute q50 summaries:

### low-q50 slow geometry

- minimum: **0.00572**
- median: **0.53408**
- mean: **0.70182**
- maximum: **2.14686**

### baseline q50

- minimum: **0.06931**
- median: **0.93017**
- mean: **1.03175**
- maximum: **2.61526**

### high-q50 slow geometry

- minimum: **0.20026**
- median: **1.05207**
- mean: **1.18822**
- maximum: **2.80609**

The median selected fresh q50 contrast is therefore substantial.

The intervention does not merely pass the 10% floor narrowly.

## Invariant integrity

Maximum observed invariant error across primary fresh interventions:

    **8.88e-16**

This is far below the preregistered 1e-9 tolerance.

Therefore the held-out causal arms preserve, to numerical precision:

- slow midpoint;
- pair separation magnitude;
- old branch slow norm;
- new branch slow norm.

The shared fast context and non-s branch fields are also held fixed by the
slow-only intervention helper.

Median original slow separation among the 74 primary states:

    **0.80053**

That scalar magnitude is unchanged by treatment.

## Prospective matched futures

Every causal state receives 16 matched future environments.

For each environment:

- low/high slow-geometry arms receive the exact same future seed sequence;
- within an arm, the two branches receive the same wash;
- washes do not directly change slow state;
- re-expression is first exact owner divergence;
- same-owner chapters proceed normally.

Thus the slow-geometry treatment persists into the future process rather than
being directly overwritten by the wash.

## Primary causal result

For each state:

    Delta_i =
      reexpression_rate_low_q50_slow_geometry
      - reexpression_rate_high_q50_slow_geometry

Observed arm means:

- low-q50 slow geometry:
  **0.7356418919**
- high-q50 slow geometry:
  **0.5523648649**

Observed mean state-level contrast:

    **mean Delta = +0.1832770270**

This is an approximately **18.3 percentage-point** increase in future
re-expression for the lower-q50 slow geometry under the frozen matched future
process.

## Primary sign-flip test

The preregistered state-level one-sided sign-flip test used:

- **100,000** permutations;
- RNG seed **3830432563**.

Permuted mean contrasts at least as large as observed:

    **0 / 100,000**

With the frozen +1 correction:

    **p = 0.0000099999**

The frozen SUPPORT rule required:

- population gate passes;
- mean Delta > 0;
- one-sided p <= 0.05.

All conditions pass.

Therefore:

# **EI-BASIN-013 = SUPPORT**

## State-level effect distribution

Across 74 primary causal states:

- Delta > 0: **47**
- Delta = 0: **19**
- Delta < 0: **8**

The effect is therefore not driven by a single or tiny subset of positive
states.

## Matched environment discordance

Across all 74 x 16 matched environments:

- low-q50 arm re-expressed while high-q50 did not:
  **249**
- high-q50 arm re-expressed while low-q50 did not:
  **32**

This secondary paired discordance strongly agrees with the primary state-level
effect direction.

It is descriptive only; the formal verdict remains based on the preregistered
state-level sign-flip test.

## Intervention orientation and axis diversity

The lower-q50 arm was:

- +15-degree rotation in **34** states;
- -15-degree rotation in **40** states.

Thus lower q50 is not mechanically tied to one rotation sign.

Viable owner-preserving bracketing candidate axes/state:

- minimum: **1**
- median: **25**
- mean: **24.14**
- maximum: **44**

Chosen axes are distributed across many canonical dimensions rather than
collapsing onto one fixed axis.

This reduces concern that the result is a single-axis artifact.

## Relationship to EI-BASIN-011 and EI-BASIN-012

The three causal experiments now separate fast-context and slow-geometry
interventions.

### EI-BASIN-011

Pre-wash q50-targeted fast-context intervention:

    **NO-SUPPORT**

A later diagnostic found severe first-wash treatment washout.

### EI-BASIN-012

Post-wash decision-time q50-targeted fast-context intervention:

    **NO-SUPPORT**

This removed the dominant washout mechanism but still did not support the
causal claim.

### EI-BASIN-013

Invariant-preserving q50-targeted **slow-geometry** intervention:

    **SUPPORT**

Therefore the full causal evidence does **not** support a simple statement that
"lower q50 itself, regardless of how it is produced, causes re-expression."

Instead, it supports a more specific mechanistic interpretation:

> the orientation of the latent slow-state pair relative to the decision
> landscape is causally relevant to future behavioral re-expression, and q50 is
> a useful pre-outcome observability readout of that manipulated geometry.

## What EI-BASIN-013 establishes

Within this frozen model/process, the experiment supports a causal role for
latent slow-pair geometry beyond scalar slow-difference magnitude.

The treatment preserves:

- midpoint;
- separation magnitude;
- individual slow norms;
- shared fast context;
- non-s state fields;
- baseline owner;

yet substantially changes future re-expression.

Therefore scalar latent-difference magnitude alone is insufficient to explain
future susceptibility.

Orientation/placement relative to the decision landscape matters.

## What EI-BASIN-013 does not establish

The intervention is explicitly **q50-targeted**.

The canonical axis is selected to maximize pre-outcome q50 contrast.

Therefore the result does not establish that q50 itself is the unique causal
mediator.

The rotation changes a high-dimensional slow geometry, of which q50 is one
readout.

Other correlated geometric features may carry some or all of the causal
mechanism.

The intervention is also artificial:

- it directly edits latent slow state;
- it does not arise from a natural chapter sequence;
- it tests a controlled mechanistic counterfactual, not ecological frequency.

The result does not imply:

- universal transfer to unrelated architectures;
- real-world agent applicability;
- curiosity;
- boredom;
- desire;
- awareness;
- consciousness;
- selfhood;
- any anthropomorphic property.

## Strongest current synthesis

The evidence now supports the following layered account:

1. experience can create persistent latent slow-state differences;
2. those differences can be behaviorally dormant under the current context;
3. q50 predicts when dormant differences are likely to re-express;
4. q50 adds information beyond slow-separation magnitude/history;
5. frozen q50-augmented scores improve fresh probability prediction;
6. directly manipulating fast context to lower q50 does not reliably change
   future behavior;
7. directly rotating the latent slow-pair geometry while preserving scalar
   magnitude properties **does** causally change future re-expression in the
   predicted q50 direction.

The most defensible mechanistic reading is:

> q50 is a predictive coordinate of a causally relevant latent slow-state
> geometry, rather than a simple standalone fast-context causal variable.

## Integrity

Post-run integrity checks are green:

- EI-008 candidate diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-013 preregistration diff from `949e009`: empty;
- fresh roots disjoint from prior EI-BASIN roots;
- fresh discovery/future spaces disjoint from each other;
- exact post-run audit against 18 checked spent EI-BASIN-004 through
  EI-BASIN-012 seed spaces:
  - discovery collisions: **0**
  - future collisions: **0**
  - fresh discovery/future internal collisions: **0**
- fresh discovery seeds: **16384**
- fresh future seeds: **8192**
- slow-only intervention semantic guard passed;
- invariant maximum error:
  **8.88e-16**
- arm labels fixed before future outcomes;
- low/high futures matched by seed;
- tracked deterministic regression suite:
  **294 / 294 PASS**.

Unrelated concurrent workspace modifications and untracked PTY/SAFE/SK/GR/OWN
files were deliberately left untouched.

## Next research question

The next step should not simply repeat EI-BASIN-013 with another angle or q50
threshold.

The highest-information question is now **mechanism decomposition inside slow
geometry**:

> which component of the slow-pair orientation is causally responsible for the
> large EI-BASIN-013 effect?

A useful spent-state decomposition should test, without reopening the held-out
verdict:

- whether causal effect size tracks q50 gap;
- whether it tracks movement relative to specific owner-boundary normals;
- whether the chosen rotation changes local score-landscape margins beyond q50;
- whether the causal effect can be reproduced by a lower-dimensional frozen
  reaction coordinate rather than full axis search.

Only after identifying a prospective low-dimensional mechanism should another
fresh causal experiment be preregistered.

EI-BASIN-013 itself is now closed as SUPPORT.

## Files

- development scripts:
  - `experiments/ei_basin013_slow_geometry_dev.py`
  - `experiments/ei_basin013_slow_geometry_q50ray_dev.py`
  - `experiments/ei_basin013_slow_geometry_targeted_dev.py`
- development report:
  `docs/experiments/EI-BASIN-013-slow-geometry-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-013-slow-geometry-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin013_slow_geometry_causal.py`
- raw held-out result:
  `runs/ei-basin013-slow-geometry-heldout-v1/`
