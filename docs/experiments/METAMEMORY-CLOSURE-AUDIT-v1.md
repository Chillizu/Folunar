# Metamemory Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after MM-001**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §31 and §12.

## Foundation requirement map

| Requirement | MM-001 evidence | Audit |
|---|---|---|
| distinguish UNKNOWN | M1 UNKNOWN recall 90.6% | **Covered with measurable false-familiarity error** |
| distinguish FORGOTTEN | M1 FORGOTTEN recall 100% | **Covered** |
| distinguish KNOWN | M1 KNOWN recall 100% | **Covered** |
| distinguish CONFLICTED | M1 CONFLICTED recall 100% | **Covered in simple opposite-rule case** |
| distinguish UNCERTAIN | M1 UNCERTAIN recall 100% | **Covered in fixed low-reliability case** |
| forgotten vs never-known discrimination | familiarity AUROC 0.956 | **Covered** |
| Brier / calibration | Brier 0.016 | **Covered** |
| ECE | 0.100 | **Covered** |
| selective risk | 0% at 20% coverage | **Covered** |
| forgotten -> search, not hallucinate | SEARCH_HISTORY 100%, ANSWER 0% | **Covered** |
| useful recovery after search | post-search recovery 100% | **Covered** |

## Mechanism boundary

M1 adds only a 512-byte logical familiarity sketch:

- 1024 saturating 4-bit counters;
- three deterministic hash locations per key;
- no exact key table;
- no episode IDs;
- no rule contents;
- no action contents;
- no alias paths.

Normal recall remains capped at eight retrieved events.

Exact exhaustive history search is not available until after the candidate
chooses `SEARCH_HISTORY`.

This prevents the metamemory classification from collapsing into a hidden exact
membership lookup.

## What the error pattern tells us

M1 is not perfect.

UNKNOWN recall is 90.6% because sketch collisions sometimes produce false
familiarity.

That is an expected bounded-memory failure mode, not evaluator noise.

It demonstrates that the mechanism trades a small false-familiarity rate for
the ability to distinguish FORGOTTEN from UNKNOWN.

The resulting five-way overall accuracy remains 98.1%, while FORGOTTEN
detection and search behavior remain perfect under the frozen benchmark.

## Closure interpretation

The current evidence supports closing **FOUNDATION §31 for the controlled
mechanism track**.

"Closed" here means the project has a falsifiable mechanism-level demonstration
that a system can:

- detect current recall success/failure;
- distinguish unfamiliar failure from familiar failure without exact history
  lookup;
- represent simple conflict and low reliability as non-answer states;
- emit calibrated safe-answer confidence;
- select search rather than direct answer when forgotten;
- recover useful information after that search.

It does not mean human-like metacognition is solved.

## Open questions

Still open:

- learned rather than hand-fixed confidence;
- adaptive familiarity capacity;
- richer source reliability;
- multi-source conflict;
- metamemory under nonstationary ecological workloads;
- whether false familiarity itself becomes learnable;
- whether memory failure pressure can cause externalization without prompting.

Those are follow-on questions, not blockers for the current §31
mechanism-track claim.

## Gate-order consequence

The controlled mechanism-track sequence now has:

- **Memory §29: CLOSED**
- **Plasticity §30: CLOSED**
- **Metamemory §31: CLOSED**
- **Externalization §32: NEXT**

The next experiment should test whether a persistent external artifact is
created or maintained because the system detects internal memory limitations,
not because it receives a direct instruction to "write a note".

## Decision

**Metamemory Gate §31: CLOSED for the controlled mechanism track.**

The project may now preregister Gate 4 Externalization, but not skip beyond it.
