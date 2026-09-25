# EI-BASIN-014 boundary-coordinate causal intervention result v1

Status: **INCONCLUSIVE**

This is the fresh held-out experiment preregistered in:

- `docs/experiments/EI-BASIN-014-boundary-coordinate-preregister-v1.md`
- preregistration commit:
  `6017fdf Preregister EI-BASIN-014 boundary-coordinate causal test`

Development:

- `docs/experiments/EI-BASIN-014-boundary-calibration-development-v1.md`
- commit:
  `671d0eb Develop EI-BASIN-014 boundary calibration`

Held-out runner:

- `experiments/ei_basin014_boundary_coordinate_causal.py`
- commit:
  `01b5994 Implement EI-BASIN-014 boundary-coordinate causal runner`

EI-BASIN-013 remains formally closed as **SUPPORT**.

## Research question

EI-BASIN-014 removes q50 from intervention selection entirely.

Candidate invariant-preserving +/-15-degree slow rotations are selected using
only a cross-owner decision-boundary coordinate over an independent
calibration context bank.

The selected boundary-risk and boundary-safe slow geometries are then tested on
a completely seed-disjoint matched outcome bank.

Expected direction:

    boundary-risk -> higher future re-expression

## Fresh population

Exactly 128 fresh worlds were instantiated under frozen roots:

- 1300632838
- 1310355700
- 1320650661
- 1330432690

Naturally arising dormant states found:

    **98 / 128**

Operational natural occurrence rate:

    **0.765625**

Primary calibration-eligible causal states:

    **49**

Block counts:

- block 0: **9**
- block 1: **9**
- block 2: **16**
- block 3: **15**

## Frozen population gate

The preregistered population gate required:

- at least **48** primary causal states total
- at least **10** primary causal states in every block

The total-state requirement passed:

    49 >= 48

but the per-block requirement failed in blocks 0 and 1:

    9 < 10

Therefore the frozen population gate failed.

Per preregistration, the primary sign-flip test was **not run**.

No threshold, block requirement, root count, calibration bank, or eligibility
rule may be changed after this result.

Therefore:

# **EI-BASIN-014 = INCONCLUSIVE**

## Primary exclusions

Fresh exclusions:

- no natural dormant state: **30**
- calibration mean contrast <0.030: **46**
- calibration direction unstable (<14/16 positive contexts): **2**
- no owner-preserving boundary-calibration axis: **1**

The failure is thus a population-balance gate failure, not a numerical or
implementation failure.

## Calibration geometry among eligible states

Among the 49 primary-eligible states:

Calibration mean boundary contrast:

- minimum: **0.03118**
- median: **0.07229**
- mean: **0.07871**
- maximum: **0.27405**

Calibration positive-context fraction:

- minimum: **0.875**
- median: **1.0**
- mean: **0.98852**
- maximum: **1.0**

Candidate owner-preserving axes/state:

- minimum: **16**
- median: **47**
- mean: **42.84**
- maximum: **48**

Maximum slow-invariant error:

    **1.78e-15**

Thus the fresh calibration mechanism remained geometrically strong and stable.

## Secondary outcome summaries

These summaries are descriptive only.

They cannot alter the formal INCONCLUSIVE verdict because the primary
population gate failed.

Mean future re-expression:

- boundary-risk arm: **0.8750**
- boundary-safe arm: **0.43112**

Median future re-expression:

- risk: **1.0**
- safe: **0.375**

State-level delta signs:

- positive: **42**
- zero: **7**
- negative: **0**

Matched future-environment discordance:

- risk-only re-expression: **349**
- safe-only re-expression: **1**

These observations are strongly aligned with the preregistered direction, but
they are **not** a formal SUPPORT result.

No post-hoc state-level sign-flip p-value is reported, because the contract
explicitly prohibited primary inference when the population gate failed.

## q50 as secondary diagnostic only

q50 did not participate in:

- axis selection
- arm labeling
- eligibility
- population gate
- verdict

After boundary-coordinate selection, q50 was computed only descriptively.

Among the 49 primary-eligible states:

- boundary-risk arm was also lower-q50 in **45 / 49 = 91.84%**
- median q_safe - q_risk: **+0.35675**
- mean q_safe - q_risk: **+0.39553**

This reinforces the relationship between the local owner-boundary coordinate
and the broader q50 observability summary while preserving their conceptual
distinction.

## Interpretation

EI-BASIN-014 does not formally confirm or reject the boundary-coordinate causal
hypothesis because the frozen block-balance population gate failed.

The result is nevertheless informative in two limited ways:

1. the calibration-bank mechanism generalized geometrically to a fresh family;
2. eligible-state outcome direction was extremely one-sided.

The second point must remain secondary.

The correct formal statement is:

> EI-BASIN-014 is INCONCLUSIVE because fresh block-balanced eligibility was
> insufficient under the preregistered population gate, despite strong
> directionally consistent secondary outcomes.

## Relationship to EI-BASIN-013

EI-BASIN-013 remains the formal causal SUPPORT result.

EI-BASIN-014 attempted a stricter mechanistic replacement:

- EI-BASIN-013 selects slow rotation using q50 contrast
- EI-BASIN-014 selects slow rotation using calibration-bank owner-boundary
  contrast only

EI-BASIN-014 cannot be upgraded to confirm that replacement because its primary
gate failed.

## What should not happen next

Do not:

- add one or two extra worlds to blocks 0/1
- relax the >=10/block requirement
- reduce the 0.030 calibration threshold
- reduce the 14/16 context-stability requirement
- run and report the blocked primary sign-flip as formal evidence
- reinterpret 42/7/0 or 349:1 as SUPPORT
- reuse these fresh roots as a confirmatory population

EI-BASIN-014 is closed as INCONCLUSIVE.

## Highest-information next step

A new prospective confirmation can retain the mechanism unchanged while
increasing the fresh root family size using a sample-size rule based only on
observed **eligibility yield**, not observed outcome effect size.

Such a follow-up should keep unchanged:

- 15-degree slow rotation
- canonical axis family
- calibration boundary coordinate
- 16 calibration contexts
- R_B >=0.030
- >=14/16 positive calibration contexts
- risk/safe labeling
- 16 x 4-step matched outcome future
- state-level sign-flip inference

Only the independently preregistered fresh population size / block gate should
be redesigned for robust feasibility.

## Integrity

Post-run checks are green:

- EI-008 frozen candidate diff: empty
- EI-BASIN-014 preregistration diff from `6017fdf`: empty
- tracked deterministic regression suite: **294 / 294 PASS**
- fresh discovery seeds: **16384**
- fresh calibration seeds: **2048**
- fresh outcome seeds: **8192**
- discovery / calibration / outcome spaces mutually disjoint
- exact post-run audit against **22** checked spent/development seed spaces:
  - discovery collisions: **0**
  - calibration collisions: **0**
  - outcome collisions: **0**
- maximum slow-invariant error: **1.78e-15**

Unrelated concurrent workspace changes were left untouched.

## Files

- development runner:
  `experiments/ei_basin014_boundary_calibration_dev.py`
- development report:
  `docs/experiments/EI-BASIN-014-boundary-calibration-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-014-boundary-coordinate-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin014_boundary_coordinate_causal.py`
- raw held-out result:
  `runs/ei-basin014-boundary-coordinate-heldout-v1/`
