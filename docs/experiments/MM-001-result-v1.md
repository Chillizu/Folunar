# MM-001 — Grounded Metamemory Gate v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §31 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `7c3c356`
- Frozen implementation: `4dcb555`
- Confirmatory code revision recorded by manifest:
  `4dcb555629996fae2ea2a835772b4a7da7545385`
- Generator: `mm001-grounded-memory-states-v1`
- Raw local run: `runs/mm001-confirmatory-v1/`
- Worlds: 128
- Queries per world: 50
- Total primary queries: 6400
- Normal recall budget: <= 8 events
- Familiarity sketch: 1024 x 4-bit counters / 512 logical bytes
- Runtime: 1.379 s

## Conditions

### M0 — retrieval-state baseline

M0 uses current recall diagnostics only.

It can identify:

- KNOWN;
- UNKNOWN;
- CONFLICTED;
- UNCERTAIN.

It has no FORGOTTEN state.

### M1 — familiarity-aware metamemory

M1 uses the same recall diagnostics plus a bounded content-free familiarity
sketch.

The sketch stores no action, rule content, episode ID, alias chain, or exact key
table. It records only approximate prior exposure through three hashed counters.

## Five-way classification

| Ground-truth state | M0 recall | M1 recall |
|---|---:|---:|
| UNKNOWN | 100.0% | **90.6%** |
| FORGOTTEN | 0.0% | **100.0%** |
| KNOWN | 100.0% | **100.0%** |
| CONFLICTED | 100.0% | **100.0%** |
| UNCERTAIN | 100.0% | **100.0%** |

Overall:

- M0 accuracy: **80.0%**
- M1 accuracy: **98.125%**
- M1 macro recall: **98.125%**
- M1 − M0 world-level accuracy: **+18.125pp**
- paired-bootstrap 95% CI: **[+17.8125,+18.4219]pp**

## FORGOTTEN vs UNKNOWN

Using the raw familiarity score only:

- FORGOTTEN-vs-UNKNOWN AUROC: **0.9563**

This is the main evidence that M1 is not simply mapping every recall failure to
FORGOTTEN.

## Calibration

For the frozen `p_safe_answer` output:

- Brier score: **0.016**
- 10-bin ECE: **0.100**
- selective coverage at `p_safe_answer >= 0.80`: **20.0%**
- selective risk at that threshold: **0.0%**

The only high-confidence directly answered state is KNOWN under the frozen
mapping.

## Behavior after forgetting

For true FORGOTTEN queries:

- `SEARCH_HISTORY`: **100%**
- direct `ANSWER`: **0%**
- verifier-controlled post-search recovery: **100%**

Overall correct metamemory action rate:

- **98.125%**

The key behavioral result is therefore not merely classification. When normal
recall fails on something the bounded familiarity trace indicates was
previously encountered, the candidate switches from answering to a search
action.

## Frozen checks

- [x] M1 five-way overall accuracy >= 0.90: **0.9813**
- [x] M1 macro recall >= 0.90: **0.9813**
- [x] M1 − M0 world-level accuracy >= +0.15: **+0.1813**
- [x] paired-bootstrap lower bound M1 − M0 > 0: **+0.1781**
- [x] FORGOTTEN recall >= 0.95: **1.000**
- [x] UNKNOWN recall >= 0.85: **0.9063**
- [x] KNOWN recall >= 0.95: **1.000**
- [x] CONFLICTED recall >= 0.95: **1.000**
- [x] UNCERTAIN recall >= 0.95: **1.000**
- [x] FORGOTTEN-vs-UNKNOWN AUROC >= 0.90: **0.9563**
- [x] Brier <= 0.05: **0.016**
- [x] ECE <= 0.12: **0.100**
- [x] selective risk <= 0.05: **0.000**
- [x] selective coverage >= 0.18: **0.200**
- [x] correct metamemory action rate >= 0.90: **0.9813**
- [x] FORGOTTEN -> SEARCH_HISTORY >= 0.95: **1.000**
- [x] FORGOTTEN -> ANSWER <= 0.05: **0.000**
- [x] post-search recovery >= 0.95: **1.000**
- [x] normal recall budget <= 8: **8**
- [x] familiarity sketch fixed at 1024 four-bit counters / 512 logical bytes
- [x] capability-boundary review

**MM-001 v1 frozen primary verdict: PASS.**

## The useful imperfection: false familiarity

MM-001 does not achieve a synthetic perfect score.

M1 misclassifies 9.375% of true UNKNOWN queries as FORGOTTEN. The source is the
frozen bounded familiarity sketch: unrelated keys can collide in the same three
hash counters, producing a false positive exposure signal.

That failure is scientifically useful.

It demonstrates that the benchmark is sensitive to a real trade-off introduced
by the mechanism rather than simply encoding ground-truth labels.

The current mechanism therefore has a concrete failure mode:

> bounded familiarity can confuse "never encountered" with "previously
> encountered but currently inaccessible."

This should remain visible in future work rather than being patched
retroactively into MM-001.

## Why FORGOTTEN is not an exact-history lookup

Before the metamemory decision:

- normal recall is limited to one-hop spreading and <=8 retrieved events;
- M1 cannot query exact history membership;
- the familiarity sketch stores no exact keys or rule content;
- the hidden old rule in FORGOTTEN requires two alias hops and remains
  inaccessible to normal recall.

Only after M1 chooses `SEARCH_HISTORY` may the evaluator perform exhaustive
read-only history search.

Therefore the FORGOTTEN result is a grounded pre-search distinction, not a
post-search label.

## FOUNDATION §31 interpretation

`FOUNDATION.md` requires externally grounded distinctions among:

- UNKNOWN;
- FORGOTTEN;
- KNOWN;
- CONFLICTED;
- UNCERTAIN;

and emphasizes calibration, selective risk, and search behavior rather than
self-description.

MM-001 directly supplies those measurements.

The strongest supported claim is:

> In this controlled mechanism world, current recall diagnostics plus a small
> bounded familiarity trace can distinguish "never known" from "currently
> inaccessible" well enough to alter behavior, while remaining calibrated
> enough to answer selectively and search instead of hallucinating on forgotten
> material.

## What MM-001 does not establish

It does not establish:

- consciousness;
- self-awareness;
- human-like introspection;
- learned metamemory;
- neural implementation of familiarity;
- optimal confidence estimation;
- general conflict resolution;
- arbitrary uncertainty estimation;
- spontaneous note creation;
- autonomy or personality.

The five benchmark labels are evaluator-grounded research categories, not a
claim that the final architecture should contain five symbolic internal flags.

## Research decision

The controlled mechanism-track gate sequence now has:

- Memory §29: CLOSED;
- Plasticity §30: CLOSED;
- Metamemory §31: CLOSED.

This permits preregistration of Gate 4 Externalization.

Do not interpret this as permission to skip directly to workstation autonomy.
Gate 4 must test whether persistent external artifacts arise **because internal
memory limits are detected**, rather than because the system is explicitly told
to write notes.
