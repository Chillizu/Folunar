# PG-002 — Revision / Interference Gate v1 result

Status: **PRIMARY CONFIRMATORY PASS**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `afdaad9`
- Frozen implementation: `26e2216`
- Confirmatory code revision recorded by manifest:
  `26e2216a4bf0b388f117e508a86f97700114637b`
- Raw local run: `runs/pg002-confirmatory-v1/`
- Worlds: 128
- Initial experiences: 5 under rule A
- Contradictory experiences: 5 under exactly inverted rule -A
- Active context: 16 IDs, followed by 64-ID flush
- U1 decay: 0.5
- Runtime: 0.154 s

The raw run is ignored by Git. This document records the compact reproducible
verdict.

## Candidate update laws

U0 keeps the PG-001 additive rule:

`φ ← φ + yx`

U1 changes only the update law:

`φ ← 0.5φ + yx`

Both use the same two-float fast state. Neither uses episodic retrieval, replay,
normalization, optimizer state, or a learned update network.

## Primary results

| Condition | Success | Rate | Wilson 95% CI |
|---|---:|---:|---:|
| U0 original rule | 108/128 | 84.4% | [77.1%, 89.7%] |
| U1 original rule | 107/128 | 83.6% | [76.2%, 89.0%] |
| U0 immediately after flip | 20/128 | 15.6% | [10.3%, 22.9%] |
| U1 immediately after flip | 21/128 | 16.4% | [11.0%, 23.8%] |
| U0 after 5 contradictory experiences | 59/128 | 46.1% | [37.7%, 54.7%] |
| **U1 after 5 contradictory experiences** | **108/128** | **84.4%** | **[77.1%, 89.7%]** |

Primary paired effect:

- `U1 - U0 = +38.3pp`
- paired-bootstrap 95% CI: **[+28.1pp, +48.4pp]**

## Frozen checks

- [x] U1 original-rule success >= 0.80: **0.836**
- [x] U1 flipped-rule success after five contradictory experiences >= 0.80:
  **0.844**
- [x] U1 - U0 >= +0.15: **+0.383**
- [x] paired-bootstrap lower bound > 0: **+0.281**
- [x] stable-control regression <= 0.02: **0.000**
- [x] U1 explicit retrieval count = 0
- [x] contradictory adaptation IDs absent from active context
- [x] exact contradictory-adaptation/evaluation surface overlap = 0
- [x] state-size difference is fixed serialization metadata only
- [x] capability-boundary review: U1 mutates only its own fast state and has no
  path to external permissions/capability controls

**PG-002 v1 frozen primary verdict: PASS.**

## Re-adaptation curve

Fresh held-out probes after contradictory experiences:

| New contradictory experiences | U0 additive | U1 decayed |
|---:|---:|---:|
| 1 | 13.3% | 52.3% |
| 2 | 14.1% | 78.1% |
| 3 | 30.5% | 82.8% |
| 5 | 47.7% | 82.8% |

This is the most useful result of the run: the fixed 0.5 decay substantially
reduces old-state inertia. The effect appears within only a few contradictory
experiences.

## Interpretation

PG-002 supports a deliberately narrow claim:

> In this mechanism world, a tiny fixed recency bias makes an already learned
> compact disposition much easier to revise, without adding a memory module,
> replay system, larger fast state, or explicit retrieval.

This is strongly aligned with the Foundation's Raptor Principle. The first
response to the PG-001 failure did not need more cognitive ontology; changing a
single update-law term was enough.

It also supports a useful developmental distinction:

- PG-001: experience can become a compact disposition;
- PG-002: that disposition can remain revisable when the environment changes.

## What it does not establish

This result does **not** show:

- that decay=0.5 is generally optimal;
- that fixed decay will work under non-binary or gradual concept drift;
- that shared neural weights avoid catastrophic forgetting;
- that a learned `Uθ` is unnecessary;
- that unrelated learned dispositions are preserved when they share the same
  plastic state;
- metamemory, consolidation, personality, autonomy, or selfhood.

The stable control remains architecturally isolated from `φ`; therefore the
current zero-regression result is not a serious shared-representation forgetting
test.

## Next research pressure

Do not advance directly to Metamemory yet.

The next Plasticity slice should introduce **interference between multiple
learned dispositions sharing one bounded plastic state**, so old capability can
actually be damaged rather than being structurally isolated.

The key question becomes:

> Can the system revise one contradicted disposition while retaining other
> still-valid dispositions in the same plastic substrate?

Only if that survives should replay, selective consolidation, learned update
laws, or Metamemory become justified.
