# EI-BASIN-003 Mechanistic Boundary Note

Status: **38/40 NO-GO — local equivalence survives inside cells, population coverage fails**

Date: 2026-09-22

## Formal failure

EI-BASIN-003 preregistered a scale-5 local-equivalence claim on 128 fresh
worlds and six held-out orthogonal directions.

The formal gate fails 2 of 40 checks:

- geometry eligibility is **44.53%**, below the frozen 50% minimum;
- block 3 has **9** eligible worlds, below the frozen minimum of 12.

The verdict is NO-GO.

## What did not fail

Inside the 57 eligible worlds, every frozen equivalence threshold passes.

Most importantly:

- mean matched ± capture difference: **0.0497 step**;
- bootstrap upper 95% bound: **0.1009 < 0.15**;
- capture-difference fraction: **1.54%**;
- first-owner difference fraction: **1.02%**;
- next-same difference fraction: **0.22%**.

All six held-out direction means and all four environment means remain below
their frozen limits.

Thus the NO-GO is not caused by large H=8 divergence after exact equal-gap
matching.

## Piecewise geometry is the boundary

The full selected-owner gap is a max-minus-max functional.

It is therefore piecewise affine, not globally affine.

Among 57 formal `gap_drift` worlds:

- 27 cross a max-identity boundary on ALONG +0.03 itself;
- 30 preserve ALONG but cross a boundary under at least one orthogonal branch.

This explains why a scalar local coordinate can be highly predictive and
causal inside one cell yet fail to provide enough population coverage at a
fixed perturbation scale.

## Updated mechanism picture

The clean mechanistic account is now:

`slow state s`
→ piecewise max-identity cell
→ local scalar gap G
→ local capture dynamics.

Within a cell, G behaves like a strong reaction coordinate.

Across cell boundaries, additional information is required to know which pair
of objects realizes the max-minus-max functional.

That additional information need not be semantic. It can be ordinary
piecewise-linear score geometry.

## What is still unsupported

Nothing in this result establishes:

- explicit owner identity;
- an interest state;
- prospective utility;
- curiosity;
- boredom;
- desire;
- awareness;
- conscious attention;
- subjective salience.

The formal NO-GO is a geometry-domain failure.

FOUNDATION §38 remains **OPEN / exploratory**.
