# EI-GEOM-004 v2 — Resettable Eligibility-Span Bridge result v1

Status: **PASS — fast trajectory, threshold-conditioned eligibility, and slow replacement are formally connected**

Result date: 2026-09-20

v1 historical status:

- preregistration freeze: `9ff2d77`
- status: **WITHDRAWN BEFORE CONFIRMATORY RUN**
- reason: incomplete no-clear reconstruction plus implementation-time formal-seed contamination
- audit: `docs/experiments/EI-GEOM-004-feasibility-audit-v1.md`

v2 preregistration freeze:

- commit: `8febb4c`
- file: `docs/experiments/EI-GEOM-004-v2-resettable-span-bridge.md`

v2 implementation freeze:

- commit: `efa6d1f`

Raw v2 formal artifacts:

- `runs/ei-geom004-v2-confirmatory-v1/`

## Scope

EI-GEOM-004 v2 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests the bridge:

`fast trajectory -> threshold-conditioned reset/continuation of Q -> P_Q(d-s)`.

Formal population:

- 4 independent blocks;
- 16 lifetimes per block;
- 64 lifetimes total;
- all 70 balanced motifs and exact complements;
- 4,480 complement pairs;
- 8,960 eligibility branches.

Fresh v2 formal seeds are disjoint from the withdrawn v1 range.

## Gate verdict

Frozen checks:

**35 / 35 PASS**

Failed checks:

**none**

EI-GEOM-004 v2 verdict:

**PASS.**

## Exact resettable eligibility reconstruction

For every perturbation branch, EI-008's actual final eligibility projector was
reconstructed using the corrected rule:

- if at least one anisotropy clear occurred, restart from empty eligibility
  after the final clear and accumulate the remaining operator writes;
- if no clear occurred, continue from inherited `Q0` over all perturbation
  writes.

Formal results:

- rank match rate: **100%**
- maximum projector error: **0.0**
- maximum slow-correction reconstruction error: **0.0**

Thus the final eligibility state is exactly a resettable operator-span
accumulator under the frozen implementation.

## Reset versus continuation

Across 8,960 branches:

- at least one threshold clear: **97.99%**
- no clear / inherited continuation: **2.01%**

This formally validates the boundary case that caused v1 withdrawal.

The final eligibility-rank distribution includes:

- rank 0: 2,384 branches
- rank 1: 58
- rank 2: 8
- rank 3: 96
- rank 4: 6,280
- rank 49: 134

The rank-49 cases are compatible with inherited eligibility continuation and
would have been mischaracterized by the withdrawn empty-suffix v1 rule.

## Reset suffix timing

Among reset branches:

- mean suffix length after final clear: **7.946 events**
- final clear during last four object updates: **28.998%**

Both preregistered regime guards pass.

Among complement pairs where both branches reset:

- both recover the full selected-object span: **43.13%**
- one or both remain truncated: **56.87%**

This gives substantial populations in both recovery regimes.

## Full recovery versus truncation

When both complement branches recover the full selected-object operator span:

- identical-projector rate: **100%**

When both branches reset and one or both remain truncated:

- different-projector rate: **100%**

Thus crossing time matters only insofar as it changes which operator directions
remain available after the last clear.

If the suffix re-covers the complete selected span, distinct threshold histories
can converge to the same final eligibility projector.

If the suffix is too short / incomplete, eligibility remains geometrically
different.

## Exact slow-write complement decomposition

For complement pair:

`c_+=P_+(d_+-s)`

`c_-=P_-(d_--s)`.

Define:

`D=0.5(P_++P_-)(d_+-d_-)`

`E=0.5(P_+-P_-)(d_++d_--2s)`.

Formal maximum error in:

`c_+-c_-=D+E`

is:

**4.44e-15**

This is floating-point precision.

Interpretation:

- `D` isolates fast-target difference under the mean eligibility projector;
- `E` isolates eligibility-projector difference under the mean residual
  target.

## Same-projector regime

Across all complement pairs:

- identical final projector: **44.38%**
- different final projector: **55.63%**

For identical-projector pairs:

- maximum eligibility-term norm `||E||`:
  **1.21e-15**
- maximum vector residual
  `||(c_+-c_-)-D||`:
  **5.11e-15**

Thus when eligibility is the same, slow-write difference is entirely the
fast-target term to numerical precision.

## Different-projector regime

For different-projector pairs:

- mean eligibility-projector term norm:
  **1.3099**
- mean fast-target term norm:
  **0.8494**

The eligibility term is larger on average.

Projector Frobenius distance predicts eligibility-term magnitude at:

**Pearson r = +0.9320**

Thus motif-dependent eligibility truncation is not a minor bookkeeping effect.
When the final eligibility spans differ, the projector pathway can dominate the
slow-write difference.

## Independent block replication

Projector-distance / eligibility-term correlation:

- block 0: **+0.9671**
- block 1: **+0.9430**
- block 2: **+0.8967**
- block 3: **+0.9311**

Every block also has:

- maximum projector reconstruction error: **0.0**
- maximum correction reconstruction error: **0.0**
- maximum complement-decomposition error below `4.5e-15`

All block-robustness gates pass.

## Exact cached execution

The previously frozen cached evaluator remains byte-identical to canonical
EI-008 execution for:

- completed-work wash;
- complete chapter replay;
- full K=8 lifetime construction.

All cache-equivalence guards pass.

## Integrated mechanism

EI-GEOM-003 established:

`f_end=A f_start+b`

for fixed object schedules.

EI-GEOM-004 v2 now establishes how that fast trajectory reaches slow state.

During the trajectory:

1. fast anisotropy is updated;
2. sub-threshold anisotropy clears eligibility;
3. eligibility then accumulates operator directions until the next clear;
4. if no clear occurs, inherited eligibility persists and continues
   accumulating;
5. quiet consolidation applies:
   `P_Q(d-s)`.

Thus a compact bridge is now formally supported:

`A f+b -> threshold history -> resettable Q -> P_Q(d-s)`.

## Interpretation boundary

EI-GEOM-004 v2 does not establish:

- subjective recency;
- subjective salience;
- unfinishedness or completion;
- curiosity;
- boredom;
- interest;
- semantic episode boundaries.

FOUNDATION §38 remains **OPEN / exploratory**.
