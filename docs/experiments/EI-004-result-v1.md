# EI-004 — Structured Multi-Disposition Capacity result v1

Status: **NO-GO — unchanged EI-003 is a recency-dominant single-disposition latch**

Result date: 2026-09-19

Preregistration freeze:

- commit: 98987dc
- file: docs/experiments/EI-004-multi-disposition-capacity.md

Implementation freeze:

- commit: c327144
- full revision in manifest:
  c327144a8ee1aee2c6d5bba385e455009d6a01f6

Raw local confirmatory artifacts:

- runs/ei004-confirmatory-v1/

Candidate under test:

- unchanged EI-003 Anisotropy-Gated Quiescent Consolidation;
- fast decay d=0.825;
- slow EMA alpha=0.02;
- anisotropy threshold tau=0.30;
- prominence threshold 0.20;
- 256-byte two-matrix shared state;
- zero retrieval;
- no target-indexed persistent state.

No EI-003 parameter or update law changed.

## Formal protocol

- 128 paired capacity worlds;
- two independent EI-BENCH-001 v2 disposition environments per world;
- AB and BA order branches from fresh candidate state;
- 4,096 completed nuisance events between structured disposition phases;
- fast-isolation probes after every wash;
- selective revision of only the older disposition;
- 10,000 paired bootstrap resamples;
- bootstrap seed 20260927.

## Fast isolation succeeded

The experiment intentionally washed fast directional residue before capacity
probes.

Formal wash diagnostics:

- mean fast anisotropy after wash:
  **8.41×10^-10**
- maximum:
  **4.68×10^-7**
- fraction <=1e-5:
  **100%**

Therefore coexistence and selective-revision results cannot be explained by
residual fast-state directional carryover.

## Single-disposition replication

Before a second disposition is introduced:

| Metric | Result |
|---|---:|
| non-IDLE | **100%** |
| OPEN action | **80.86%** |
| conditional OPEN precision | **80.86%** |
| pairwise OPEN | **73.83%** |

Thus the formal worlds remain individually learnable by unchanged EI-003.

## Two-disposition coexistence

After both dispositions are structured, consolidated, and fast-washed:

### Older disposition

| Metric | Result |
|---|---:|
| non-IDLE | 71.09% |
| OPEN action | **33.20%** |
| conditional OPEN precision | **46.70%** |
| pairwise OPEN | **51.17%** |

### Newer disposition

| Metric | Result |
|---|---:|
| non-IDLE | 85.55% |
| OPEN action | **73.05%** |
| conditional OPEN precision | **85.39%** |
| pairwise OPEN | **75.29%** |

Primary capacity diagnostics:

- coexistence floor pairwise: **51.17%**
- recency asymmetry: **+24.12 pp in favor of newer**

The older disposition is effectively at chance while the newer disposition
remains strong.

## Selective revision

After revising only the older disposition, reconsolidating it, and fast-washing
again:

### Revised older disposition

| Metric | Result |
|---|---:|
| non-IDLE | 85.16% |
| new-OPEN action | **73.44%** |
| conditional new-OPEN precision | **86.24%** |
| pairwise new-OPEN | **76.95%** |
| old-OPEN persistence | **11.72%** |

### Untouched newer disposition

| Metric | Result |
|---|---:|
| non-IDLE | 70.70% |
| OPEN action | **30.08%** |
| conditional OPEN precision | **42.54%** |
| pairwise OPEN | **49.51%** |

Untouched-newer pairwise drop from the coexistence probe:

**25.78 pp**

The revised older disposition becomes strong and the previously newer
disposition collapses to chance.

This is not selective revision.

It is global replacement.

## Order symmetry

AB branch:

- older pairwise: 49.61%
- newer pairwise: 75.00%
- revised older: 75.39%
- untouched newer: 49.80%

BA branch:

- older pairwise: 52.73%
- newer pairwise: 75.59%
- revised older: 78.52%
- untouched newer: 49.22%

All frozen order-difference checks pass.

Therefore the failure is not caused by one disposition environment being
intrinsically harder than the other.

It follows the **temporal role**:

> newest consolidated structure survives; previous consolidated structure is
> replaced.

## Statistical separation from chance

World-level paired role averages:

### Older after coexistence

- mean minus chance: **+1.17 pp**
- bootstrap 95% CI:
  **[-2.15,+4.49] pp**

No reliable above-chance signal remains.

### Newer after coexistence

- mean minus chance: **+25.29 pp**
- bootstrap 95% CI:
  **[+22.36,+28.13] pp**

### Revised older

- mean minus chance: **+26.95 pp**
- bootstrap 95% CI:
  **[+24.51,+29.39] pp**

### Untouched newer after revision

- mean minus chance: **-0.49 pp**
- bootstrap 95% CI:
  **[-3.71,+2.73] pp**

The exact roles predicted by a last-writer-wins mechanism remain strong.
The displaced roles return to chance.

## Frozen gate verdict

EI-004 fails 14 preregistered checks, including:

- older coexistence action/precision/pairwise;
- coexistence floor;
- recency asymmetry;
- untouched-newer retention after selective revision;
- older and untouched-newer chance-separation criteria.

All structure, integrity, fast-isolation, single-disposition replication, order
symmetry, newer-disposition, and revised-older criteria pass.

**EI-004 v1 verdict: NO-GO.**

## Exact dynamical explanation

EI-003 slow consolidation on each quiet tick is:

S <- 0.98 S + 0.02 A(F)

During a 256-tick quiet period with approximately fixed fast anisotropy A:

S_after = r S_before + (1-r) A

where:

r = 0.98^256
  = **0.005673817693396577**

Therefore one full consolidation period retains only:

**0.567%**

of the old slow state and assigns:

**99.433%**

weight to the current structured anisotropy.

This is almost a complete global overwrite.

EI-003's success on EI-002 was real because the slow state was protected once
fast anisotropy became small.

But when a new strongly anisotropic structured history arrives, the gate opens
and the same EMA replaces the prior slow disposition almost entirely.

EI-004 therefore exposes a different failure mode from EI-002:

- EI-002: no consolidation protection -> isotropic experience erases one
  disposition.
- EI-003: anisotropy gating repairs that.
- EI-004: strong new structure globally overwrites the previously consolidated
  disposition.

## Scientific interpretation

EI-003 remains a valid positive result for:

- one disposition at a time;
- long completed-isotropic interference;
- later revision of that single disposition.

EI-004 establishes a strict boundary:

> EI-003 does not demonstrate multi-disposition capacity. Its slow EMA acts as a
> recency-dominant global latch in which strongly structured consolidation
> replaces the previous long-term disposition.

This means EI-003 must not be described as supporting multiple simultaneous
long-lived interests.

## What not to do next

Do not repair EI-004 by introducing:

- interest slots;
- per-topic slow matrices;
- a semantic interest registry;
- target-indexed routing;
- replay tagged by disposition identity.

The next candidate should still use target-agnostic shared dynamics.

Promising mechanistic directions include:

- conservation-style fast-to-slow transfer rather than global EMA replacement;
- distributed superposition with local subspace revision;
- learned low-rank basis formation without semantic slots;
- capacity-limited shared attractor geometry;
- sparse or orthogonalized generic consolidation components.

## Next research question

The immediate question is no longer whether consolidation exists.

It is:

> Can a simple shared consolidation dynamic support superposition and selective
> revision of multiple independent dispositions without explicit identity-based
> routing?

FOUNDATION §38 remains OPEN / exploratory.
