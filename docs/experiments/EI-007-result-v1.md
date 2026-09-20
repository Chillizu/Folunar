# EI-007 — Operator-Write Eligibility Consolidation result v1

Status: **NO-GO — strong absolute behavior, but no same-world collateral-repair advantage over EI-005**

Result date: 2026-09-20

Preregistration freeze:

- commit: `dfb031c`
- file: `docs/experiments/EI-007-operator-write-eligibility.md`

Implementation freeze:

- commit: `d3e4c6c`
- full code revision in manifest:
  `d3e4c6c978fd1526a56ba56402046e10455e69b8`

Raw formal artifacts:

- `runs/ei007-confirmatory-v1/`

## Candidate

EI-007 keeps the EI-005 fixed deterministic 16D degree<=3 real
spherical-harmonic representation and fast/slow dynamics.

It replaces feature-subspace eligibility with exact operator-write eligibility.

Each plastic event directly writes the symmetric rank-1 operator:

`vv^T`

EI-007 maps that operator to a Frobenius-isometric 136D symmetric coordinate
vector and maintains a fixed orthonormal basis for the span of recently written
operators.

Quiet consolidation applies only the correction supported by that operator
span:

`residual = svec(A(F) - S)`

`delta = Q(Q^T residual)`

`S <- S + smat(delta)`

No object ID, topic ID, disposition label, semantic interest slot, retrieval
index, or scalar stability/plasticity gain is used.

## Explicit state cost

Persistent state is fixed but substantially larger than EI-005/EI-006:

- F: 2,048 bytes;
- S: 2,048 bytes;
- operator basis Q: 147,968 bytes;
- uint64 rank: 8 bytes.

Total:

**152,072 bytes**

EI-005/EI-006 used 6,144 bytes.

EI-007 therefore uses approximately **24.75x** more persistent state.

This cost is part of the formal interpretation.

## Formal protocol

Track A:

- 128 worlds;
- paired A/B clones;
- seed `37_000_601 + seed_index`.

Track B:

- 64 worlds;
- paired A/B clones;
- frozen EI-002 checkpoints through 16,384 completed nuisance events;
- seed `38_000_607 + seed_index`.

Track C:

- 128 capacity worlds;
- AB and BA order branches;
- exact frozen 4,096-event capacity washes;
- same-world unchanged EI-005 comparator;
- root `39_000_613 + 10*seed_index`.

Bootstrap:

- 10,000 deterministic paired resamples;
- seed `20261004`.

Formal worlds were executed with deterministic world-level parallelism because
the exact 136D operator basis made the serial run exceed the tool runtime
limit. Each world is seed-pure and has no shared state, so parallel execution
changes only execution order, not experiment semantics.

## Gate verdict

Frozen checks:

- **82 / 84 PASS**
- **2 / 84 FAIL**

Failed checks:

- `58_repair_drop_improvement`
- `59_repair_bootstrap`

**EI-007 v1 verdict: NO-GO.**

## Track A — formation and ordinary revision

All Track-A checks pass.

Chapter 1:

- non-IDLE: **100%**
- OPEN action: **96.09%**
- conditional OPEN precision: **96.09%**
- pairwise OPEN: **87.11%**
- consolidation activation: **100%**

Persistence controls:

- restore action agreement: **100%**
- reset IDLE: **100%**
- state-swap donor action agreement: **100%**
- swapped recipient-OPEN action: **3.91%**

Chapter 2:

- non-IDLE: **100%**
- new-OPEN action: **97.27%**
- conditional precision: **97.27%**
- pairwise new-OPEN: **85.35%**
- old-OPEN persistence: **2.73%**
- consolidation activation: **100%**

Maximum formal Track-A active-basis Gram error:

**1.33e-15**

Thus restricting eligibility to directly written operator directions does not
damage the ordinary one-disposition formation / revision track.

## Track B — completed-work interference

All Track-B checks pass.

At 16,384 completed nuisance events:

EI-007:

- non-IDLE: **99.22%**
- OPEN action: **97.66%**
- conditional OPEN precision: **98.43%**
- pairwise OPEN: **88.09%**
- mean fast anisotropy: **0.3804**
- mean active operator rank: **1.53**

After one additional quiet tick:

- non-IDLE: **99.22%**
- OPEN action: **96.88%**
- pairwise OPEN: **87.11%**
- consolidation activation: **3.13%**

Same-world EI-001 comparator:

- non-IDLE: **0%**
- OPEN action: **0%**
- pairwise OPEN: **50.98%**

EI-007 minus EI-001:

- OPEN action: **+97.66pp**
- paired-bootstrap 95% CI: **[+94.53,+100.00]pp**
- pairwise: **+37.11pp**
- paired-bootstrap 95% CI: **[+33.20,+41.02]pp**

Long completed-work robustness is therefore preserved.

## Track C — two-disposition coexistence

Single-disposition replication:

- OPEN action: **95.70%**
- pairwise OPEN: **87.11%**

After two dispositions are consolidated:

### Older

- non-IDLE: **97.66%**
- OPEN action: **80.47%**
- conditional OPEN precision: **82.40%**
- pairwise OPEN: **77.54%**

### Newer

- non-IDLE: **94.92%**
- OPEN action: **89.45%**
- conditional OPEN precision: **94.24%**
- pairwise OPEN: **84.08%**

Coexistence floor:

- **77.54%**

Slow-only coexistence:

- older: **78.42%**
- newer: **84.38%**

The candidate therefore supports strong two-disposition coexistence on the
absolute frozen criteria.

## Track C — selective revision

After revising only the older disposition:

### Revised older

- non-IDLE: **98.44%**
- new-OPEN action: **80.08%**
- conditional precision: **81.35%**
- pairwise new-OPEN: **72.56%**
- old-OPEN persistence: **18.36%**

### Untouched newer

- non-IDLE: **95.31%**
- OPEN action: **80.86%**
- conditional precision: **84.84%**
- pairwise OPEN: **76.95%**

Collateral drop:

`84.08% - 76.95% = 7.13pp`

Frozen absolute maximum:

- **10pp**

So all absolute selective-revision criteria pass.

Slow-only after revision:

- revised older: **72.07%**
- untouched newer: **76.86%**

Order diagnostics also pass:

- older AB/BA difference: 3.13pp;
- newer difference: 2.54pp;
- revised difference: 4.49pp;
- untouched difference: 3.13pp.

## Same-world EI-005 causal comparator

This comparison is decisive.

Frozen EI-005 was run on the **same Track-C worlds and exact wash streams**.

EI-005 on these worlds:

- older pairwise: **74.32%**
- newer pairwise: **83.79%**
- revised older: **72.85%**
- untouched newer: **77.15%**

EI-005 collateral drop:

`83.79% - 77.15% = 6.64pp`

EI-007 collateral drop:

**7.13pp**

Therefore:

`EI-005 drop - EI-007 drop = -0.49pp`

The operator-write candidate does **not** reduce collateral relative to EI-005
on the formal paired worlds.

Paired-bootstrap 95% CI:

**[-1.95,+0.98]pp**

The interval crosses zero and is centered slightly in the wrong direction.

Frozen requirements:

- improvement >=1.5pp: **FAIL**
- bootstrap lower bound >0: **FAIL**

## Non-sacrifice controls

Despite the failed repair claim, EI-007 does not materially sacrifice the other
roles.

Revised older:

- EI-007: 72.56%
- EI-005: 72.85%
- delta: **-0.29pp**

Frozen minimum:

- no worse than -2pp: **PASS**

Older coexistence:

- EI-007: 77.54%
- EI-005: 74.32%
- delta: **+3.22pp**

Frozen minimum:

- no worse than -2pp: **PASS**

Thus operator eligibility appears to improve older coexistence on these worlds
without materially weakening revision, but it does not establish a collateral
repair.

## Numerical / structural integrity

All frozen structural checks pass.

- serialized state: exactly **152,072 bytes**;
- operator coordinate dimension: **136**;
- Q shape: **136x136**;
- rank: fixed uint64;
- retrieval count: **0**;
- Gram-Schmidt residual threshold: **1e-8**;
- exactly one re-orthogonalization pass;
- maximum formal active-basis Gram error:
  **1.55e-15**;
- Frobenius-isometric symmetric vectorization check passes;
- no object IDs or evaluator labels enter eligibility;
- nuisance / dormant handle separation passes;
- completed (+1,-1) microepisode integrity passes.

## Why the same-world comparator matters

The original EI-005 formal run reported a 12.01pp untouched-newer drop.

On EI-007's independently frozen formal worlds, the same unchanged EI-005
mechanism shows only a 6.64pp drop.

This demonstrates substantial benchmark-sample variation in the raw collateral
metric.

Therefore an apparent statement such as:

> "EI-007 gets 7.13pp, below the old 10pp threshold, so it repairs EI-005"

would be invalid.

The preregistered paired comparator correctly blocks that conclusion.

## Scientific interpretation

EI-007 provides positive controlled evidence for a narrower claim:

> directly written operator eligibility is a viable identity-free shared
> consolidation mechanism that preserves strong formation, long completed-work
> robustness, two-disposition coexistence, and absolute selective revision.

But EI-007 does **not** establish the intended causal repair:

> restricting the update geometry from the feature-subspace sandwich to the
> exact operator-write span does not reliably reduce collateral degradation
> relative to unchanged EI-005 on same-world paired evaluation.

The exploratory geometry fact remains true:

- independent feature-subspace overlap is about 0.50;
- independent direct operator-write overlap is about 0.21.

But lower geometric overlap alone does not imply lower behavioral collateral.

## State-efficiency interpretation

The negative causal result is especially important because EI-007 pays a large
state cost:

- EI-005: 6,144 bytes;
- EI-007: 152,072 bytes.

A ~24.75x state expansion is not justified as a repair when the paired primary
benefit is not established.

## Next research question

The remaining problem is no longer simply:

> make the eligibility subspace narrower.

Instead:

> which measurable property of overlapping dispositions predicts actual
> selective-revision interference, and can the update law respond to that
> property without semantic identity routing?

Useful next diagnostics should explain **per-world collateral variation** before
adding another candidate mechanism.

In particular, test whether collateral is predicted by:

- feature-subspace overlap;
- operator-write overlap;
- overlap between current write span and existing slow-state energy;
- alignment of revision residual with untouched-disposition margins;
- fast-state residue at revision time.

Do not freeze another repair until one of these quantities explains the paired
failure structure.

FOUNDATION §38 remains **OPEN / exploratory**.
