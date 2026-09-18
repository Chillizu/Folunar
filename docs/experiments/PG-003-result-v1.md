# PG-003 — Shared-State Interference Gate v1 result

Status: **PRIMARY CONFIRMATORY NO-GO**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `198df38`
- Frozen implementation: `5c6517a`
- Confirmatory code revision recorded by manifest:
  `5c6517a31a0a98f41450e219ebaef0c2d0ac3ee7`
- Generator: `pg003-shared-linear-v1`
- Raw local run: `runs/pg003-confirmatory-v1/`
- Worlds: 128
- Shared plastic state: one 2×2 matrix / four floats
- Initial experiences: 5 A + 5 B, interleaved
- Contradictory experiences: 5 new A' after only A flips
- B refresh/replay after the flip: none
- Context cue overlap constrained to [0.30, 0.70]
- Runtime: 0.256 s

## Why this experiment matters

PG-001 and PG-002 used an unrelated control whose behavior was structurally
isolated from `φ`. That made zero old-capability regression too easy.

PG-003 removes that isolation. A and B share the same bounded plastic matrix,
and their context cues are deliberately non-orthogonal. Revising A can therefore
damage B.

## Candidates

S0 additive:

`Φ ← Φ + y c xᵀ`

S1 globally decayed:

`Φ ← 0.5 Φ + y c xᵀ`

Both use the same four-float state, no episodic store, no replay, and no
per-context slot.

## Primary results

| Endpoint | S0 additive | S1 global decay |
|---|---:|---:|
| Initial A | 78.1% | 67.2% |
| Initial B | 87.5% | 82.0% |
| A immediately after flip | 15.6% | 33.6% |
| A' after 5 contradictory experiences | 55.5% | **82.0%** |
| B after A' re-adaptation | **93.8%** | **53.9%** |

S1 revision gain over S0 on A':

- `+26.6pp`
- paired-bootstrap 95% CI: **[+15.6pp, +37.5pp]**

S1 retention difference versus S0 on unchanged B:

- `-39.8pp`
- paired-bootstrap 95% CI: **[-49.2pp, -30.5pp]**

S1 B regression relative to its own initial B:

- initial B: 82.0%
- post-revision B: 53.9%
- regression: **28.1pp**

## Frozen checks

- [ ] S1 initial A >= 0.75: observed **0.672**
- [x] S1 initial B >= 0.75: observed **0.820**
- [x] S1 post-revision A' >= 0.75: observed **0.820**
- [ ] S1 post-revision B >= 0.75: observed **0.539**
- [ ] S1 B regression <= 0.10: observed **0.281**
- [ ] min(A' revision, B retention) >= 0.75: observed **0.539**
- [x] S1 explicit episodic retrieval count = 0
- [x] initial adaptation IDs absent from active context
- [x] contradictory adaptation IDs absent from active context
- [x] exact adaptation/evaluation surface overlap = 0
- [x] serialized state size fixed: **40 bytes**
- [x] capability boundary: the plastic state mutates only its own four floats

**PG-003 v1 frozen primary verdict: NO-GO.**

## Revision / retention curve

After new A' contradictory experiences:

| Experiences | S0 A' | S0 B | S1 A' | S1 B |
|---:|---:|---:|---:|---:|
| 1 | 15.6% | 85.9% | 68.0% | 74.2% |
| 2 | 30.5% | 86.7% | 75.8% | 65.6% |
| 3 | 44.5% | 89.1% | 78.9% | 54.7% |
| 5 | 53.9% | 85.9% | 85.9% | 45.3% |

The secondary curve makes the failure especially clear: as S1 rapidly relearns
A, B degrades almost monotonically.

The separately frozen primary probes after the final context flush give A'=82.0%
and B=53.9%; the small difference from the five-experience curve is expected
because every checkpoint uses a fresh held-out probe.

## Interpretation

PG-003 gives a concrete catastrophic-interference result:

> **global recency decay is not selective plasticity.**

The PG-002 fix worked when only one disposition occupied the fast state. Once
multiple non-orthogonal dispositions share that state, multiplying all of
`Φ` by 0.5 on every A' update erases still-valid B structure while relearning
A.

This is not a minor threshold miss. S1 improves A' by +26.6pp over additive S0
while simultaneously worsening unchanged B by -39.8pp. The mechanism trades
revision for forgetting.

The failure is useful because it localizes the next problem:

> **plasticity must be selective about which part of state becomes labile.**

## Raptor interpretation

Do not respond by adding replay, a memory manager, per-task slots, or a larger
architecture yet.

The smallest next hypothesis is a change to the update law itself:

- preserve one shared bounded matrix;
- use the current context cue to localize decay/update pressure;
- leave components orthogonal to the current cue less affected;
- test whether this improves the A-revision / B-retention trade-off.

A natural fixed-law candidate is context-projected decay:

`Φ ← Φ - (1-d) (c cᵀ) Φ + y c xᵀ`

with the same inherited `d = 0.5`.

This changes **where** plasticity acts rather than adding a new memory module.

## What PG-003 does not establish

It does not prove that:

- selective projected decay is sufficient;
- context cues in real models will expose useful subspaces;
- four floats are enough for many dispositions;
- shared neural foundation-model weights can avoid forgetting;
- replay or consolidation are unnecessary;
- learned `Uθ` is unnecessary.

It only establishes that the globally decayed fixed rule that passed PG-002
fails under genuine shared-state interference.

## Research decision

Stay inside Plasticity.

The next experiment should compare the frozen PG-003 global-decay baseline
against a context-projected decay law in the **same world, same four-float
state, same experience budget, and same revision/retention endpoints**.

Do not advance to Metamemory yet.
