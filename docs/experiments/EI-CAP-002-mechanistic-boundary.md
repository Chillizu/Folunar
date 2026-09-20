# EI-CAP-002 Mechanistic Boundary Note

Status: **PASS — independently calibrated affine replacement predicts slow-state capacity; washed behavior validates the readout**

Date: 2026-09-20

## What is now formally supported

For prior slow competence:

`M=<s,g>`

a gate-active acquisition writes:

`D=<P(d-s),g>`.

Across the independent Track-A population:

- gate fraction: **0.80696**
- target slope: **-0.00091**
- erase slope: **-0.22505**
- total-delta slope: **-0.22596**
- total-delta intercept: **+0.00346**

Thus the empirically calibrated cohort law is:

`M_(n+1)=0.81766*M_n+0.002792`.

Its fixed point is:

**0.01531**

and its half-life is:

**3.44 later dispositions**.

These parameters are not fit to the holdout capacity curve.

## Independent holdout support

Using Track B's K=4 slow amplitude only as the initial condition, the Track-A
law predicts first-four slow competence across K=6..32 with:

- RMSE **0.01599**
- R² **0.92609**

All pointwise and block-robustness guards pass.

The old cohort falls from **0.2141** at K=4 to approximately zero by K20–K32,
while latest-four slow competence remains approximately **0.194–0.197** even at
large K.

The formal pattern is therefore a moving recent-disposition capacity window.

## CAP-001 measurement ambiguity is repaired

CAP-001's behavioral curve was not slow-clean because ordinary checkpoint
washes left fast anisotropy around 0.28–0.32.

CAP-002 does not weaken that failed historical threshold.

Instead, slow competence is the primary readout and behavioral probing occurs
only on evaluator-side clones after four extra completed-work washes.

Under that measurement:

- maximum checkpoint-mean fast anisotropy is **0.00651**;
- max first-four behavior/slow mismatch is **6.82e-5**;
- max latest-four behavior/slow mismatch is **1.07e-4**.

At K=32, washed latest-four behavior remains strong:

- signed margin **0.19369**
- pairwise OPEN **69.63%**

So the primary slow variable maps cleanly back to behavior after fast residue is
explicitly reduced.

## What this does not mean

The affine law is a capacity law for this frozen controlled mechanism.

It does not by itself explain:

- why one semantic topic should be retained over another;
- whether autonomous recurrence is useful or meaningful;
- whether an object is subjectively interesting;
- whether the system has curiosity, boredom, desire, or awareness;
- whether the same coefficients generalize to a different candidate or
  ecological regime.

The nonzero affine fixed point should not be narrated as a universal memory
floor. It is an empirical parameter of this preregistered mechanism/population.

## New scientific boundary

The main unresolved §38 problem is no longer whether EI-008 has a finite
replacement-limited slow capacity. It does.

A stronger future claim about emergent interest must now beat this capacity law
as a null explanation.

In particular, repeated return, persistence, or apparent preference in a mixed
lifetime should not count as interest merely because recent acquisitions occupy
a moving finite-capacity window.

The next high-information question is therefore:

> after exposure count, spacing, generic affine replacement, and moving-window
> capacity are accounted for, is there reproducible history-selective
> reactivation or retention that the capacity null does not explain?

That question should be preregistered before another §38 candidate claim.

FOUNDATION §38 remains **OPEN / exploratory**.
