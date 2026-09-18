# Plasticity Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after PG-006**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §30, "Gate 2 — Plasticity：是否真的学会，而不是 cache".

## Why this audit exists

PG-005 passed a frozen shared-state revision/retention gate, but the broader
Foundation Plasticity Gate contained requirements that PG-005 alone did not
cover.

This audit was opened before PG-006 and identified three explicit gaps:

1. final-candidate session restore;
2. cross-task / held-out-context transfer;
3. an environment swap stronger than fresh surface tokens.

PG-006 was then frozen specifically to test those gaps without modifying the
PG-005 S3 mechanism.

## Requirement map after PG-006

| FOUNDATION §30 requirement | Evidence | Audit |
|---|---|---|
| <=5 effective experiences improve behavior | PG-001: P2 89.8% after five experiences vs P0 52.3%; PG-002/005 show five-example revision | **Covered** |
| no offline full retraining | PG-001–006 use fixed deployment-time update laws only | **Covered** |
| old-task loss is small | PG-005 shared state: B regression 7.0pp after revising A | **Covered in current mechanism world** |
| transfer across changed surface symbols | PG-001/003–005 fresh opaque surfaces; PG-006 independently regenerates E1 context/action/surface identities | **Covered** |
| transfer across changed task structure | PG-006: unseen context C, zero labeled C adaptation, 87.2% E1 accuracy | **Covered in structured bilinear family** |
| session restart / restore of relevant φ | PG-006 final S3: 6144/6144 action agreement, byte-identical 40-byte restore | **Covered** |
| counterfactual probe | PG-001 failure; PG-002 and PG-005 successful five-example re-adaptation | **Covered** |
| cross-task transfer | PG-006 held-out C: S3 87.2% vs exact-context K0 50.0% | **Covered** |
| environment swap | PG-006 disjoint E0/E1 feature grids plus regenerated opaque identities | **Covered** |
| cache explanation | zero retrieval, bounded-context flush, reset causality, counterfactual revision, shared-state interference, K0 comparison, held-out C | **Strongly disconfirmed for this mechanism benchmark** |

## PG-006 closure evidence

PG-006 uses the unchanged PG-005 S3 mechanism.

Frozen 128-world result:

- S3 E1 A: 88.4%;
- S3 E1 B: 87.7%;
- S3 held-out E1 C: 87.2%;
- Z0 C: 50.0%;
- K0 exact-context cache C: 50.0%;
- S3 − K0 C: +37.26pp;
- paired world-bootstrap 95% CI: [+34.28,+40.14]pp;
- C adaptation examples: 0;
- E0/E1 exact feature overlap: 0;
- E0/E1 exact surface overlap: 0;
- restored S3 action agreement: 6144/6144;
- restored payload byte identity: all worlds;
- explicit episodic retrieval: 0;
- S3 serialized state: fixed 40 bytes.

See `docs/experiments/PG-006-result-v1.md`.

## What "closed" means

The current evidence supports closing **FOUNDATION §30 for the controlled
mechanism track**.

It means the project has a falsifiable, bounded demonstration that deployment
experience can alter a compact persistent state, survive session restore,
revise under contradiction, resist a real shared-state interference test, and
transfer to a structurally related unseen context under an explicit environment
swap without raw episode retrieval.

It does **not** mean:

- foundation-model-scale continual learning is solved;
- arbitrary task transfer is solved;
- the S3 update law is optimal;
- learned `Uθ` is unnecessary forever;
- ecological/workstation validation is complete;
- the Memory Gate is closed;
- Metamemory has been earned yet.

## Important transfer limitation

PG-006 C is structurally related to A/B through one hidden bilinear relation and
is a geometric interpolation of the A/B context basis.

Therefore PG-006 establishes **structured relational transfer**, not arbitrary
out-of-distribution generalization.

That is sufficient for the frozen §30 closure test, but it must remain explicit
in future claims.

## Gate-order consequence

Plasticity is no longer the blocker.

However `FOUNDATION.md` §29 still recommends a stronger Memory Gate than
MG-001 v1 established. MG-001's persistent B2 condition is itself a
deterministic episodic/vector-like retrieval baseline with an effectively unique
nearest-neighbor target.

So the research sequence should not jump directly to Metamemory.

Next main-line task:

> freeze an MG-002 interference/ambiguity hardening gate that can meaningfully
> challenge a strong vector/top-k retrieval baseline over long delay.

## Decision

**Plasticity Gate §30: CLOSED for mechanism track.**

**Metamemory remains blocked by the still-open Foundation-level Memory Gate.**
