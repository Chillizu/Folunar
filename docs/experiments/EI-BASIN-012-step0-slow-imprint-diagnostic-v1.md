# EI-BASIN-012 step-0 slow-imprint diagnostic v1

Status: **SPENT-STATE DIAGNOSTIC / EI-BASIN-012 VERDICT UNCHANGED**

EI-BASIN-012 is formally closed as **NO-SUPPORT**.

This diagnostic uses only the 67 spent primary causal states and their four
preselected intervention environments per state.

It asks whether the post-wash q50-targeted fast-context treatment leaves a
persistent arm-specific imprint on the slow state during the common-owner
step-0 chapter.

No causal verdict is changed or rescued by this diagnostic.

## Procedure

For every selected spent environment:

1. reconstruct the exact post-wash low-q50 and high-q50 arms;
2. apply the same frozen step-0 owner decision/chapter used by EI-BASIN-012;
3. compare corresponding low/high arm states immediately after that chapter.

Measure:

- old-branch slow-vector arm distance;
- new-branch slow-vector arm distance;
- joint two-branch slow-pair arm distance;
- corresponding fast-vector arm distance.

Population:

- causal states: **67**
- selected environments/state: **4**
- total treatment comparisons: **268**

## Fast-state treatment persistence

After the step-0 common-owner chapter, corresponding low/high fast states remain
clearly separated.

Old branch fast arm distance:

- median: **0.36612**
- mean: **0.37115**
- q10: **0.11527**
- q90: **0.64138**
- zero count: **0 / 268**

New branch values are numerically identical to the old-branch summary.

Thus the treatment remains strongly present on the fast side immediately after
the common-owner chapter.

## Slow-state treatment imprint

Corresponding old-branch slow arm distance:

- median: **0.01697**
- mean: **0.03131**
- q10: **0.0**
- q90: **0.06787**
- maximum: **0.58788**
- exact-zero count: **41 / 268**

Corresponding new-branch slow arm distance:

- median: **0.01697**
- mean: **0.02994**
- q10: **0.0**
- q90: **0.06787**
- maximum: **0.54367**
- exact-zero count: **41 / 268**

Joint two-branch slow-pair arm distance:

- median: **0.023995**
- mean: **0.043525**
- q10: **0.0**
- q90: **0.095978**
- maximum: **0.76887**
- exact-zero count: **41 / 268**

## Interpretation

The post-wash decision-time intervention is not completely isolated from slow
dynamics.

In many environments, the common-owner chapter does produce a small
arm-specific slow-state difference.

However, the typical persistent imprint is modest relative to the still-large
fast-side treatment contrast:

- median fast arm distance after chapter: approximately **0.366**
- median joint slow-pair arm distance: approximately **0.024**

And in 41 / 268 selected environments the slow-state imprint is exactly zero.

This is consistent with EI-BASIN-012's weak downstream causal contrast:

- mean state-level low-minus-high re-expression contrast:
  **+0.01493**
- frozen one-sided p:
  **0.2026**
- formal verdict:
  **NO-SUPPORT**

The fast-context intervention can strongly move measured current q50 without
reliably producing a correspondingly strong persistent slow-state change.

## Mechanistic implication

Together, EI-BASIN-011 and EI-BASIN-012 now suggest:

1. pre-wash fast-context q50 treatment is largely washed out before decision;
2. post-wash decision-time q50 treatment removes that washout mechanism;
3. even then, downstream causal support remains absent;
4. the treatment creates only a small/heterogeneous slow-state imprint during
   the common-owner chapter.

This strengthens the hypothesis that the predictive q50 signal is importantly
tied to the geometry of the latent slow-state pair and broader decision
landscape, rather than being a simple fast-context scalar mediator.

It still does not prove that slow geometry is the causal source.

## Next high-information direction

The next causal study should not be a third nearby fast-context q50 treatment.

A more discriminating direction is a **slow-geometry intervention**:

- hold slow-separation magnitude approximately fixed;
- alter the orientation/placement of the latent slow-state pair relative to the
  frozen decision landscape;
- prospectively verify that q50 changes before outcome;
- keep fast context and owner baseline matched;
- test whether downstream re-expression changes in the predicted direction.

Such a design requires a new development phase because direct slow-state edits
carry stronger intervention assumptions and can easily become artificial or
tautological.

Any new slow-geometry causal claim must be preregistered independently and must
not be presented as rescuing EI-BASIN-011 or EI-BASIN-012.

## Files

- diagnostic runner:
  `experiments/ei_basin012_step0_slow_imprint_diagnostic.py`
- raw diagnostic summary:
  `runs/ei-basin012-postwash-causal-heldout-v1/step0_slow_imprint_diagnostic.json`
