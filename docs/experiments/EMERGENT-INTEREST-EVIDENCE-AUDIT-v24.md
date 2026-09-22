# Emergent-Interest Evidence Audit v24

Status: **EI-BASIN-003 formal NO-GO exposes a piecewise chart boundary; §38 remains OPEN / exploratory**

Date: 2026-09-22

## New formal evidence

EI-BASIN-003 tests fresh local reaction-coordinate equivalence.

Preregistration freeze:

`ce6708b`

Implementation freeze:

`8a5a0b2`

Formal population:

- 128 fresh worlds;
- roots 240M–243M;
- six held-out orthogonal directions, indices 3..8;
- four matched future environments;
- H=8;
- scale 5;
- target gap shift +0.03.

Verdict:

**38 / 40 NO-GO**

Failed frozen checks:

- geometry eligibility >=50%;
- at least 12 eligible worlds per block.

Observed eligibility is **57/128 = 44.53%** and block counts are
**15/15/18/9**.

## Conditional equivalence is strong

All frozen equivalence criteria pass among eligible worlds.

Mean matched ± capture difference:

**0.04971 step**

Bootstrap upper 95% bound:

**0.10088**

Capture-difference fraction:

**1.535%**

First-owner difference:

**1.023%**

Next-same difference:

**0.219%**

All six held-out direction means, all four environment means, and all four
eligible-block means satisfy the frozen margins.

This cannot rescue the formal NO-GO because sufficient chart coverage was part
of the preregistered claim.

## Why coverage fails

The full selected-owner slow gap is max-minus-max and therefore piecewise
affine.

Formal reason counts:

- 57 ok;
- 57 gap drift;
- 14 d-norm gate.

Among gap-drift worlds:

- 27 cross a max-identity boundary on the ALONG +0.03 branch;
- 30 remain valid on ALONG but cross under at least one held-out orthogonal
  direction.

Thus the scalar coordinate works very well inside a local max-identity cell
but a single cell does not cover enough fresh post-replay states at the frozen
scale.

## Updated strongest non-semantic account

The controlled chain is now:

`causal history`
→ affine fast dynamics
→ resettable eligibility
→ exact local slow write
→ finite shared capacity
→ retained slow score geometry
→ endogenous selection
→ genuine replay
→ **piecewise slow max-identity geometry**
→ local owner-gap reaction coordinate
→ causal capture basin
→ persistence / turnover.

This account is more detailed than the earlier scalar-basin picture while
remaining non-semantic.

## Prospective value remains unsupported

EI-CHOICE-001 and EI-CHOICE-003 remain formal NO-GOs.

EI-BASIN-003 does not rescue either claim.

A piecewise attractor geometry can generate repeated return without optimizing
future replay value.

## Effect on §38

The result raises, rather than lowers, the standard for semantic
interpretation.

The next high-information question is whether a small set of piecewise local
charts can explain the remaining state dependence on spent formal roots.

If yes, the non-semantic dynamical null becomes stronger.

If no, the residual higher-dimensional coordinate should be identified before
introducing any semantic construct.

FOUNDATION §38 remains **OPEN / exploratory**.
