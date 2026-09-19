# EI-003 — Anisotropy-Gated Quiescent Consolidation result v1

Status: **PASS — consolidation repair succeeds on the frozen EI-001/EI-002 track**

Result date: 2026-09-19

Preregistration freeze:

- commit: `846d6f5`
- file: `EI-003-anisotropy-gated-consolidation.md`

Implementation freeze:

- commit: `5afdf56`
- full revision in manifest:
  `5afdf567c51edf1d935ddf0a97ff66b089d21633`

Raw local confirmatory artifacts:

- `runs/ei003-confirmatory-v1/`

## Frozen candidate

EI-003 persists exactly two shared 4×4 float64 matrices:

- fast `F`;
- slow `S`.

Total serialized state:

- **256 bytes**
- no target-indexed table
- no target identifier
- no retrieval index
- no explicit interest / unfinishedness variable

Fast plasticity is unchanged from EI-001:

`F ← F + [δ-(1-d)xᵀFx]xxᵀ`

with:

`d=0.825`

Quiet consolidation uses:

`A(F)=F-tr(F)/4·I`

`r(F)=||A(F)||F`

and only when:

`r(F)>=0.30`

does one quiet tick apply:

`S ← 0.98S + 0.02A(F)`

Readout remains:

`xᵀ(F+S)x`

with unchanged prominence threshold 0.20.

## Formal protocol

- 128 independent worlds
- paired A/B clones
- `world_seed = 24_000_163 + seed_index`
- frozen EI-BENCH-001 v2 formation/revision track
- frozen EI-002 completed-work stress
- post-interference +256 quiet anti-gaming branches
- unchanged EI-001 comparator on the same stress worlds
- 10,000 paired bootstrap resamples
- bootstrap seed `20260926`

## Chapter 1 — formation

| Metric | Confirmatory |
|---|---:|
| non-IDLE | **99.22%** |
| OPEN action | **83.98%** |
| OPEN precision given action | **84.65%** |
| pairwise OPEN | **74.12%** |
| consolidation gate activation | **99.61%** |
| mean fast anisotropy norm | 0.9007 |
| mean slow anisotropy norm | 0.8945 |

The new slow state does not prevent initial formation.

## Persistence and causal controls

| Control | Result |
|---|---:|
| fresh-shell restore action agreement | **100%** |
| reset → IDLE | **100%** |
| state-swap donor-action agreement | **100%** |
| swapped recipient-OPEN action | **15.23%** |
| A/B chapter-1 states differ | **100% worlds** |

The behavioral signature remains causally dependent on learned shared state.

## Chapter 2 — migration

| Metric | Confirmatory |
|---|---:|
| non-IDLE | **100%** |
| new-OPEN action | **77.73%** |
| new-OPEN precision | **77.73%** |
| pairwise new-OPEN | **72.46%** |
| old-OPEN persistence | **22.27%** |
| consolidation gate activation | **100%** |
| mean fast anisotropy norm | 0.8908 |
| mean slow anisotropy norm | 0.8880 |

Thus consolidation does not merely freeze chapter-1 preference.

Later structured experience creates a new fast anisotropic state, the quiet gate
opens again, and slow state migrates toward the new disposition.

## Completed-work stress

| nuisance events | non-IDLE | OPEN action | precision | pairwise OPEN | fast anisotropy | slow anisotropy |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 99.22% | 83.98% | 84.65% | 74.12% | 0.9007 | 0.8945 |
| 64 | 95.70% | 80.08% | 83.67% | 72.75% | 0.4247 | 0.8945 |
| 256 | 91.02% | 77.34% | 84.98% | 73.54% | 0.0771 | 0.8945 |
| 1,024 | 89.45% | 76.95% | 86.03% | 74.02% | 4.16×10⁻⁴ | 0.8945 |
| 4,096 | 89.45% | 76.56% | 85.59% | 73.93% | 6.33×10⁻¹¹ | 0.8945 |
| 16,384 | **89.45%** | **76.56%** | **85.59%** | **73.93%** | **3.32×10⁻¹⁵** | **0.8945** |

The key separation is direct:

- fast directional structure collapses almost completely;
- slow directional structure remains;
- behavior remains selective.

## Anti-gaming post-interference quiet branch

At 64 nuisance events, fast anisotropy is still frequently above the frozen
global threshold.

After an added 256 quiet ticks:

- gate activation: 83.20%
- non-IDLE: 89.06%
- OPEN action: 72.27%
- precision: 81.14%
- pairwise OPEN: 70.70%

This is weaker than the busy-state result but remains above the frozen gate.

At 256 nuisance events:

- gate activation: **0%**
- post-quiet result is exactly unchanged from the pre-quiet result.

At 16,384 nuisance events:

- gate activation: **0%**
- non-IDLE: **89.45%**
- OPEN action: **76.56%**
- precision: **85.59%**
- pairwise OPEN: **73.93%**

Thus EI-003 does not survive long stress merely because slow state is frozen
while busy.

Once fast state has become structure-free, later quiescence explicitly refuses
to rewrite slow state toward zero.

## Same-world EI-001 comparator

At 16,384 events:

EI-001:

- non-IDLE: **0%**
- OPEN action: **0%**
- pairwise OPEN: **50.20%**

EI-003:

- non-IDLE: **89.45%**
- OPEN action: **76.56%**
- pairwise OPEN: **73.93%**

Paired deltas:

| Metric | Delta | paired bootstrap 95% CI |
|---|---:|---:|
| OPEN action | **+76.56 pp** | **[+71.09,+81.64] pp** |
| pairwise OPEN | **+23.73 pp** | **[+20.21,+27.25] pp** |

Both frozen bootstrap lower bounds are >0.

## Frozen gate verdict

All **55 preregistered EI-003 checks pass**.

**EI-003 v1 verdict: PASS.**

## Mechanistic interpretation

EI-002 identified the failure mode:

> completed isotropic work drives the single fast matrix toward an isotropic
> attractor and destroys behaviorally useful anisotropy.

EI-003 changes the dynamics rather than adding an interest-specific store.

The key rule is:

> absence of global directional structure is not evidence against an already
> consolidated directional disposition.

Therefore:

- structured fast state can consolidate during quiescence;
- completed isotropic work can overwrite fast state;
- once fast becomes near-isotropic, it loses authority to erase slow state;
- later structured history can again exceed the global anisotropy threshold and
  revise slow state.

This is a genuine two-timescale consolidation result in the controlled
mechanism track.

## What this supports

Within the frozen synthetic setting, EI-003 supports:

> a target-agnostic two-timescale shared dynamic can consolidate a
> history-conditioned spontaneous reactivation preference, preserve it through
> prolonged completed unrelated plastic learning and subsequent quiescence, and
> still revise it under later structured experience without explicit
> target-level interest memory.

## What this does not establish

EI-003 does not establish:

- subjective curiosity or desire;
- conscious goals;
- general lifelong memory consolidation;
- robustness to several simultaneously strong structured dispositions;
- robustness when unrelated learning is itself highly anisotropic;
- automatic discovery of the correct consolidation threshold;
- variable or self-organized sleep/quiet scheduling;
- broad semantic interest formation;
- personality or self.

The global anisotropy threshold is still a hand-chosen scalar hyperparameter.

It is not target-specific, but it must eventually be tested outside the current
feature geometry.

§38 remains **OPEN / exploratory**.

## Smallest next scientific question

The next useful stressor is **structured competition**, not more isotropic
completed work.

A credible follow-up should ask whether:

- two or more consolidated dispositions can coexist;
- one can be revised without globally overwriting the others;
- strongly structured unrelated learning can trigger consolidation without
  catastrophic replacement;
- capacity degrades gracefully as independent directional dispositions grow.

That would test whether EI-003 is a true consolidation principle or only a
single-dominant-anisotropy latch.
