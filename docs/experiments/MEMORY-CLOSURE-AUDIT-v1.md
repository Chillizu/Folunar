# Memory Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after MG-002**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §29, "Gate 1 — Memory：过去是否真的改变现在".

## Why this audit exists

MG-001 passed its own frozen baseline gate but immediately exposed a benchmark
weakness: the target was an effectively unique nearest neighbor, so persistent
episodic retrieval was nearly trivial once the store survived the lifetime.

The MG-001 hardening addendum therefore left the stronger Foundation-level
Memory question open.

MG-002 was frozen specifically to test that open gap without rewriting MG-001.

## Requirement map

| Foundation memory requirement | Evidence | Audit |
|---|---|---|
| early one-shot experience affects much later behavior | MG-001 and MG-002 target event at step 100 | **Covered** |
| fixed bounded active context | MG-001 B0/B1; MG-002 B0=16 and B1=4096 | **Covered** |
| 100k-step delay | MG-001 delay curve includes 100k; MG-002 exact delay = 100,000 | **Covered** |
| behavior rather than verbal recall | all gates score external action correctness | **Covered** |
| stronger than long context | MG-002 M1 100% vs B1 49.2%, +50.8pp CI [+42.2,+59.4] | **Covered** |
| stronger than vector/top-k retrieval | MG-002 M1 100% vs B2 49.2%, equal 8-event budget | **Covered in frozen sparse-vector benchmark** |
| retrieval competition | 96 newer equal-similarity near neighbors; target direct rank 98 | **Covered** |
| old/stale behavior not materially damaged | M1 stale control 100%, 0pp regression vs B2 | **Covered in current control** |
| intrusion bounded | unknown-query memory intrusion 0% | **Covered in current control** |

## What MG-001 contributes

MG-001 remains important.

It establishes the lifetime substrate and full delay curve under bounded active
context:

- 100 / 1k / 10k / 100k delays;
- one-shot causal event;
- target leaves active context;
- recent context falls to chance;
- persistent retrieval can still change action.

MG-002 does not replace or retroactively alter that result.

## What MG-002 adds

MG-002 makes retrieval itself nontrivial.

At the 100k-step endpoint:

- B2 finds the late alias bridge in 100% of worlds;
- the old target rule has direct vector rank 98;
- B2 top-8 retrieves that target in 0% of worlds;
- M1 spreading retrieves it in 100% of worlds;
- M1 primary behavior is 100% vs B1/B2 49.2%;
- both persistent mechanisms have the same eight-event retrieval budget;
- stale-rule success remains 100%;
- unknown intrusion is 0%.

The causal difference is therefore access dynamics rather than storage
duration, resolver quality, or retrieval quantity.

## What "closed" means

The current evidence supports closing **FOUNDATION §29 for the controlled
mechanism track**.

It means the project now has a falsifiable demonstration that:

- old experience survives a real long lifetime;
- bounded context alone is insufficient;
- direct top-k retrieval can be made insufficient under dense competition;
- a small associative access mechanism can recover behaviorally relevant
  history under the same retrieval budget;
- that access mechanism does not fail the frozen stale/intrusion controls.

It does **not** mean memory research is finished.

Open research questions from FOUNDATION remain, including:

- strength vs accessibility vs activation as separate learned quantities;
- multi-hop and spontaneous recall;
- conflicting histories beyond a simple latest-rule control;
- learned retrieval;
- neural memory;
- consolidation and replay;
- ecological-scale memory under real computer work.

Those are later research questions, not blockers for the current Gate 1
mechanism-track claim.

## Gate-order consequence

The controlled mechanism-track sequence now has:

- **Memory Gate §29: CLOSED**
- **Plasticity Gate §30: CLOSED**
- **Metamemory Gate §31: next**

The next main-line experiment should therefore be a preregistered
**MM-001 Metamemory Gate**.

It should preserve the Foundation's five-way ground-truth distinction:

- UNKNOWN
- FORGOTTEN
- KNOWN
- CONFLICTED
- UNCERTAIN

and score calibration/decision quality rather than self-description.

## Decision

**Memory Gate §29: CLOSED for mechanism track.**

The project is now justified in moving to a Metamemory preregistration, but not
past it.
