# EI-BASIN-003 crossing-coordinate dynamics — spent-root result v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This diagnostic follows the k=45 local-landscape audit. It keeps the same
spent 240M-243M roots and the same 45 matched non-active handle scores.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**. No fresh
formal roots, success threshold, or rescue criterion are introduced here.

## Question

After k=45 matching, only one slow-state degree of freedom remains available
for an opposite-chart pair. Four of 456 matched futures still show nonzero
capture difference, and 11 of 456 show any owner-sequence divergence.

This audit asks what actually triggers those rare splits.

## First diagnostic: the original chart-crossing margin is not enough

The original chart boundary is defined by the score difference between the
boundary challenger and incumbent.

Tracking that full-score crossing margin through the future does **not** explain
the rare owner splits by itself:

- only **4 / 11** owner-divergent futures straddle the original crossing
  boundary at the divergence step;
- only **1 / 11** straddles it strictly before divergence;
- none of the four capture-residual futures straddles it at step 0.

Therefore the remaining one-dimensional perturbation cannot be treated as a
single static challenger-minus-incumbent reaction coordinate.

## Full owner-decision envelope

For each matched pair and future step, write the two full decision states as

    x_old = midpoint - half_difference
    x_new = midpoint + half_difference

and consider all 64 handle scores along the affine line

    x(t) = midpoint + t * half_difference.

An exact upper envelope of the 64 affine score lines gives the nearest value of
|t| at which the winning **owner** changes relative to t=0. The experimental
endpoints are at t=-1 and t=+1.

Thus:

- nearest-owner-boundary |t| > 1 means no owner-changing boundary lies between
  the two endpoints;
- |t| <= 1 means an owner-changing boundary lies inside the matched pair.

This uses the complete full-score decision geometry rather than only the
original slow max-identity boundary.

## Contemporaneous result

All **11 / 11** owner-divergent futures have nearest full owner-boundary
distance <=1 at the actual divergence step.

The two step-0 divergences already have the boundary inside the endpoints at
step 0.

For the nine delayed divergences, the immediately previous step is generally
not close to the boundary:

- previous-step median distance: **21.31** endpoint half-widths;
- range: **1.12 to 167.77**;
- only **2 / 9** previous steps are <=5.

So a static step-0 or previous-step clearance is not a clean prospective
predictor.

## Midpoint-versus-residual decomposition

Before the first owner divergence, the two states have exactly the same fast
state in all **11 / 11** divergent futures. This follows the matched setup:
while they choose the same owner, they receive the same chapter and wash.

For each of the nine delayed divergences, the transition into the divergence
step was decomposed in two counterfactual ways:

1. update the **shared midpoint** to the next step while freezing the previous
   residual half-difference;
2. update the **residual half-difference** to the next step while freezing the
   previous midpoint.

Results:

- midpoint-only boundary enters the endpoints: **9 / 9**;
- residual-only boundary enters the endpoints: **0 / 9**.

The residual itself barely changes over those transitions:

- residual norm ratio median: approximately **1.000**;
- range: **0.9943 to 1.0000**;
- residual-direction cosine median: approximately **1.000**;
- range: **0.9943 to 1.0000**.

The actual owner-boundary distance collapses from the previous step to the
divergence step, while the residual direction is almost unchanged.

## Stable-transition control

Across **3127** transitions from futures that remain owner-stable:

- actual owner boundary inside endpoints: **0 / 3127**;
- midpoint-only boundary inside endpoints: **0 / 3127**.

By contrast, the nine delayed-divergence transitions are **9 / 9** for both
actual and midpoint-only boundary entry.

This strongly supports the decomposition as a mechanism description on these
spent roots rather than a generic near-boundary artifact.

## Mechanistic interpretation

The k=45 pair is best understood as a narrow, persistent slow-state
**susceptibility direction**, not as a complete static reaction coordinate.

Most of the cross-chart behavior is already fixed by the broad local score
landscape. The remaining slow offset stays nearly constant while both states
experience the same future input. The common future dynamics move their shared
full-state midpoint through the piecewise-affine owner-decision geometry.

A rare split occurs when that common midpoint motion brings an owner-changing
decision boundary inside the fixed residual half-width:

    broad matched landscape
        + persistent one-dimensional slow residual
        + common future-driven midpoint motion
        -> owner-boundary entry
        -> first owner divergence
        -> possible downstream amplification.

This also explains why the original challenger/incumbent chart coordinate is
not sufficient: the relevant future boundary can be a different boundary of
the complete 64-handle owner envelope.

Only **4 / 11** owner divergences change capture duration, so boundary entry is
a mechanism for the first discrete split, not by itself a sufficient
description of later capture amplification.

## Interpretation boundary

This is a retrospective spent-root mechanism audit. The owner-boundary
distance at the divergence step is contemporaneously exact, but the
previous-step distance is not a clean predictor.

Do **not** convert |t| <=1 into a new formal prospective success criterion from
these data. A prospective test would need to specify, before fresh outcomes,
how future shared dynamics are represented or predicted.

The current result supports a **hybrid dynamical** description rather than a
single global scalar reaction coordinate: continuous shared-state evolution
moves a narrow persistent slow-state separation through piecewise owner
decision boundaries, after which discrete owner divergence can amplify.

## Files

- experiment:
  `experiments/ei_basin003_crossing_coordinate_dynamics.py`;
- raw diagnostic:
  `runs/ei-basin003-crossing-coordinate-dynamics-spent-v3/`.
