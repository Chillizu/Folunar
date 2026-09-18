# PG-006 — Plasticity Closure Gate v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §30 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `7117388`
- Frozen implementation: `419c4eb`
- Confirmatory code revision recorded by manifest:
  `419c4eb78c12df6f27814b999ad6b772cebf51fd`
- Generator: `pg006-bilinear-transfer-v1`
- Raw local run: `runs/pg006-confirmatory-v1/`
- Worlds: 128
- E1 probes per context per world: 16
- S3 adaptation experiences: 5 A + 5 B
- Held-out context C adaptation experiences: 0
- S3 state: one 2×2 matrix / four floats / 40 bytes
- Runtime: 0.360 s

## What changed from PG-005

Nothing in the S3 update law changed.

PG-006 imports the frozen PG-005 `ErrorGatedProjectedFastMatrix` directly with:

- `d = 0.5`;
- the same four-float Φ;
- the same error-gated projected-decay rule;
- no replay;
- no episodic retrieval;
- no learned gate;
- no per-context slot.

PG-006 changes only the **test**.

## Transfer world

Each world samples one hidden orthogonal matrix `M*` and defines the action by:

`sign(cᵀ M* x)`

Training exposes only:

- A: `[1,0]`
- B: `[0,1]`

The held-out transfer context is:

- C: `[1/√2,1/√2]`

C receives no labeled experience before evaluation.

E0 and E1 also use disjoint 16-direction feature grids:

- E0: integer grid positions;
- E1: half-step interleaved positions.

Context/action/surface tokens and sample IDs are regenerated in an independent E1
namespace.

## Primary results

| Condition | E1 A | E1 B | held-out E1 C |
|---|---:|---:|---:|
| Z0 zero state | 47.8% | 51.1% | 50.0% |
| K0 exact-context cache | 89.3% | 88.6% | 50.0% |
| **S3 shared state** | **88.4%** | **87.7%** | **87.2%** |
| restored S3 | **88.4%** | **87.7%** | **87.2%** |

For held-out C:

- S3 − Z0: **+37.26pp**
- world-level paired-bootstrap 95% CI: **[+34.28,+40.14]pp**
- S3 − K0: **+37.26pp**
- world-level paired-bootstrap 95% CI: **[+34.28,+40.14]pp**

K0 and Z0 are identical on C by construction because K0 has no C slot and must
fall back to the same visible-surface deterministic policy.

## Frozen checks

- [x] S3 E1 A >= 0.75: **0.884**
- [x] S3 E1 B >= 0.75: **0.877**
- [x] S3 held-out E1 C >= 0.70: **0.872**
- [x] S3 − Z0 C >= +0.15: **+0.373**
- [x] paired-bootstrap lower bound for S3 − Z0 C > 0: **+0.343**
- [x] S3 − K0 C >= +0.15: **+0.373**
- [x] paired-bootstrap lower bound for S3 − K0 C > 0: **+0.343**
- [x] original/restored S3 action agreement = 1.00:
  **6144 / 6144 actions**
- [x] restored C success delta = 0
- [x] restored payload byte-identical in all worlds
- [x] explicit S3 episodic retrieval count = 0
- [x] all adaptation IDs outside active context before E1 evaluation
- [x] exact E0/E1 feature overlap = 0
- [x] exact E0/E1 surface overlap = 0
- [x] C adaptation count = 0
- [x] S3 state remains fixed at 40 bytes
- [x] capability-boundary review

**PG-006 v1 frozen primary verdict: PASS.**

## Session restore

The frozen S3 payload is:

`!4dQ`

which is exactly four doubles plus the inherited update counter, 40 bytes total.

For every world:

1. S3 was serialized after E0 adaptation;
2. a fresh S3 Python object was constructed;
3. only the serialized weights/update count were restored;
4. the restored payload was required to be byte-identical;
5. original and restored objects independently acted on all 48 E1 probes.

Result:

- payload identity: **128 / 128 worlds**
- action agreement: **6144 / 6144 = 100%**
- original/restored C success difference: **0pp**

This is direct final-candidate session continuity evidence. It is not a claim
about identity or personhood continuity.

## Environment / cache disproof

PG-006 adds three forms of separation beyond PG-005:

1. **Held-out task/context:** C is never adapted.
2. **Feature environment swap:** E1's interleaved feature grid has zero exact
   overlap with E0 adaptation features.
3. **Surface environment swap:** E1 regenerates context/action/surface/sample
   identities independently.

The K0 reference is deliberately stronger than a raw episode table in one
respect: it may learn compact A and B dispositions. But because it stores them
as exact context slots, it cannot synthesize a disposition for unseen C.

K0 reaches 89.3% / 88.6% on swapped A/B but remains at 50.0% on C. S3 reaches
87.2% on C with the same 40-byte shared matrix used for A/B.

That is direct evidence against the explanation that S3 is merely an
in-distribution exact-context cache.

## Error gate diagnostic

Across 128 worlds:

- total S3 updates: 1280
- error-gate triggers: 320
- trigger fraction: **25.0%**

This remains a diagnostic only. PG-006 was not designed to optimize or validate
the trigger fraction itself.

## FOUNDATION §30 closure

The closure audit before PG-006 identified three missing items:

- final-S3 session restore;
- cross-task / held-out-context transfer;
- explicit environment swap.

PG-006 supplies all three under frozen criteria.

Together with PG-001 through PG-005, the mechanism-track evidence now covers:

- <=5-example behavioral adaptation;
- no offline retraining;
- low shared-state old-task regression;
- fresh-surface transfer;
- final-state session restore;
- counterfactual re-adaptation;
- genuine shared-state interference;
- held-out context transfer;
- explicit environment swap;
- zero episode retrieval at primary fast-state decisions;
- causal/reset evidence that behavior depends on φ.

Therefore the current evidence supports marking the
**FOUNDATION §30 Plasticity Gate CLOSED for this controlled mechanism track**.

## Important limitation of the transfer result

PG-006 is intentionally structured.

C is not an arbitrary unrelated task. A, B, and C are generated from one shared
bilinear relation, and C is a known geometric interpolation of the A/B context
basis.

So 87.2% C accuracy supports **structured relational transfer**, not arbitrary
OOD generalization.

The hidden matrices are orthogonal and the world is two-dimensional. This makes
the causal interpretation clean but leaves scale and representational richness
open.

## Research-order audit

A Plasticity PASS does **not** by itself authorize jumping to Metamemory.

`FOUNDATION.md` §29 recommends that the Memory Gate demonstrate useful
100k-step memory significantly beyond long-context / vector-retrieval baselines.

MG-001 v1 established the lifetime-memory harness and a persistent retrieval
baseline, but its B2 condition **is itself** deterministic episodic/vector-like
retrieval and the target is an effectively unique nearest neighbor.

The committed MG-001 hardening addendum already records that the stronger
Foundation-level Memory question remains open.

Therefore:

- **Plasticity Gate §30: CLOSED for mechanism track**
- **Memory Gate §29: baseline substrate PASS; stronger closure OPEN**
- **Metamemory Gate §31: BLOCKED until Memory closure is resolved**

## Research decision

The next main-line experiment should return to Memory and freeze an
**MG-002 interference / ambiguity hardening gate**.

It should make retrieval genuinely competitive with:

- many near-neighbor distractors;
- conflicting / stale versions;
- delayed relevance;
- fixed active context;
- 100k-step lifetime;
- a strong top-k/vector retrieval baseline.

The next memory mechanism should be justified only if a preregistered benchmark
can separate it from that baseline.

Do not change the PG-005/PG-006 S3 mechanism merely because Plasticity is now
closed.
