# EI-006 — Coverage-Weighted Local Consolidation result v1

Status: **NO-GO — collateral retention improves, but selective revision is weakened**

Result date: 2026-09-20

Preregistration freeze:

- commit: `a80c0c0`
- file: `docs/experiments/EI-006-coverage-weighted-consolidation.md`

Implementation freeze:

- commit: `3dbfd90`
- code revision in manifest: `3dbfd90`

Raw formal artifacts:

- `runs/ei006-confirmatory-v1/`

## Candidate

EI-006 preserves EI-005 exactly except for one local slow-state erasure term.

EI-005:

`S <- S + PAP - PSP`

EI-006:

`rho = ||PSP||F / ||S||F`

`S <- S + PAP - rho PSP`

with `rho=0` when `||S||F=0`.

Everything else remains frozen:

- 16D degree<=3 real spherical-harmonic representation;
- shared fast F, slow S, eligibility E;
- 6144-byte persistent state;
- d=0.825;
- anisotropy threshold 0.80;
- prominence threshold 0.20;
- zero retrieval;
- no object handle, topic ID, semantic interest slot, or target-indexed routing.

## Formal protocol

Track A:

- 128 worlds;
- paired A/B clones;
- `33_000_467 + seed_index`.

Track B:

- 64 worlds;
- paired A/B clones;
- frozen EI-002 checkpoints through 16,384 completed nuisance events;
- `34_000_479 + seed_index`.

Track C:

- 128 capacity worlds;
- AB and BA order branches;
- exact frozen EI-004 4,096-event washes;
- same-world unchanged EI-005 comparator;
- root `35_000_491 + 10*seed_index`.

Bootstrap:

- 10,000 deterministic resamples;
- seed `20261002`.

Because Track C exceeded the single-command runtime limit in serial execution,
worlds were executed in deterministic independent chunks / worker processes.
Each `run_track_c_world(i)` is seed-pure; execution order does not alter any
world state or aggregate result.

## Gate verdict

Frozen checks:

- **74 / 78 PASS**
- **4 / 78 FAIL**

Failed checks:

- `44_c_revised_pair`
- `58_repair_drop_improvement`
- `59_repair_bootstrap`
- `60_repair_non_sacrifice`

**EI-006 v1 verdict: NO-GO.**

## Track A — formation and single-disposition revision

All Track-A checks pass.

Chapter 1:

- non-IDLE: **100%**
- OPEN action: **92.58%**
- conditional precision: **92.58%**
- pairwise OPEN: **86.62%**
- consolidation activation: **100%**

Persistence controls:

- restore action agreement: **100%**
- reset IDLE: **100%**
- state-swap donor agreement: **100%**
- swapped recipient-OPEN action: **7.42%**

Chapter 2:

- non-IDLE: **100%**
- new-OPEN action: **97.27%**
- conditional precision: **97.27%**
- pairwise new-OPEN: **86.82%**
- old-OPEN persistence: **2.73%**
- consolidation activation: **100%**

Thus the coverage-weighted law does not damage the ordinary one-disposition
formation / revision track.

## Track B — completed-work interference

All Track-B checks pass.

At 16,384 completed nuisance events:

EI-006:

- non-IDLE: **99.22%**
- OPEN action: **94.53%**
- conditional precision: **95.28%**
- pairwise OPEN: **86.91%**
- mean fast anisotropy: **0.3378**

After one additional quiet tick:

- non-IDLE: **99.22%**
- OPEN action: **94.53%**
- pairwise OPEN: **86.91%**
- consolidation activation: **0%**

Same-world EI-001 comparator:

- non-IDLE: **0%**
- OPEN action: **0%**
- pairwise OPEN: **47.85%**

Paired EI-006 minus EI-001:

- OPEN action: **+94.53pp**
- bootstrap 95% CI: **[+90.63,+97.66]pp**
- pairwise: **+39.06pp**
- bootstrap 95% CI: **[+35.35,+42.97]pp**

The long completed-work robustness of EI-005 is preserved.

## Track C — coexistence

Single-disposition replication:

- OPEN action: **95.70%**
- pairwise OPEN: **89.06%**

After two dispositions are consolidated:

### Older

- non-IDLE: **96.09%**
- OPEN action: **83.20%**
- pairwise OPEN: **78.32%**

### Newer

- non-IDLE: **96.48%**
- OPEN action: **92.19%**
- pairwise OPEN: **85.06%**

Coexistence floor:

- **78.32%**

Slow-only coexistence:

- older: **79.10%**
- newer: **84.96%**

So EI-006 preserves strong two-disposition coexistence.

## Track C — selective revision

After revising only the older disposition:

### Revised older

- non-IDLE: **99.22%**
- new-OPEN action: **75.78%**
- conditional precision: **76.38%**
- pairwise new-OPEN: **71.39%**
- old-OPEN persistence: **23.44%**

### Untouched newer

- non-IDLE: **93.36%**
- OPEN action: **81.25%**
- conditional precision: **87.03%**
- pairwise OPEN: **75.78%**

Slow-only:

- revised older: **70.90%**
- untouched newer: **76.46%**

The untouched disposition remains strong.

However revised-older pairwise falls below the frozen 72% minimum:

- observed: **71.39%**
- required: **>=72%**

## The intended collateral repair

Before revision:

- newer pairwise: **85.06%**

After revising older:

- untouched newer pairwise: **75.78%**

EI-006 collateral drop:

- **9.28pp**

This passes the original EI-005 selective-retention bound:

- frozen maximum: **10pp**

Thus coverage weighting does reduce raw collateral enough to fix the old
standalone threshold on these formal worlds.

## Same-world EI-005 causal comparator

Frozen EI-005 on the exact same capacity worlds / washes:

- newer before revision: **85.74%**
- untouched newer after revision: **75.20%**
- collateral drop: **10.55pp**
- revised older: **74.71%**

EI-006 relative to EI-005:

### Collateral-drop improvement

`10.55pp - 9.28pp = +1.27pp`

Frozen requirement:

- improvement >= **2pp**

Result:

- **FAIL**

Paired bootstrap 95% CI for collateral-drop improvement:

- **[-0.29,+2.83]pp**

Frozen requirement:

- lower bound >0

Result:

- **FAIL**

### Revised-older non-sacrifice guard

EI-006 revised older:

- **71.39%**

EI-005 revised older:

- **74.71%**

Delta:

- **-3.32pp**

Frozen guard:

- no worse than **-3.00pp**

Result:

- **FAIL**

## Mechanistic interpretation

Coverage-weighted erasure behaves exactly in the direction suggested by the
feasibility hypothesis:

> erasing less of the currently covered slow subspace preserves more of the
> untouched disposition.

But the same reduction in erasure also leaves more obsolete structure from the
disposition being revised.

Therefore EI-006 exposes a stability-plasticity tradeoff:

- stronger local erasure improves revision but causes collateral damage;
- weaker local erasure protects other dispositions but under-corrects the
  revised one.

A single scalar erase gain derived only from total subspace coverage is
insufficient to cleanly resolve the two objectives.

The issue is now narrower than EI-005:

> the candidate needs direction-sensitive preservation / revision inside the
> overlapping eligibility subspace, not merely a scalar amount of erasure.

## What not to do next

Do not repair this result by:

- tuning a scalar gamma between rho and 1;
- introducing a hand-selected exponent on rho;
- relaxing the 10pp collateral threshold;
- adding disposition IDs or per-interest slots.

Those would mostly move along the observed stability-plasticity tradeoff rather
than solve it.

## Next mechanism question

Can the shared slow update distinguish, inside the current overlapping
subspace, which components are supported by the new structured evidence and
which components should be preserved because the new evidence does not explain
them?

Promising directions include:

- residual-direction writes rather than scalar erase gain;
- evidence-conditioned low-rank replacement;
- shared local least-squares / predictive reconstruction;
- orthogonal residual preservation inside P;
- synaptic-importance style protection derived from generic shared geometry,
  without semantic identity routing.

FOUNDATION §38 remains **OPEN / exploratory**.
