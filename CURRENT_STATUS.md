# Current Status

Updated: 2026-09-18

## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- PEDA/CaSolis-era negative results remain part of the active research lineage.

## Scientific phase

**P0/P1 mechanism track: Memory substrate established; Plasticity has two
frozen positive results plus a decisive shared-state interference No-Go.**

The active line remains inside **Plasticity**. Do not advance to Metamemory,
personality, autonomy, or tool emergence yet.

## MG-001 — explicit lifetime memory baseline

Evidence chain:

- preregistration freeze: `6b6fb35`;
- implementation: `eef5a9d`;
- canonical result: `docs/experiments/MG-001-result-v1.md`;
- benchmark-hardening addendum: `docs/experiments/MG-001-verdict.md`.

At 100k steps:

- B0/B1 recent-context: 53.9%;
- B2 episodic top-1 retrieval: 100%;
- B2 improvement: +46.1pp, paired-bootstrap 95% CI [+37.5,+54.7]pp;
- false intrusion: 0;
- target event absent from active context in every trial.

Interpretation must remain narrow. MG-001 proves that the harness can separate
bounded recent context from persistent explicit episodic retrieval over a real
100k generated lifetime. It does **not** show that retrieval is insufficient,
and its target is an effectively unique nearest neighbor. The stronger
Foundation-level question of memory under serious retrieval competition remains
open.

That limitation does not invalidate PG work: PG-001 asks a different causal
question—whether experience can alter future behavior **without retrieving the
original episode at decision time**.

## PG-001 — compact fast-state plasticity

Frozen primary result:

- P0 frozen: 52.3%;
- P1 explicit episodic nearest-neighbor: 88.3%;
- P2 two-float fast state, zero primary retrieval: 89.8%;
- P2-reset: 52.3%;
- P2 - P0 = +37.5pp, 95% CI [+28.9,+46.1]pp;
- restored-state action agreement: 100%;
- control regression: 0.

Primary gate passed.

Important negative result:

- old `φ` immediately after hidden-rule inversion: 11.7%;
- after five contradictory experiences: only 58.6%.

Conclusion: the additive fast state learns a disposition but revises it poorly.

## PG-002 — revision / interference update law

Evidence chain:

- preregistration freeze: `afdaad9`;
- implementation: `26e2216`;
- raw run: `runs/pg002-confirmatory-v1/`;
- result: `docs/experiments/PG-002-result-v1.md`.

PG-002 changes only the update law:

- U0: `φ ← φ + yx`
- U1: `φ ← 0.5φ + yx`

128-world frozen result:

- U1 original-rule success: 83.6%;
- U0 after five contradictory experiences: 46.1%;
- U1 after five contradictory experiences: 84.4%;
- U1 - U0 = +38.3pp;
- paired-bootstrap 95% CI [+28.1,+48.4]pp;
- explicit U1 retrievals: 0;
- control regression: 0.

**PG-002 v1 passes all frozen primary checks.**

The result supports the Raptor-style interpretation that the first
counterfactual failure could be fixed by a smaller change to dynamics rather
than a new cognitive module.

## Research infrastructure

- append-only schema-versioned JSONL trace;
- external verifier result in schema v2, with v1 read compatibility;
- randomized MG Room-Continuum world;
- PG hidden-linear-rule world;
- bounded-context leakage assertions;
- explicit episodic versus compact fast-state baselines;
- reset / restore / counterfactual ablations;
- Wilson intervals and deterministic paired bootstrap;
- ignored raw runs plus committed concise verdicts.

Current deterministic suite: **28 tests passing**.

## PG-003 — shared-state interference No-Go

Evidence chain:

- preregistration freeze: `198df38`;
- implementation: `5c6517a`;
- raw run: `runs/pg003-confirmatory-v1/`;
- result: `docs/experiments/PG-003-result-v1.md`.

PG-003 puts A and B into one four-float 2×2 plastic matrix with non-orthogonal
context cues, flips only A, and provides no B replay.

Frozen 128-world result:

- S1 initial A: 67.2%;
- S1 initial B: 82.0%;
- S1 revised A after five contradictions: 82.0%;
- S1 still-valid B after A revision: 53.9%;
- B regression: **28.1pp**;
- S1 vs S0 on revised A: +26.6pp;
- S1 vs S0 on retained B: **-39.8pp**.

**PG-003 is a primary No-Go.** Global decay learns the changed disposition fast
but catastrophically interferes with another still-valid disposition sharing
state.

## PG-004 — projected plasticity near-miss

Evidence chain:

- preregistration freeze: `e0651b1`;
- implementation: `966d4c7`;
- raw run: `runs/pg004-confirmatory-v1/`;
- result: `docs/experiments/PG-004-result-v1.md`.

PG-004 keeps the same four-float matrix and inherited `d = 0.5`, but replaces
global decay with context-projected decay.

Frozen 128-world result:

- S2 initial A/B: 87.5% / 85.2%;
- S2 revised A': 78.9%;
- S2 retained B: 71.9%;
- B regression: 13.3pp;
- joint A' + B success: 57.8%;
- joint improvement over S1: +14.8pp, paired 95% CI [+8.6,+21.1]pp.

**PG-004 remains a No-Go** because B retention, regression, minimum endpoint,
and joint-success absolute thresholds miss their frozen criteria. But the
mechanism direction is supported: projected decay preserves B substantially
better without sacrificing primary A' revision.

## Remaining blocker before Metamemory

Plasticity is now localized in space, but it is still made labile on every
labeled experience. The smallest next hypothesis is **error-gated projected
decay**: only apply the projected decay term when current experience contradicts
the existing disposition; otherwise use the ordinary rank-1 update without
fading established state.

Keep the same four-float Φ, same context cues, same `d = 0.5`, same world and
experience budget. Do not tune the decay coefficient from PG-004 and do not add
replay yet.

If error-gating still cannot satisfy the revision/retention trade-off, then
bounded/normalized state or richer fixed update laws can be tested before replay,
selective consolidation, or learned `Uθ`.

Memory ambiguity/hardening remains an open parallel benchmark concern, but it
should not be confused with the current Plasticity claim.
