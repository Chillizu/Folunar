# PG-004 — Selective Projected Plasticity Gate v1 result

Status: **PRIMARY CONFIRMATORY NO-GO; mechanism direction supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `e0651b1`
- Frozen implementation: `966d4c7`
- Confirmatory code revision recorded by manifest:
  `966d4c7d58ec297854d28258df1b8f132cbf37d1`
- Generator family: `pg003-shared-linear-v1`
- Raw local run: `runs/pg004-confirmatory-v1/`
- Worlds: 128
- Shared state: one 2×2 matrix / four floats
- New world seeds: `5_000_011 + seed_index`
- Runtime: 0.252 s

## Candidates

S1 global decay:

`Φ ← 0.5 Φ + y c xᵀ`

S2 context-projected decay:

`Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`

Both use the same state size, same experiences, no episodic retrieval, and no
B replay after A flips.

## Primary results

| Endpoint | S1 global decay | S2 projected decay |
|---|---:|---:|
| Initial A | 73.4% | **87.5%** |
| Initial B | 82.0% | **85.2%** |
| A immediately after flip | 18.8% | 12.5% |
| Revised A after 5 contradictions | **78.9%** | **78.9%** |
| Still-valid B after A revision | 53.9% | **71.9%** |
| Joint A' AND B success | 43.0% | **57.8%** |

S2 versus S1:

- A' revision delta: **0.0pp**
- B retention delta: **+18.0pp**
- joint-success delta: **+14.8pp**
- paired-bootstrap 95% CI for joint delta: **[+8.6pp, +21.1pp]**

S2 B regression:

- initial B: 85.2%
- post-revision B: 71.9%
- regression: **13.3pp**

## Frozen checks

- [x] S2 initial A >= 0.75: **0.875**
- [x] S2 initial B >= 0.75: **0.852**
- [x] S2 post-revision A' >= 0.75: **0.789**
- [ ] S2 post-revision B >= 0.75: **0.719**
- [ ] S2 B regression <= 0.10: **0.133**
- [ ] min(A', B) >= 0.75: **0.719**
- [ ] S2 joint success >= 0.60: **0.578**
- [x] S2 joint improvement over S1 >= +0.10: **+0.148**
- [x] paired-bootstrap lower bound for joint improvement > 0: **+0.086**
- [x] explicit episodic retrieval count = 0
- [x] active-context leakage checks
- [x] exact adaptation/evaluation surface overlap = 0
- [x] S1/S2 fixed identical serialized state size: **40 bytes**
- [x] capability boundary review

**PG-004 v1 frozen primary verdict: NO-GO.**

## Learning / retention curve

After contradictory A' experiences:

| Experiences | S1 A' | S1 B | S2 A' | S2 B |
|---:|---:|---:|---:|---:|
| 1 | 74.2% | 72.7% | 58.6% | **79.7%** |
| 2 | 83.6% | 60.9% | 79.7% | **72.7%** |
| 3 | 81.2% | 59.4% | 79.7% | **76.6%** |
| 5 | 85.2% | 55.5% | 84.4% | **77.3%** |

The fresh primary probes after the final flush are A'=78.9%, B=71.9%.
Checkpoint and primary probes differ by design.

## Interpretation

Projected decay clearly improves the revision/retention trade-off.

Compared with global decay, S2:

- keeps A' revision unchanged on the primary endpoint;
- improves unchanged-B retention by +18.0pp;
- improves joint success by +14.8pp with a positive paired confidence interval;
- greatly improves initial joint learning.

That is meaningful causal evidence that **where plasticity acts matters**.

However S2 still misses the preregistered retention thresholds. Non-orthogonal
context cues mean the projected A subspace still overlaps B, so selective decay
continues to damage B.

The correct conclusion is therefore:

> **context-projected plasticity is directionally right but not selective enough.**

## Raptor interpretation

PG-004 does not justify adding replay or a memory manager.

The next smallest change is to make projected decay **conditional on actual
prediction error / contradiction** instead of applying it to every labeled
experience.

A fixed error-gated projected rule would keep the same:

- four-float Φ;
- context representation;
- rank-1 experience update;
- d = 0.5;
- world and evaluation protocol.

Only the lability trigger changes.

This follows the Foundation's principle that surprise/error can be a learning
signal without being treated as intrinsic value.

## What PG-004 does not establish

It does not establish:

- a complete catastrophic-forgetting solution;
- an optimal decay coefficient;
- optimal context geometry;
- a learned update rule;
- replay/consolidation;
- foundation-model-scale continual learning;
- metamemory or higher cognitive claims.

## Research decision

Stay inside Plasticity.

The next preregistered experiment should test **error-gated projected decay**
against S2 under the same shared-state interference world.

Do not tune d after this result and do not add replay yet.
