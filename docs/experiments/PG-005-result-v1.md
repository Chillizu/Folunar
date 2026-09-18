# PG-005 — Error-Gated Projected Plasticity v1 result

Status: **PRIMARY CONFIRMATORY PASS**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `fbcea58`
- Frozen implementation: `f36258c`
- Confirmatory code revision recorded by manifest:
  `f36258c744a7e824c4fff325797814bdadeb4884`
- Generator family: `pg003-shared-linear-v1`
- Raw local run: `runs/pg005-confirmatory-v1/`
- Worlds: 128
- Shared state: one 2×2 matrix / four floats / 40 bytes
- New world seeds: `6_000_013 + seed_index`
- Runtime: 0.255 s

## Candidates

S2 unconditional context-projected decay:

`Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`

on every labeled experience.

S3 error-gated projected decay:

- if the pre-update prediction is wrong:
  `Φ ← Φ - 0.5(c cᵀ)Φ + y c xᵀ`
- if the pre-update prediction is correct:
  `Φ ← Φ + y c xᵀ`

Both candidates use the same four-float state, same `d = 0.5`, same
experience stream, no episodic retrieval, and no B replay after A flips.

## Primary results

| Endpoint | S2 projected decay | S3 error-gated projected |
|---|---:|---:|
| Initial A | 83.6% | **84.4%** |
| Initial B | 80.5% | **85.9%** |
| A immediately after flip | 14.1% | 13.3% |
| Revised A after 5 contradictions | 88.3% | **89.8%** |
| Still-valid B after A revision | 68.0% | **78.9%** |
| Joint A' AND B success | 59.4% | **71.9%** |

S3 versus S2:

- A' revision delta: **+1.6pp**
- B retention delta: **+10.9pp**
- joint-success delta: **+12.5pp**
- paired-bootstrap 95% CI for joint delta: **[+6.25pp, +19.53pp]**

S3 B regression:

- initial B: 85.9%
- post-revision B: 78.9%
- regression: **7.0pp**

## Frozen checks

- [x] S3 initial A >= 0.75: **0.844**
- [x] S3 initial B >= 0.75: **0.859**
- [x] S3 post-revision A' >= 0.75: **0.898**
- [x] S3 post-revision B >= 0.75: **0.789**
- [x] S3 B regression <= 0.10: **0.070**
- [x] min(A', B) >= 0.75: **0.789**
- [x] S3 joint success >= 0.60: **0.719**
- [x] S3 joint improvement over S2 >= +0.05: **+0.125**
- [x] paired-bootstrap lower bound for joint improvement > 0: **+0.0625**
- [x] explicit episodic retrieval count = 0
- [x] active-context leakage checks
- [x] exact adaptation/evaluation surface overlap = 0
- [x] S2/S3 fixed identical serialized state size: **40 bytes**
- [x] error gate nondegenerate: **665 / 1920 updates**
- [x] capability-boundary review

**PG-005 v1 frozen primary verdict: PASS.**

## Revision / retention curve

After contradictory A' experiences:

| Experiences | S2 A' | S2 B | S2 joint | S3 A' | S3 B | S3 joint |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51.6% | 78.1% | 39.8% | 35.2% | **82.8%** | 28.1% |
| 2 | 78.9% | 75.8% | 57.8% | 54.7% | **86.7%** | 46.9% |
| 3 | 79.7% | 75.8% | 60.9% | 67.2% | **82.8%** | 57.8% |
| 5 | **85.9%** | 67.2% | 55.5% | 85.2% | **79.7%** | **67.2%** |

The fresh primary probes after the final flush are A'=89.8%, B=78.9%, joint
71.9%. Checkpoint probes and fresh primary probes differ by design.

## Error-gate behavior

Across all 128 worlds:

- initial-learning triggers: 356 / 1280 = **27.8%**
- contradictory-A' triggers: 309 / 640 = **48.3%**
- total triggers: 665 / 1920 = **34.6%**

The gate is therefore neither permanently on nor permanently off. It is
substantially more active after A's hidden rule changes, while most
already-compatible initial experiences do not make the addressed state
component labile.

This is a mechanism diagnostic, not evidence that the trigger is an optimal
model of biological surprise or uncertainty.

## Interpretation

PG-005 clears the shared-state revision/retention blocker exposed by PG-003 and
narrowly missed by PG-004.

Compared with unconditional projected decay, S3:

- preserves essentially the same eventual A' revision;
- improves still-valid B retention by +10.9pp;
- reduces B regression to 7.0pp, below the frozen 10pp tolerance;
- improves joint success by +12.5pp with a positive paired confidence interval;
- does so without adding persistent state, replay, or episodic retrieval.

The learning curve also shows the trade-off clearly. S3 changes its disposition
more slowly during the first few contradictory examples, but by the fifth
example it has nearly caught S2 on A' while retaining substantially more of B.

The supported causal claim is therefore:

> **making an already localized plastic component labile only on actual
> pre-update prediction error improves revision without requiring global
> forgetting.**

## Raptor interpretation

The progression PG-003 → PG-004 → PG-005 now has a compact causal story:

1. global recency decay revises quickly but catastrophically interferes;
2. projected decay localizes interference but remains too labile;
3. error-gated projected decay restricts lability in both **where** and
   **when**, crossing the frozen revision/retention gate with the same
   four-float state.

This supports changing a fundamental update dynamic before adding replay,
memory managers, context-indexed experts, or learned meta-controllers.

## What PG-005 does not establish

It does not establish:

- a complete catastrophic-forgetting solution;
- robustness to many contexts or long task sequences;
- foundation-model-scale continual learning;
- learned `Uθ`;
- replay or consolidation;
- optimal context geometry;
- optimal error/surprise signals;
- neural implementation of the four-float mechanism;
- metamemory;
- autonomy, personality, or selfhood.

The current world contains only two controlled contexts and five contradictory
experiences. Those bounds matter.

## Research decision

PG-005 v1 passes its frozen primary gate.

Do **not** immediately enlarge the mechanism. The next step should be a
**Plasticity Gate closure audit** against FOUNDATION §30, combining the evidence
already obtained across PG-001 through PG-005:

- few-shot behavioral change;
- fresh-surface transfer;
- fast-state causal reset;
- session persistence/restore;
- no episodic-retrieval explanation;
- counterfactual revision;
- genuine shared-state retention under interference.

Any remaining §30 requirement should be turned into the smallest missing
ablation or stress test. Only after that audit should the project decide
whether the mechanism track is mature enough to enter Metamemory.
