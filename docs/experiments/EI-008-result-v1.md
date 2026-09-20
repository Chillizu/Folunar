# EI-008 — Intrinsic Harmonic Operator Consolidation result v1

Status: **PASS — lossless 49D intrinsic compression + independently confirmed continuous collateral advantage**

Result date: 2026-09-20

Preregistration freeze:

- commit: `7070262`
- file: `docs/experiments/EI-008-intrinsic-operator-manifold.md`

Implementation freeze:

- commit: `9e8ce7c`
- full code revision in manifest:
  `9e8ce7c`

Raw formal artifacts:

- `runs/ei008-confirmatory-v1/`

## Candidate

EI-008 does not introduce a new local learning law.

It expresses the frozen EI-007 operator-write eligibility dynamics in the
intrinsic operator manifold induced by the fixed degree<=3 real
spherical-harmonic feature map.

The nominal symmetric 16x16 operator space has 136 coordinates, but accessible
rank-1 writes of the form

`phi(u) phi(u)^T`

lie in a 49-dimensional manifold.

A deterministic, label-free static 136x49 basis H is generated from frozen
integer sphere directions only.

The dynamic state is represented entirely in this intrinsic coordinate system.

## State compression

EI-008 persists exactly:

- fast coordinates f: 49 float64;
- slow coordinates s: 49 float64;
- eligibility basis Q: 49x49 float64;
- active rank: uint64.

Total:

**20,000 bytes**

EI-007 used:

**152,072 bytes**

Therefore EI-008 uses:

**13.15%** of EI-007 persistent-state bytes

or approximately:

**7.60x less persistent state**.

EI-008 remains larger than EI-005's 6,144-byte state, so this is not a free
capacity improvement.

## Formal protocol

Track A:

- 128 new worlds;
- paired A/B clones;
- seed `45_000_653 + seed_index`.

Track B:

- 64 new worlds;
- paired A/B clones;
- checkpoints through 16,384 completed nuisance events;
- seed `46_000_659 + seed_index`.

Track C:

- four independent blocks x64 worlds = 256 worlds;
- AB and BA order branches per world;
- exact frozen 4,096-event capacity washes;
- same-world EI-005 baseline;
- same-world EI-007 coordinate-equivalence comparator;
- roots:
  - `47_000_663 + 10*seed_index`
  - `48_000_667 + 10*seed_index`
  - `49_000_673 + 10*seed_index`
  - `50_000_677 + 10*seed_index`

The long formal run was executed in deterministic world-level chunks because
the external command wrapper has a fixed runtime limit. Every world is
seed-pure and independent; chunking changes execution order only.

## Gate verdict

Frozen checks:

**76 / 76 PASS**

Failed checks:

**none**

EI-008 v1 verdict:

**PASS.**

## Track A — formation, migration, persistence

Chapter 1:

- non-IDLE: **100%**
- OPEN action: **94.53%**
- conditional OPEN precision: **94.53%**
- pairwise OPEN: **85.64%**
- consolidation activation: **100%**

Persistence controls:

- restore action agreement: **100%**
- reset IDLE: **100%**
- state-swap donor action agreement: **100%**
- swapped recipient OPEN action: **5.47%**

Chapter 2:

- non-IDLE: **100%**
- new-OPEN action: **93.75%**
- conditional precision: **93.75%**
- pairwise new-OPEN: **85.06%**
- old-OPEN persistence: **6.25%**
- consolidation activation: **100%**

Formal EI-007 equivalence on Track A:

- action agreement: **100%**
- maximum dormant-score difference: **3.997e-15**

## Track B — completed-work interference

At 16,384 completed nuisance events:

EI-008:

- non-IDLE: **100%**
- OPEN action: **96.09%**
- conditional OPEN precision: **96.09%**
- pairwise OPEN: **87.11%**

After one additional quiet tick:

- non-IDLE: **100%**
- OPEN action: **95.31%**
- pairwise OPEN: **86.72%**
- consolidation activation: **2.34%**

Same-world EI-001 comparator:

- non-IDLE: **0%**
- OPEN action: **0%**
- pairwise OPEN: **46.09%**

EI-008 minus EI-001:

- OPEN action: **+96.09pp**
- paired-bootstrap 95% CI: **[+92.19,+99.22]pp**
- pairwise: **+41.02pp**
- paired-bootstrap 95% CI: **[+36.33,+45.70]pp**

Formal EI-007 equivalence through the long stress:

- checkpoint action agreement: **100%**
- post-quiet action agreement: **100%**
- maximum checkpoint score difference: below **2e-14**

Thus intrinsic compression does not change completed-work behavior.

## Track C — coexistence

Single-disposition replication:

- OPEN action: **94.73%**
- pairwise OPEN: **86.91%**

After two dispositions:

### Older

- non-IDLE: **95.90%**
- OPEN action: **79.69%**
- conditional precision: **83.10%**
- pairwise OPEN: **77.29%**

### Newer

- non-IDLE: **92.97%**
- OPEN action: **87.89%**
- conditional precision: **94.54%**
- pairwise OPEN: **84.57%**

Slow-only coexistence:

- older pairwise: **78.03%**
- newer pairwise: **84.08%**

## Track C — selective revision

After revising only the older disposition:

### Revised older

- non-IDLE: **97.66%**
- new-OPEN action: **79.30%**
- conditional precision: **81.20%**
- pairwise new-OPEN: **76.03%**
- old-OPEN persistence: **18.36%**

### Untouched newer

- non-IDLE: **92.58%**
- OPEN action: **79.69%**
- conditional precision: **86.08%**
- pairwise OPEN: **76.61%**

Slow-only after revision:

- revised older: **75.63%**
- untouched newer: **76.27%**

All frozen discrete behavioral guardrails pass.

## Primary continuous collateral claim

The primary EI-008 repair metric uses the EI-MEAS-001 validated mean signed
OPEN-vs-CLOSED pair margin.

Define:

`D_margin = M_before - M_after`

and same-world candidate effect:

`E_margin = D_margin(EI-005) - D_margin(EI-008)`

Positive values favor EI-008.

Pooled across 256 formal worlds:

**E_margin = +0.02512**

Paired-bootstrap 95% CI:

**[+0.02124,+0.02908]**

Frozen requirement:

- mean >= +0.015: **PASS**
- bootstrap lower bound >0: **PASS**

### Independent block replication

Block 0:

- mean **+0.02147**
- CI **[+0.01462,+0.02828]**

Block 1:

- mean **+0.02436**
- CI **[+0.01761,+0.03111]**

Block 2:

- mean **+0.02445**
- CI **[+0.01661,+0.03270]**

Block 3:

- mean **+0.03020**
- CI **[+0.02101,+0.04009]**

All four independent block means are positive.

Every block-specific interval is strictly above zero.

## Leave-one-block-out robustness

Removing each independent block in turn:

- omit block 0:
  +0.02634, CI [+0.02166,+0.03110]
- omit block 1:
  +0.02537, CI [+0.02079,+0.03018]
- omit block 2:
  +0.02534, CI [+0.02094,+0.02996]
- omit block 3:
  +0.02343, CI [+0.01934,+0.02762]

All leave-one-block-out means and lower bounds are positive.

The continuous collateral advantage therefore does not depend on one favorable
seed population.

## Discrete pairwise comparison

The discrete pairwise collateral comparison was frozen as reporting-only, not
as the primary repair criterion.

Pooled effect:

**+1.76pp**

Paired-bootstrap 95% CI:

**[+0.78,+2.73]pp**

Block pairwise effects:

- block 0: +1.37pp, CI crosses zero;
- block 1: +0.98pp, CI crosses zero;
- block 2: +1.95pp, CI above zero;
- block 3: +2.73pp, CI above zero.

This is consistent with EI-MEAS-001: pairwise remains useful as a behavioral
guardrail but is noisier for small collateral effects.

## Non-sacrifice relative to EI-005

EI-008 minus EI-005 revised-older performance:

- pairwise: **-0.68pp**
- continuous signed margin: **-0.00462**

Frozen limits:

- pairwise no worse than -2pp: **PASS**
- margin no worse than -0.01: **PASS**

Thus the confirmed untouched-retention improvement is not purchased by a large
loss in revised-older behavior.

## Formal coordinate equivalence to EI-007

Across all Track-C neutral probes:

- action agreement: **100%**
- maximum dormant score difference: **7.105e-15**
- maximum pair-margin difference: **3.386e-15**

Across all formal inputs:

- maximum operator projection residual:
  **2.484e-13**
- static H Gram error:
  **6.661e-16**
- identity projection residual:
  **1.609e-15**

These are floating-point-scale differences.

The formal evidence supports treating EI-008 as a lossless coordinate
representation of EI-007 for the frozen benchmark-accessible dynamics.

## Interpretation

EI-008 establishes two narrow claims.

First:

> the apparent 136D EI-007 operator state contains a 49D intrinsic accessible
> manifold under the frozen degree<=3 harmonic representation, allowing exact
> formal behavior to be represented in 20,000 persistent bytes rather than
> 152,072.

Second:

> under a new preregistered experiment using the independently validated
> continuous-margin protocol, operator-write eligibility shows a repeatable
> same-world collateral-retention advantage over EI-005 while preserving
> revised-disposition behavior.

This is stronger than EI-007's historical evidence, but it does not rewrite
EI-007's original NO-GO.

## What this does not establish

EI-008 does not establish:

- unlimited disposition capacity;
- learned representation discovery;
- semantic interests;
- subjective curiosity, desire, preference experience, or selfhood;
- ecological-scale lifelong stability;
- that the 49D manifold is universally optimal outside the frozen harmonic
  representation.

FOUNDATION §38 therefore remains:

**OPEN / exploratory.**
