# EI-BASIN-003 canonical shared-context observability probe contract v1

Status: **FROZEN PROBE CONTRACT BEFORE OBSERVABILITY AUDIT**

Purpose: define an outcome-independent shared-context probe family for silent
latent-memory states before inspecting the resulting observability profiles.

This is not a new formal EI-BASIN success contract. It is a probe-definition
freeze intended to prevent direction/scale selection from being tuned to the
17 residual silent transitions.

## Input state

A probe state consists of:

- two slow states s_old, s_new;
- their current shared fast midpoint f_bar = (f_old + f_new) / 2;
- the fixed 64-handle pool and its 49-dimensional handle coordinates.

The probe is intended primarily for **geometrically dormant** states: endpoint
owners agree under f_bar while s_old != s_new.

Fast-masked states are reported separately and are not assigned a dormant
observability profile.

## Canonical decision-relevant basis

Let Z be the 64 x 49 matrix of handle-coordinate row vectors after subtracting
the mean handle coordinate.

Compute the singular value decomposition

    Z = U Sigma V^T.

Retain every right singular vector whose singular value satisfies

    sigma_i > 1e-10 * sigma_0.

These retained right singular vectors form the canonical orthonormal
decision-relevant context basis.

For deterministic representation, orient each vector so its largest-absolute
coordinate is positive. Because both ray signs are probed, this convention does
not affect the profile.

Current spent-root inspection shows rank 48 in all 114 EI-BASIN-003
d-norm-eligible worlds. The implementation must nevertheless derive rank from
the rule above rather than hard-code 48.

The excluded null direction is decision-irrelevant for relative handle scores
under the centered linear score model.

## Probe rays

For every retained unit vector v_i, probe both rays:

    f(alpha) = f_bar + alpha * v_i, alpha >= 0
    f(alpha) = f_bar - alpha * v_i, alpha >= 0.

The two slow states are held fixed throughout the probe.

Thus a rank-r world has exactly 2r canonical rays; with rank 48 this is 96 rays.

## Exact ray exposure radius

For each ray, define rho as the infimum alpha >= 0 at which the exact endpoint
decision owners differ.

The implementation must respect the actual decision rule, including:

- all handle scores;
- deterministic tie ordering;
- the prominence threshold and the resulting None/IDLE decision.

The ray solver may generate candidate event locations analytically from:

1. all pairwise handle-score tie points for each endpoint;
2. all handle-versus-mean prominence-threshold crossings for each endpoint.

Candidate events must be sorted and the exact decision rule evaluated in the
open intervals between events. A zero-width deterministic tie at a single
point is not by itself counted as a positive-width exposure interval.

If no positive-alpha disagreement interval exists, set rho = infinity.

## State observability profile

For a geometrically dormant state, preserve the full multiset

    O = {rho_i_plus, rho_i_minus}.

Primary summaries are fixed before outcome inspection:

- decision-relevant rank r;
- finite-ray fraction;
- minimum finite directional radius R_axis;
- finite-radius quantiles q10, q25, q50, q75, q90;
- ratio R_axis / R_ctx, where R_ctx is the already-defined arbitrary-direction
  local susceptibility radius;
- exposure fractions at the fixed shells
  R_ctx * {1, 2, 4, 8, 16};
- number of distinct ordered endpoint-owner pairs reached at each fixed shell.

The shell multipliers are powers of two chosen a priori for logarithmic radial
coverage. They must not be changed after looking at the silent-transition
outcomes.

No single summary is designated a success metric.

## Retrospective audit rule

On the already-spent silent transitions:

- report profiles for all geometrically dormant states;
- report fast-masked states separately;
- identify the already-known next-step re-expression case only after all
  profiles have been computed;
- do not choose a new threshold or preferred summary based on that case;
- report counterexamples and overlap explicitly.

The spent audit is for plausibility and failure-mode discovery only.

## Gate before fresh roots

Fresh roots should not be opened merely because one profile component appears
to separate the current residual set.

Before any fresh-root run, a separate prospective contract must specify:

- which predeclared profile components will be evaluated;
- what population is eligible;
- what future context intervention or observational outcome is tested;
- what constitutes support or failure;
- how multiplicity across profile components is handled.

The present document freezes only the probe geometry.
