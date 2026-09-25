# EI-BASIN-015 boundary-coordinate confirmatory causal result v1

Status: **SUPPORT**

This is the fresh confirmatory experiment preregistered in:

- `docs/experiments/EI-BASIN-015-boundary-coordinate-preregister-v1.md`
- preregistration commit:
  `8d52809 Preregister EI-BASIN-015 boundary confirmation`

Population design:

- `docs/experiments/EI-BASIN-015-population-design-v1.md`
- commit:
  `656d333 Design EI-BASIN-015 eligibility accrual`

Held-out runner:

- `experiments/ei_basin015_boundary_coordinate_confirm.py`
- commit:
  `89db82f Implement EI-BASIN-015 staged boundary confirmation`

EI-BASIN-014 remains permanently **INCONCLUSIVE**.

## Confirmatory question

EI-BASIN-015 asks whether the owner-boundary calibration coordinate identified
after EI-BASIN-013 can prospectively replace q50-targeted intervention
selection.

The intervention mechanism is unchanged from EI-BASIN-014:

- invariant-preserving +/-15-degree slow-pair rotations
- frozen canonical axis family
- calibration-only owner-boundary coordinate R_B
- risk = lower calibration mean boundary safety
- safe = higher calibration mean boundary safety
- calibration gate R_B >=0.030
- at least 14/16 calibration contexts with positive risk/safe contrast

q50 is not used for:

- axis selection
- arm labeling
- eligibility
- population accrual
- verdict

q50 is computed only after calibration selection as a secondary diagnostic.

## Eligibility-only staged accrual

Sample size was designed from EI-BASIN-014 **eligibility yield only**.

No EI-BASIN-014 outcome effect size was used.

Stage 1 opened exactly:

    **64 worlds/block = 256 worlds**

and ran only:

- natural dormant-state discovery
- calibration axis selection
- calibration eligibility

No outcome future was generated before the Stage-1 population gate was
evaluated.

Stage-1 eligibility result:

- block 0: **27**
- block 1: **24**
- block 2: **25**
- block 3: **28**

Total:

    **104 eligible states**

The frozen population gate required:

- >=48 eligible states total
- >=10 eligible states in every block

Both conditions passed immediately at Stage 1.

Therefore:

- accrual stopped at **64 worlds/block**
- Stage 2 was never opened
- reserved seed indices 64..111 were never used

Direct output audit:

- eligibility rows: **256**
- maximum used seed index: **63**
- Stage-2 eligibility rows: **0**
- outcome rows: **104**
- Stage-2 outcome rows: **0**

Only after the Stage-1 population was frozen did the runner open the outcome
future bank.

## Fresh naturalistic population

Natural dormant states found:

    **192 / 256 = 75.0%**

Primary calibration-eligible causal states:

    **104 / 256 = 40.625%**

Final eligible block counts:

    **27 / 24 / 25 / 28**

Primary exclusions:

- no natural dormant state: **64**
- calibration mean contrast <0.030: **84**
- calibration direction unstable: **3**
- no owner-preserving calibration axis: **1**

The larger fresh family therefore solved the EI-BASIN-014 population-balance
failure without changing any mechanism threshold.

## Calibration geometry

Among 104 causal-eligible states:

Calibration mean boundary contrast R_B:

- minimum: **0.03030**
- median: **0.07094**
- mean: **0.07792**
- maximum: **0.22870**

Calibration positive-context fraction:

- minimum: **0.875**
- median: **1.0**
- mean: **0.99038**
- maximum: **1.0**

Maximum invariant error:

    **1.33e-15**

Thus the fresh confirmatory population retained strong and numerically exact
slow-geometry intervention control.

## Primary causal outcome

For each state:

    Delta_i = rate_risk - rate_safe

Observed mean future re-expression:

- boundary-risk arm: **0.867788**
- boundary-safe arm: **0.436298**

Observed primary mean contrast:

    **mean Delta = +0.431490**

This is an approximately **43.15 percentage-point** increase in future
re-expression for the calibration-risk slow geometry.

## Primary state-level sign-flip test

The preregistered test used:

- **100,000** one-sided state-level sign flips
- frozen RNG seed **3468942719**

Permutations at least as extreme as observed:

    **0 / 100000**

Corrected one-sided p-value:

    **p = 0.0000099999**

The frozen SUPPORT rule required:

- population gate passes
- mean Delta > 0
- one-sided p <=0.05

All conditions pass.

Therefore:

# **EI-BASIN-015 = SUPPORT**

## State-level effect distribution

Across 104 causal states:

- Delta > 0: **83**
- Delta = 0: **19**
- Delta < 0: **2**

The result is broad across states rather than being driven by a small positive
subset.

## Matched environment discordance

Across 104 x 16 matched outcome environments:

- risk-only re-expression: **726**
- safe-only re-expression: **8**

This secondary paired direction strongly agrees with the primary state-level
result.

It is descriptive only; the formal verdict is based on the preregistered
state-level sign-flip test.

## q50 secondary relationship

q50 played no role in selection or inference.

After boundary-coordinate intervention selection:

- boundary-risk arm was also lower-q50 in **92 / 104 = 88.46%**
- median q_safe - q_risk: **+0.27250**
- mean q_safe - q_risk: **+0.33718**

This confirms substantial overlap between the local owner-boundary coordinate
and the broader q50 observability summary while preserving their causal
distinction.

## Mechanistic interpretation

EI-BASIN-015 materially strengthens the slow-geometry mechanism chain.

Earlier evidence established:

1. q50 prospectively predicts re-expression
2. q50 adds information beyond slow-separation/history
3. q50-targeted fast-context interventions do not support a simple fast scalar
   causal-mediator interpretation
4. q50-targeted slow-pair rotation does causally change re-expression
5. spent EI-BASIN-013 decomposition localizes effect size to owner-boundary
   placement under shared contexts

EI-BASIN-015 now adds:

6. a **q50-independent calibration rule based only on owner-boundary geometry**
   prospectively selects slow geometries with strongly different future
   re-expression risk on a seed-disjoint fresh outcome bank

This supports the more specific mechanistic account:

> the causal slow-geometry effect is carried by how latent branch states are
> positioned relative to different-owner decision-cell boundaries across
> shared contexts.

q50 remains a useful broader observability coordinate, but is no longer needed
to select the causal intervention in the confirmatory experiment.

## Relationship to EI-BASIN-014

EI-BASIN-014 tested the same boundary-coordinate mechanism but was formally
INCONCLUSIVE because its 128-world population produced block counts:

    9 / 9 / 16 / 15

and failed the frozen >=10/block gate.

EI-BASIN-015 did not modify that experiment post hoc.

Instead it:

- used new roots
- used new discovery/calibration/outcome namespaces
- used a new permutation seed
- retained the mechanism and geometry thresholds unchanged
- redesigned only fresh population accrual from eligibility yield
- prevented outcome generation until accrual was frozen

Stage 1 then produced:

    27 / 24 / 25 / 28

making the formal confirmatory analysis possible.

EI-BASIN-014 therefore remains INCONCLUSIVE; EI-BASIN-015 is the independent
confirmatory SUPPORT.

## What EI-BASIN-015 establishes

Within this architecture/process, the experiment supports the owner-boundary
calibration coordinate as a **prospectively useful reaction-coordinate
candidate** for selecting causally different slow-pair geometries.

The coordinate is lower-dimensional and more mechanistically local than q50:

    B(S,e) = weaker-branch signed distance to the strongest different-owner
             decision boundary

and:

    R_B = mean over frozen calibration contexts of
          [B_safe(e) - B_risk(e)]

Risk/safe labeling based on this coordinate predicts a large difference in
future re-expression on independent contexts.

## What EI-BASIN-015 does not establish

It does not establish:

- R_B as a universal reaction coordinate
- transfer to unrelated architectures
- q50 as irrelevant
- that every owner-boundary metric is causal
- consciousness, awareness, desire, curiosity, selfhood, or subjective salience

The coordinate remains specific to the frozen decision architecture and
controlled slow-geometry intervention family.

## Integrity

Post-run checks are green:

- EI-008 frozen candidate diff: empty
- EI-BASIN-015 preregistration diff from `8d52809`: empty
- tracked deterministic regression suite: **294 / 294 PASS**
- Stage 2 remained unopened
- actual Stage-1 fresh roots: **256**
- actual discovery seeds: **32768**
- actual calibration seeds: **4096**
- actual outcome seeds: **16384**
- discovery / calibration / outcome spaces mutually disjoint
- exact post-run audit against **25** checked spent/development spaces:
  - discovery collisions: **0**
  - calibration collisions: **0**
  - outcome collisions: **0**
- maximum slow-invariant error: **1.33e-15**

Unrelated concurrent workspace changes were left untouched.

## Next research direction

Do not immediately tune R_B thresholds or rotation angle.

The mechanism has now survived an independent prospective confirmation.

The next highest-information question is **scope and sufficiency**, not another
same-family replication.

Useful next directions include:

1. test whether R_B predicts natural re-expression without intervention on a
   fresh observational population
2. test whether a simpler single-context or smaller calibration bank can retain
   prospective validity without high-dimensional axis search
3. test whether owner-boundary geometry transfers to alternate pool sizes or
   memory-generation regimes
4. formally compare predictive sufficiency of q50, R_B, and their combination
   on fresh contexts

Any such experiment should be separately preregistered.

## Files

- population design:
  `docs/experiments/EI-BASIN-015-population-design-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-015-boundary-coordinate-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin015_boundary_coordinate_confirm.py`
- raw result:
  `runs/ei-basin015-boundary-coordinate-heldout-v1/`
