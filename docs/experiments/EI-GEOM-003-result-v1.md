# EI-GEOM-003 — Affine Causal-Motif Interference result v1

Status: **PASS — balanced causal-motif effects are exactly affine and complement asymmetry is explained by baseline–drive interference**

Result date: 2026-09-20

Preregistration freeze:

- commit: `d5ba158`
- file: `docs/experiments/EI-GEOM-003-affine-causal-motif.md`

Implementation freeze:

- commit: `9c08d82`

Raw formal artifacts:

- `runs/ei-geom003-confirmatory-v1/`

## Scope

EI-GEOM-003 changes no candidate mechanism.

It keeps EI-008 unchanged and tests whether balanced causal-motif effects on
fast anisotropy can be decomposed exactly into:

- a transformed pre-existing fast residual;
- an additive motif drive.

Formal population:

- 4 independent blocks;
- 16 lifetimes per block;
- 64 lifetimes total;
- all 70 balanced 8-step motifs per lifetime;
- 4,480 motif orientations / complement comparisons.

## Gate verdict

Frozen checks:

**29 / 29 PASS**

Failed checks:

**none**

EI-GEOM-003 v1 verdict:

**PASS.**

## Exact affine identity

For fixed object schedule define:

- `f_+`: state after motif `m`;
- `f_-`: state after sign-complement `-m`;
- `f_0`: state after the same object schedule with all causal deltas set to 0.

Define:

`a=(f_+ + f_-)/2`

`b=(f_+ - f_-)/2`.

Formal results:

- max midpoint error `|a-f_0|`:
  **9.99e-16**
- max positive reconstruction error:
  **1.11e-15**
- max negative reconstruction error:
  **1.11e-15**

Thus, to numerical precision:

`f_+ = f_0 + b`

`f_- = f_0 - b`.

This is the finite-sequence affine form expected from the frozen EI-008 update.

## Exact anisotropy cross-term identity

Let `L` remove the trace / isotropic component.

Define:

`A=L(f_0)`

`B=L(b)`.

Then:

`F_+=A+B`

`F_-=A-B`.

Therefore:

`||F_+||^2 - ||F_-||^2 = 4<A,B>`.

Formal maximum absolute error:

**2.66e-14**

Correlation between predicted cross term and observed squared-anisotropy
difference:

**1.000000000000**

The gate-threshold decision predicted from `||A+B||` / `||A-B||` matches
the direct EI-008 anisotropy-threshold decision for:

**100% of formal branches**

## Alignment controls motif asymmetry

Across 4,480 formal motif orientations:

- correlation between cosine alignment
  `cos(A,B)`
  and anisotropy-norm contrast
  `||A+B||-||A-B||`:
  **+0.94373**
- mean absolute alignment:
  **0.92703**
- correlation between drive norm `||B||` and absolute anisotropy contrast:
  **+0.74402**

Thus motif effects are not well described as a standalone property of the motif.

They depend strongly on whether the motif drive aligns with or opposes the
transformed pre-existing fast residual.

## Balanced-motif heuristic descriptors

Across the 70 balanced motifs:

- correlation between absolute exponentially weighted signed residual
  `|E(m)|`
  and mean anisotropy:
  **+0.71156**
- correlation between maximum absolute prefix excursion and mean anisotropy:
  **+0.57677**

Both frozen heuristic checks pass.

These descriptors are useful but incomplete.

The exact baseline–drive interference equation explains substantially more than
a simple temporal label such as "early", "late", "clustered", or "unfinished".

## Independent block replication

All four blocks reproduce the exact structure.

Alignment / anisotropy-contrast correlation:

- block 0: **+0.95411**
- block 1: **+0.93515**
- block 2: **+0.94298**
- block 3: **+0.94343**

Cross-term / squared-anisotropy correlation is effectively 1.0 in every block.

Maximum midpoint error in every block remains below `1e-15`.

Maximum cross-term error in every block remains below `3e-14`.

## Mechanistic interpretation

For a fixed sequence of object directions, each EI-008 fast update has affine
form:

`f'=(I-alpha zz^T)f + delta z`.

Composing a finite fixed object schedule therefore gives:

`f_end = A f_start + b(delta_1,...,delta_n)`.

For sign-complement motifs:

`f_+ = A f_start + b`

`f_- = A f_start - b`.

The apparent "temporal motif effect" is therefore interference between:

- the multiplicatively transformed pre-existing fast residual `A f_start`;
- the additive causal drive `b`.

No explicit temporal-phase, completion, unfinishedness, curiosity, or
interest variable is required.

## Relationship to the terminal-zero diagnostics

The exploratory diagnostics preceding EI-GEOM-003 also showed:

- leading zero events are nearly equivalent to no-zero controls;
- middle zero events have small/moderate effects;
- terminal zero events strongly contract final anisotropy because no later
  non-zero event rebuilds the fast residual.

EI-GEOM-003 does not formalize those exploratory terminal-zero findings.

Its PASS is restricted to fixed-schedule affine motif interference.

## Interpretation boundary

EI-GEOM-003 does not establish:

- subjective unfinishedness;
- subjective temporal phase;
- curiosity;
- boredom or satiation;
- semantic closure;
- human recency effects.

FOUNDATION §38 remains **OPEN / exploratory**.
