# EI-BASIN-013 slow-geometry causal intervention — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-012 STATES ARE SPENT**

EI-BASIN-011 and EI-BASIN-012 are both formally closed as **NO-SUPPORT** for
q50-targeted fast-context causal interventions.

EI-BASIN-013 development changes the intervention target from fast context to
the latent slow-pair geometry itself.

No future behavioral outcome is inspected during this development phase.

## Motivation

The current evidence separates prediction from direct fast-context causation:

- q50 is a robust prospective predictor;
- q50 adds information beyond slow-separation/history;
- frozen q50 probability scores improve held-out proper scoring;
- pre-wash q50 fast-context intervention: NO-SUPPORT;
- post-wash decision-time q50 fast-context intervention: NO-SUPPORT.

A spent EI-BASIN-012 diagnostic found that a strong fast-side treatment produces
only a small and heterogeneous slow-state imprint during the common-owner
chapter.

Therefore the next mechanistic question is:

> does changing the **orientation of the latent slow-state pair** relative to
> the fixed decision landscape, while preserving its scalar magnitude
> properties, change q50 and downstream susceptibility?

## Legal slow-only intervention semantics

The repository already defines:

    folunar.ei_basin002._apply_s_only(payload, delta_s)

This helper restores the original state, changes only `s`, and explicitly
verifies that:

- `f` is unchanged;
- `Q` is unchanged;
- `rank` is unchanged;
- `s` changes exactly by the requested delta.

EI-BASIN-013 will use this existing controlled intervention semantics rather
than introducing a new state mutation pathway.

## Preserved slow-pair invariants

Let:

    m = (s_old + s_new) / 2
    d = s_new - s_old

The intervention preserves exactly, up to floating-point precision:

1. slow midpoint `m`;
2. slow separation `||d||`;
3. old-branch slow norm `||s_old||`;
4. new-branch slow norm `||s_new||`.

To preserve the two individual branch norms in addition to midpoint and pair
separation, decompose `d` into components parallel and orthogonal to `m`.

The component parallel to `m` is held fixed.

Only the orthogonal component is rotated.

Because this preserves:

- `m`;
- `||d||`;
- `m dot d`;

the individual branch norms remain fixed as well.

Observed maximum invariant error over all spent development rotations:

    approximately 1.3e-15

## Frozen decision basis

Use the unchanged canonical decision-relevant basis from:

    0324fa4 Freeze shared-context observability probes

The basis is determined only by the frozen pool/handle decision geometry and
does not use future outcomes.

## Development population

Use all q50-eligible naturally discovered EI-BASIN-012 states:

    **98 spent natural dormant states**

No EI-BASIN-012 causal outcome is used to choose an intervention.

## Development stage A: single generic transverse direction

Prelisted rotation angles:

- 5 degrees
- 10 degrees
- 15 degrees
- 20 degrees
- 30 degrees

A single deterministic canonical transverse direction was selected without
using q50 sensitivity.

Results showed high owner preservation but weak q50 manipulation.

At the best simple setting:

- same-owner feasibility: >90 / 98;
- q50 bracketing + >=5% gap: at most **23 / 98**.

Therefore a generic slow rotation is geometrically valid but not an efficient
q50-targeted intervention.

## Development stage B: q50-ray-anchored transverse direction

The transverse direction was then anchored to the baseline canonical ray whose
first-exposure radius is closest to baseline q50.

No future outcome was used.

Results:

### 5 degrees

- same-owner feasible: 95 / 98
- q50 bracketed: 76
- bracketed + >=5% gap: 27
- blocks: 8 / 6 / 9 / 4

### 10 degrees

- feasible: 93 / 98
- bracketed: 69
- bracketed + >=5% gap: 33
- blocks: 9 / 7 / 9 / 8

### 15 degrees

- feasible: 91 / 98
- bracketed: 62
- bracketed + >=5% gap: **34**
- blocks: **8 / 8 / 10 / 8**
- bracketed + >=10% gap: 26

### 20 degrees

- feasible: 88 / 98
- bracketed + >=5% gap: 31

### 30 degrees

- feasible: 86 / 98
- bracketed + >=5% gap: 25

The 15-degree setting provided the largest >=5% q50-gap population with clean
block balance.

Therefore freeze the rotation magnitude for further development:

    theta = 15 degrees

This choice was made using geometry only.

## Development stage C: q50-targeted canonical-axis selection

With theta fixed at 15 degrees, enumerate the frozen canonical basis axes.

For each axis:

1. project the axis into the subspace orthogonal to:
   - the slow midpoint direction;
   - the current rotatable component of `d`;
2. use the normalized residual as the rotation-plane transverse direction;
3. construct symmetric +15 degree and -15 degree slow-pair rotations;
4. require both rotated pairs to remain dormant with the same baseline shared
   owner;
5. require finite endpoint q50;
6. require:
       q_low < q0 < q_high
7. compute relative q50 gap.

Among all owner-preserving bracketing canonical axes, choose the axis with the
largest relative q50 gap.

Tie-break:

    lowest canonical axis index

This selection uses only pre-outcome q50 geometry.

It does not inspect future behavior.

## Targeted-axis feasibility result

Among 98 spent natural states:

At least one owner-preserving bracketing canonical axis:

    **97 / 98**

Chosen best relative q50 gap:

- q10: **0.01123**
- median: **0.29043**
- q90: **1.30602**
- maximum: **4.56722**

States with chosen q50 gap >=5%:

    **79 / 98**

Block counts:

    **20 / 18 / 21 / 20**

States with chosen q50 gap >=10%:

    **72 / 98**

Block counts:

    **20 / 16 / 19 / 17**

States with chosen q50 gap >=20%:

    **56 / 98**

Block counts:

    **17 / 11 / 14 / 14**

Candidate owner-preserving bracketing axes/state among feasible states:

- minimum: **2**
- median: **27**
- maximum: **40**

The intervention is therefore not relying on a unique numerically fragile
axis.

## Frozen development recommendation

Freeze for a future held-out causal contract:

- slow-pair rotation angle:
  **15 degrees**
- canonical-axis selection:
  maximize pre-outcome q50 contrast among owner-preserving bracketing axes
- q50 intervention viability threshold:
  **relative gap >=10%**

The 10% threshold is preferred over 5% because:

- it ensures a substantive q50 manipulation;
- it retains 72 / 98 spent natural states;
- block counts remain strong and balanced at 20 / 16 / 19 / 17;
- it is selected using geometry only.

## Proposed causal arms

For a future fresh natural dormant state:

1. hold shared fast context fixed;
2. hold all non-`s` branch state fields fixed;
3. construct the selected symmetric +15/-15 degree slow-pair rotations;
4. label:
   - low-q50 slow-geometry arm;
   - high-q50 slow-geometry arm;
5. require both arms remain dormant with the original shared owner;
6. require q0 is bracketed;
7. require q50 relative gap >=10%.

At assignment, the arms have identical:

- shared fast context;
- slow midpoint;
- slow-pair separation magnitude;
- old slow norm;
- new slow norm;
- discovery history;
- all non-s state fields;
- baseline shared owner.

They differ in slow-pair **orientation relative to the decision landscape**.

## Proposed prospective future

Reuse the established 16-environment, 4-step shared-natural future.

This is especially appropriate for a slow-state treatment because the shared
wash does not directly modify `s`; the treatment therefore survives the first
wash rather than suffering the EI-BASIN-011 fast-context washout.

For each future environment:

- low/high arms use exactly the same future seed sequence;
- within an arm, both branches receive the same wash;
- re-expression is first exact owner divergence;
- same-owner chapters proceed normally.

Primary state contrast:

    Delta_i =
      reexpression_rate_low_q50_slow_geometry
      - reexpression_rate_high_q50_slow_geometry

Expected direction:

    Delta_i > 0

A fresh held-out experiment must be preregistered before any future outcomes.

## Interpretation boundary

This intervention is substantially stronger and more artificial than the prior
fast-context interventions because it directly edits the latent slow state.

A SUPPORT result would establish a causal effect for this **q50-targeted
slow-geometry rotation**, not that q50 itself is the unique mediator.

A NO-SUPPORT result would strongly favor the interpretation that q50 is a
predictive readout of broader high-dimensional structure rather than a
sufficient causal coordinate.

EI-BASIN-011 and EI-BASIN-012 remain NO-SUPPORT regardless of any future result.

## Files

- generic slow-rotation development:
  `experiments/ei_basin013_slow_geometry_dev.py`
- q50-ray-anchored development:
  `experiments/ei_basin013_slow_geometry_q50ray_dev.py`
- targeted canonical-axis development:
  `experiments/ei_basin013_slow_geometry_targeted_dev.py`
