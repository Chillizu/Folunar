# EI-GEOM-003 Mechanistic Boundary Note

Status: **PASS — causal-motif effects reduce to affine baseline–drive interference**

Date: 2026-09-20

EI-GEOM-003 keeps EI-008 unchanged.

## Exact finite-sequence form

For fixed object directions, EI-008 fast updates are affine.

A complete perturbation sequence can therefore be written:

`f_end=A f_start+b`.

The zero-delta control gives the transformed baseline:

`f_0=A f_start`.

The sign-complement motif gives:

`f_-=A f_start-b`.

The formal run verifies these identities to floating-point precision.

## Why complement motifs differ in anisotropy

After trace removal:

`F_+=A'+B`

`F_-=A'-B`.

Their squared anisotropy difference is exactly:

`||F_+||^2-||F_-||^2=4<A',B>`.

This identity passes with maximum formal error `2.66e-14`.

Thus the sign and magnitude of motif asymmetry are determined by the cross term
between:

- transformed prior fast state;
- current motif drive.

## What "phase" was actually measuring

Exploratory early/middle/late balanced-subset effects initially looked like a
temporal-phase phenomenon.

Further controls showed:

1. middle/late subset choices were confounded with terminal zero events;
2. terminal zeros act primarily as terminal contraction;
3. even after removing zero events, different balanced subsets still differ;
4. those differences are explained by their causal motif and its interaction
   with the existing fast residual.

The update law never reads a logical-step or phase label.

Therefore "phase" is not currently a primitive mechanism.

## Current boundary

The mechanism now has a more precise decomposition:

- object schedule determines the multiplicative transform `A`;
- causal signs determine additive drive `b`;
- prior fast state determines transformed baseline `A f_start`;
- their alignment determines anisotropy amplification or cancellation;
- gate activation follows from the resulting anisotropy threshold.

This is a purely dynamical geometric explanation.

FOUNDATION §38 remains OPEN / exploratory.
