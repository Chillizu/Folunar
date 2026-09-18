# Current Status

Updated: 2026-09-18

## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- PEDA/CaSolis-era negative results remain part of the active research lineage.

## Scientific phase

**P0/P1 research substrate: Memory baseline passed; first Plasticity mechanism
passed its frozen primary gate but exposed weak counterfactual re-adaptation.**

The main research line remains inside **Plasticity** rather than advancing to
Metamemory immediately.

## MG-001 Memory Gate v1

Frozen evidence chain:

- preregistration: `6b6fb35`;
- implementation: `eef5a9d`;
- result: `f0f0558`.

At 100k steps:

- B0/B1: `69/128 = 53.9%`;
- B2 external episodic top-1: `128/128 = 100%`;
- delta: `+46.1pp`;
- paired-bootstrap 95% CI: `[+37.5pp, +54.7pp]`;
- false intrusion: 0;
- target exposure absent from active context in every trial.

Interpretation: the lifetime harness cleanly distinguishes bounded recent context
from persistent explicit episodic retrieval. This is a baseline result, not
neural lifetime learning.

See `docs/experiments/MG-001-result-v1.md`.

## PG-001 Plasticity Gate v1

Frozen evidence chain:

- draft: `b9b3dbe`;
- mechanism scaffold: `ce6f23e`;
- preregistration freeze: `916c347`;
- runner: `e5ac99a`;
- raw run: ignored local `runs/pg001-confirmatory-v1/`.

Primary 128-world result after five deployment experiences:

- P0 frozen: `67/128 = 52.3%`;
- P1 explicit episodic nearest-neighbor: `113/128 = 88.3%`;
- P2 two-float fast state, **no retrieval**: `115/128 = 89.8%`;
- P2-reset: `67/128 = 52.3%`;
- `P2 - P0 = +37.5pp`, bootstrap 95% CI
  `[+28.9pp, +46.1pp]`;
- restore action agreement: 100%;
- control regression: 0;
- primary P2 retrieval count: 0;
- held-out/adaptation exact surface overlap: 0;
- mean serialized `φ`: 80.3 bytes.

All frozen PG-001 primary checks pass.

However the counterfactual rule-flip probe is a material negative result:

- old `φ` after rule flip: `11.7%`;
- after five contradictory new experiences: only `58.6%`.

The fixed additive update learns a strong disposition but revises it poorly.

See `docs/experiments/PG-001-result-v1.md`.

## Current research interpretation

We now have two different, experimentally separated forms of "past affects
present":

1. **experience-as-record** — MG-001 B2 explicitly retrieves an old episode;
2. **experience-as-disposition** — PG-001 P2 compresses five experiences into a
   tiny state and changes held-out behavior without retrieval.

That distinction is real in the current mechanism track.

What is **not** solved is continual revision. A disposition that cannot change
when the world changes is not yet the kind of lifetime plasticity Folunar needs.

## Research infrastructure

- schema-versioned append-only JSONL trace;
- external verifier results in trace schema v2;
- deterministic randomized Room-Continuum MG world;
- deterministic PG linear-rule world;
- bounded-context leakage assertions;
- explicit episodic and compact fast-state baselines;
- reset and session-restore ablations;
- Wilson intervals + deterministic paired bootstrap;
- ignored raw run artifacts plus committed concise verdicts.

Current deterministic suite before result-doc-only changes: **19 tests passing**.

## Next recommended slice

Stay inside Plasticity and create **PG-002: revision/interference gate**.

Question:

> Can `φ` revise a contradicted disposition within <=5 new experiences without
> erasing unrelated retained behavior?

Start with the smallest fixed update-law ablation:

1. current additive accumulation;
2. decayed / recency-weighted accumulation;
3. normalized or bounded fast state;
4. error-gated update.

Do not add replay, meta-learning, a custom backbone, or Metamemory until simpler
update dynamics have been tested against the counterfactual failure.

The immediate success target is not "more accuracy on the original world." It is
**rapid revision under contradiction without broad forgetting**.
