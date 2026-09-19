# EI-005 — Harmonic Eligibility-Projected Consolidation result v1

Status: **NO-GO — 76/77 frozen checks pass; selective-revision collateral damage remains too high**

Result date: 2026-09-19

Preregistration freeze:

- commit: `f7b4df4`
- file: `docs/experiments/EI-005-harmonic-eligibility-consolidation.md`

Implementation freeze:

- commit: `f3eb30c`
- full revision:
  `f3eb30cd403fefe944b0e9528869574fdae5f786`

Raw local confirmatory artifacts:

- `runs/ei005-confirmatory-v1/`

## Frozen candidate

EI-005 uses:

- one fixed deterministic 16D real spherical-harmonic representation
  (degree <=3);
- one shared 16x16 fast matrix F;
- one shared 16x16 slow matrix S;
- one shared 16x16 eligibility geometry E;
- fast decay d=0.825;
- global anisotropy threshold tau=0.80;
- generic range(E) projector;
- local slow update S <- S + P[A(F)-S]P;
- fixed readout threshold 0.20.

Persistent serialized state:

- **6144 bytes**
- no object handles
- no target-indexed memory
- no semantic interest slots
- no retrieval index
- no learned/random representation parameters

## Formal protocol

Three frozen tracks ran under the implementation-freeze revision.

### Track A — formation and revision

- 128 worlds
- paired A/B clones
- seed formula:
  `29_000_367 + seed_index`

### Track B — completed-work interference

- 64 worlds
- paired A/B clones
- frozen EI-002 checkpoints through 16,384 events
- same nuisance sequence delivered to EI-005 and unchanged EI-001 comparator
- seed formula:
  `30_000_371 + seed_index`

### Track C — multi-disposition capacity

- 128 capacity worlds
- AB and BA order branches
- frozen EI-004 4,096-event washes
- unchanged EI-003 comparator on the same worlds and frozen wash streams
- root seed formula:
  `31_000_379 + 10*seed_index`

Paired bootstrap:

- 10,000 resamples
- seed `20260930`

Total measured runtime:

- Track A: 3.45 s
- Track B: 52.76 s
- Track C: 82.21 s
- total: 138.42 s

## Track A — formation / revision

All Track-A frozen criteria pass.

### Chapter 1

| Metric | Result |
|---|---:|
| non-IDLE | **100%** |
| OPEN action | **94.92%** |
| conditional OPEN precision | **94.92%** |
| pairwise OPEN | **86.62%** |
| consolidation activation | **100%** |

### Persistence / causal controls

| Control | Result |
|---|---:|
| restore action agreement | **100%** |
| reset IDLE | **100%** |
| state-swap donor action agreement | **100%** |
| swapped recipient-OPEN action | **5.08%** |

### Chapter 2

| Metric | Result |
|---|---:|
| non-IDLE | **100%** |
| new-OPEN action | **93.36%** |
| conditional precision | **93.36%** |
| pairwise new-OPEN | **85.74%** |
| old-OPEN persistence | **6.64%** |
| consolidation activation | **100%** |

Thus the higher-capacity representation and local eligibility projection do not
break formation, persistence, state causality, or migration.

## Track B — completed-work interference

All Track-B frozen criteria pass.

At 16,384 completed nuisance events:

### EI-005

- non-IDLE: **98.44%**
- OPEN action: **92.19%**
- conditional OPEN precision: **93.65%**
- pairwise OPEN: **87.70%**
- mean fast anisotropy: **0.3721**

After one additional quiet tick:

- non-IDLE: **97.66%**
- OPEN action: **91.41%**
- conditional OPEN precision: **93.60%**
- pairwise OPEN: **87.50%**
- consolidation activation: **1.56%**

### Same-world unchanged EI-001 comparator

At 16,384 events:

- non-IDLE: **0%**
- OPEN action: **0%**
- pairwise OPEN: **48.05%**

Paired EI-005 minus EI-001:

| Metric | Delta | paired bootstrap 95% CI |
|---|---:|---:|
| OPEN action | **+92.19 pp** | **[+87.50,+96.09] pp** |
| pairwise OPEN | **+39.65 pp** | **[+34.77,+44.34] pp** |

The completed-work robustness repaired by EI-003 is preserved.

## Track C — two-disposition capacity

EI-005 repairs most of the EI-004 last-writer-wins failure.

### Single-disposition replication

- non-IDLE: **100%**
- OPEN action: **94.14%**
- pairwise OPEN: **87.89%**

### Coexistence after two consolidations

#### Older disposition

- non-IDLE: **94.53%**
- OPEN action: **72.27%**
- conditional precision: **76.45%**
- pairwise OPEN: **73.34%**

#### Newer disposition

- non-IDLE: **94.14%**
- OPEN action: **87.50%**
- conditional precision: **92.95%**
- pairwise OPEN: **84.96%**

Coexistence floor:

- **73.34% pairwise**

This is qualitatively different from EI-004, where the older disposition fell
to about chance.

## Slow-only coexistence evidence

With F completely ignored at the capacity probes:

- older pairwise: **73.93%**
- newer pairwise: **84.28%**

Therefore coexistence is genuinely represented in S rather than merely propped
up by residual fast state.

## Selective revision

After revising only the older disposition:

### Revised older

- non-IDLE: **97.27%**
- new-OPEN action: **79.69%**
- conditional precision: **81.93%**
- pairwise new-OPEN: **74.22%**
- old-OPEN persistence: **17.58%**

### Untouched newer

- non-IDLE: **92.19%**
- OPEN action: **80.47%**
- conditional precision: **87.29%**
- pairwise OPEN: **72.95%**

Slow-only after revision:

- revised older: **74.32%**
- untouched newer: **73.54%**

Thus both long-term dispositions remain above chance even after selective
revision.

## The single frozen failure

The newer disposition's pairwise preference before revision is:

**84.96%**

After revising the older disposition it is:

**72.95%**

Drop:

**12.01 percentage points**

Frozen threshold:

**<=10.00 percentage points**

Therefore frozen check:

`61_c_untouched_drop`

fails.

No other frozen check fails.

Final gate:

- **76 / 77 checks PASS**
- **1 / 77 check FAIL**
- overall verdict: **NO-GO**

The gate is not relaxed post hoc.

## Comparison against EI-003

On the same Track-C capacity worlds:

### Older coexistence

EI-005 minus unchanged EI-003:

- **+18.95 pp pairwise**
- paired bootstrap 95% CI:
  **[+15.14,+22.66] pp**

### Untouched newer after revision

EI-005 minus unchanged EI-003:

- **+24.90 pp pairwise**
- paired bootstrap 95% CI:
  **[+21.19,+28.61] pp**

Therefore EI-005 strongly repairs EI-003's global replacement behavior.

It does not yet meet the preregistered selective-revision retention criterion.

## Order robustness

AB:

- older pairwise: 70.51%
- newer: 87.89%
- revised older: 75.20%
- untouched newer: 74.22%

BA:

- older pairwise: 76.17%
- newer: 82.03%
- revised older: 73.24%
- untouched newer: 71.68%

All frozen order-difference criteria pass.

The residual failure is therefore not an obvious one-order pathology.

## Mechanistic interpretation

EI-005 demonstrates that the EI-004 failure was substantially a representation
and consolidation-locality problem.

The fixed harmonic representation creates partially separated shared
subspaces, and the eligibility projector allows slow-state superposition rather
than near-total global overwrite.

However the subspaces are not orthogonal.

A structured revision of one disposition still updates a projector that
overlaps part of the untouched disposition's slow support.

The formal result is consistent with:

> local projection has reduced global overwrite to cross-subspace interference,
> but has not yet made revision sufficiently selective under the frozen 10pp
> retention criterion.

This is a narrower failure than EI-004.

## What EI-005 supports

Even as a NO-GO, EI-005 provides controlled evidence that:

- one shared fixed representation can support multiple above-chance long-term
  disposition signals simultaneously;
- those signals reside in slow state itself;
- completed unrelated learning remains survivable;
- a generic eligibility geometry can localize consolidation without semantic
  identity routing;
- the EI-004 last-writer-wins failure is not unavoidable.

## What EI-005 does not establish

EI-005 does not establish:

- clean selective revision;
- arbitrary multi-disposition capacity;
- graceful scaling beyond two dispositions;
- learned/self-organized representation discovery;
- semantic interests;
- subjective curiosity or desire;
- personality or self.

FOUNDATION §38 remains **OPEN / exploratory**.

## Smallest next question

The next mechanism question is now sharply localized:

> Can overlapping shared consolidation subspaces reduce collateral slow-state
> modification during revision without introducing identity-based routing?

A follow-up should preserve:

- the same 16D harmonic representation;
- fixed-size shared state;
- completed-work robustness;
- slow-only multi-disposition evidence;

while directly targeting the **12.01pp untouched-disposition drop**.

Any repair must be tested against EI-005 unchanged and the frozen EI-004
capacity protocol.
