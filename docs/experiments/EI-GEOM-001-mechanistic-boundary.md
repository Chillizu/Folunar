# EI-GEOM-001 Mechanistic Boundary Note

Status: **NO-GO — geometry explanation largely confirmed; gate-specific positive-competence claim fails**

Date: 2026-09-20

EI-GEOM-001 leaves EI-008 unchanged and asks why competence accumulation is
more stable than owner-gap turnover.

## Exact result for competence

The signed OPEN-vs-CLOSED competence margin is linear in the shared state.

For every formal branch:

`ΔM_slow = <Δs,g_M>`

to numerical precision.

Maximum absolute error:

**1.1e-15**

This is a structural identity of the frozen readout.

## Exact local result for owner-gap

Owner-gap is:

`max_owner score - max_other score`.

Within a region where the maximizing owner object and competitor do not change:

`ΔG_slow = <Δs,g_G>`

again to numerical precision.

No-switch maximum error:

**1.1e-15**

But 28.1% of formal high-coverage branches change at least one argmax identity,
and their mean local-prediction error rises to **0.184**.

The attention readout is therefore piecewise linear.

## Mixed-sign slow geometry

Among gate-active high-coverage branches:

- 60.8% locally reduce owner-gap;
- 39.2% locally increase owner-gap.

Thus slow consolidation has no hard-coded attention-turnover sign.

Average turnover emerges from the distribution of lifetime geometries.

This helps explain why EI-LIFE-002's owner-gap effect was robustly negative but
smaller than its preregistered minimum magnitude.

## Failed gate interpretation

The preregistration expected at least 90% of gate-active branches to have
positive competence projection.

Actual:

**65.6%**

Therefore quiet-gate activation does not mean "this update is good for
competence."

It means only that the frozen fast anisotropy and eligibility conditions permit
a slow write.

The evaluator-specific sign is determined by geometric alignment.

## Updated mechanism picture

The cleaner interpretation is:

- EI-008 creates a generic slow correction vector;
- each behavioral quantity is a different readout direction or piecewise
  readout over that vector;
- competence is globally linear;
- owner-gap is piecewise linear because current winners can change;
- positive or negative behavioral effects depend on state/readout geometry,
  not semantic labels embedded in the update law.

FOUNDATION §38 remains OPEN / exploratory.
