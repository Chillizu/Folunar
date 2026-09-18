# Plasticity Gate closure audit v1

Status: **OPEN — PG-005 clears the shared-state blocker, but FOUNDATION §30 is not yet fully closed**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §30, "Gate 2 — Plasticity：是否真的学会，而不是 cache".

## Why this audit exists

PG-005 passed its frozen shared-state revision/retention gate. That is a strong
mechanism result, but the project should not silently redefine the broader
Foundation Plasticity Gate around whichever experiments already succeeded.

FOUNDATION §30 requires:

1. significant behavioral improvement after few effective experiences
   (example: <=5);
2. no offline full retraining;
3. small old-task performance loss;
4. some transfer after changing surface symbols or task structure;
5. recovery of relevant `φ` after a session restart;
6. explicit disproof that `φ` is merely an in-distribution cache, including
   cross-task transfer, environment swap, and a counterfactual probe.

This audit maps existing evidence to those requirements.

## Requirement map

| FOUNDATION §30 requirement | Existing evidence | Audit |
|---|---|---|
| <=5 effective experiences improve behavior | PG-001: P2 89.8% after five experiences vs P0 52.3%; PG-002/005 use five contradictory experiences | **Covered** |
| no offline full retraining | PG-001–005 use fixed deployment-time update laws only | **Covered** |
| old-task loss is small | PG-005 shared state: B regression 7.0pp after revising A, under frozen <=10pp criterion | **Covered in current two-context mechanism world** |
| transfer across changed surface symbols | PG-001 and PG-003–005 use fresh opaque sample/action/surface tokens with zero exact adaptation/evaluation overlap | **Covered at surface level** |
| transfer across changed task structure | no confirmatory final-candidate test changes the task/context structure while asking S3 to transfer | **Open** |
| session restart / restore of relevant φ | PG-001 P2 restore: 100% action agreement and 0pp success delta | **Covered for P2, not directly for final S3** |
| counterfactual probe | PG-001 exposes failure; PG-002 and PG-005 show five-example re-adaptation after rule flip | **Covered** |
| cross-task transfer | no clean final-candidate held-out task/context transfer test | **Open** |
| environment swap | fresh surface symbols are weaker than an explicit environment-family swap | **Open** |
| cache explanation | zero episodic retrieval, bounded-context flush, reset causality in PG-001, counterfactual behavior, fixed compact φ | **Strongly weakened, not fully closed under §30 wording** |

## What PG-005 legitimately closes

PG-005 closes the blocker created by PG-003:

> Can one bounded shared plastic state revise a contradicted disposition without
> catastrophically erasing another still-valid disposition?

In the current controlled two-context world, the answer is yes under the frozen
PG-005 criteria.

It also strengthens the cache disproof because the final state is not merely
replaying an episode: it uses zero explicit retrieval, survives active-context
flushes behaviorally, and must reverse an existing disposition after the hidden
rule changes.

## What remains genuinely missing

### 1. Final-candidate session restore

PG-001 proves restore for the earlier two-float P2 state, but S3 itself has not
yet been serialized into a fresh session object and subjected to exact
pre/post-restore action agreement.

S3 already has a fixed 40-byte serialization inherited from the shared matrix,
so this should be a small direct ablation rather than a new architecture.

### 2. Cross-task / environment-swap transfer

All current PG worlds randomize opaque surface symbols, but the confirmatory
candidate is still evaluated inside the same generator family and task
structure.

A stronger closure test should change more than tokens. It should ask the final
S3 state to retain useful structure under a held-out context/task or
environment-family transformation while preventing exact episode reuse.

This is the main unresolved Foundation §30 item.

## Smallest next slice

Do not add replay, larger state, a memory manager, or learned `Uθ`.

The next experiment should be a **PG-006 Plasticity Closure Gate** whose purpose
is not to improve PG-005's score, but to test missing §30 evidence for the
unchanged S3 mechanism.

Minimum contents:

1. exact S3 serialize → fresh object/session → restore → action-agreement test;
2. an explicit environment swap with all opaque surface identity regenerated;
3. a held-out context/task transfer probe that cannot be solved by exact episode
   reuse;
4. the existing zero-retrieval, bounded-context, surface-overlap, and capability
   boundary checks;
5. no tuning of `d = 0.5` or the error gate.

A useful design candidate is a held-out third context whose latent rule is
generated from the same underlying context-to-rule relation as the trained A/B
contexts. Train only on A/B, then evaluate C after an environment/surface swap.
That tests whether the shared 2×2 state carries a transferable relation rather
than only two memorized surface cases.

This candidate design still needs a frozen preregistration before any aggregate
performance run.

## Decision

**Do not enter Metamemory yet.**

PG-005 is a real positive result and clears the current interference blocker,
but FOUNDATION §30 still names cross-task transfer and environment swap
explicitly. The project should close those gaps with the unchanged S3 mechanism
before declaring the Plasticity Gate complete.
