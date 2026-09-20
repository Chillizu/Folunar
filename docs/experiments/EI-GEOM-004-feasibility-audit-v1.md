# EI-GEOM-004 v1 Feasibility / Seed-Contamination Audit

Status: **WITHDRAWN BEFORE CONFIRMATORY RUN**

Date: 2026-09-20

Frozen v1 preregistration:

- commit: `9ff2d77`
- file: `docs/experiments/EI-GEOM-004-threshold-suffix-bridge.md`

## Why v1 is withdrawn

EI-GEOM-004 v1 froze the claim that final eligibility `Q` could always be
reconstructed from an empty basis using only operator writes after the final
sub-threshold clear.

Implementation-time testing exposed a missing boundary case:

> if the perturbation contains **no** sub-threshold clear, EI-008 does not reset
> eligibility and therefore continues accumulating from the inherited
> pre-perturbation basis `Q0`.

The first implementation test encountered exactly this case.

For seed root `156_001_409`:

- pre-perturbation eligibility rank: **49**;
- an affected motif branch had no clear during the perturbation;
- actual final eligibility rank remained **49**;
- empty-suffix reconstruction produced rank **4**.

Therefore the v1 reconstruction rule was incomplete.

The correct general rule is:

- if at least one clear occurs, restart from an empty basis after the final
  clear and accumulate the remaining suffix writes;
- if no clear occurs, continue from inherited `Q0` over the entire
  perturbation.

A fresh exploratory audit using that resettable-accumulator rule reproduced
actual final projectors and slow corrections with **zero numerical error** over
8,960 branches.

## Formal-seed contamination

The v1 implementation test directly called `run_world(0,0)`.

Because the v1 preregistration had already reserved:

- block 0 root `156_001_409`;

this opened a reserved formal seed **before implementation freeze**.

No confirmatory aggregate was computed and no v1 formal verdict was produced,
but the seed contract is no longer clean.

Therefore the entire v1 reserved formal range:

- 156M;
- 157M;
- 158M;
- 159M;

is treated as **spent / contaminated** and may not be reused as confirmatory
evidence.

## Historical status

EI-GEOM-004 v1 is not a PASS and not a formal NO-GO.

It is:

**withdrawn before confirmatory run due to preregistration incompleteness and
formal-seed contamination.**

The frozen v1 document remains in the repository as research history.

## Mechanistic lesson

The failure is informative.

EI-008 eligibility is not merely a "last-clear suffix span."

It is more exactly a:

**resettable operator-span accumulator**

whose state transition is:

- continue inherited eligibility while anisotropy remains above threshold;
- clear eligibility whenever anisotropy falls below threshold;
- after a clear, accumulate only subsequent operator directions.

This corrected mechanism is the basis of EI-GEOM-004 v2.
