# EI-GEOM-004 v2 Mechanistic Boundary Note

Status: **PASS — eligibility is a resettable span accumulator linking fast trajectory to slow replacement**

Date: 2026-09-20

## v1 boundary correction

EI-GEOM-004 v1 incorrectly assumed that final eligibility could always be
reconstructed from an empty post-clear suffix.

That fails when no clear occurs and inherited `Q0` survives.

v1 was withdrawn before confirmatory execution and its reserved seed range was
discarded.

v2 fixes the mechanism without changing EI-008.

## Exact eligibility rule

The frozen candidate behaves as:

- continue inherited eligibility while anisotropy remains above threshold;
- clear eligibility whenever anisotropy drops below threshold;
- after clearing, rebuild eligibility from subsequent operator writes.

The v2 formal run reconstructs the final eligibility projector with **zero
numerical error** across 8,960 branches.

## Why threshold timing matters

Threshold timing does not encode a semantic concept such as recency or
unfinishedness.

Its mechanistic effect is narrower:

- a late clear can leave too few subsequent object directions to recover the
  previous operator span;
- an earlier clear can be behaviorally irrelevant if the subsequent suffix
  re-covers the same operator span.

Formally:

- both branches fully recovered -> same projector in 100% of reset pairs;
- one/both truncated -> different projector in 100%.

Thus eligibility depends on **post-reset operator coverage**, not the timestamp
of the clear by itself.

## Slow-write bridge

Complement slow-write difference is exactly:

`Δc = D + E`

where:

- `D` is the fast-target term;
- `E` is the eligibility-projector term.

If projectors are identical, `E` vanishes to machine precision.

If projectors differ, the formal mean norms are:

- `||E|| = 1.310`
- `||D|| = 0.849`

and projector distance predicts `||E||` with `r=0.932`.

Therefore eligibility can be the dominant pathway by which fast causal
trajectory changes later slow consolidation.

## Current mechanism picture

The controlled chain can now be written:

`environmental causal sequence`
`-> affine fast trajectory A f+b`
`-> anisotropy threshold history`
`-> resettable eligibility span Q`
`-> slow replacement P_Q(d-s)`
`-> behavioral readouts`.

No dedicated interest, recency, completion, or salience variable is required
for this chain.

FOUNDATION §38 remains OPEN / exploratory.
