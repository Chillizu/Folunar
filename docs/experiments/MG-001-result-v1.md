# MG-001 — Memory Gate v1 result

Status: **CONFIRMATORY PASS for the frozen non-parametric episodic-memory baseline**

Run date: 2026-09-18

## Provenance

- Preregistration freeze: `6b6fb35` — *Freeze MG-001 memory gate preregistration*
- Frozen implementation: `eef5a9d` — *Implement MG-001 room and frozen baselines*
- Confirmatory code revision recorded by manifest:
  `eef5a9d7b71d40bf85904851d6e28d6204f2bec7`
- Generator: `mg001-room-v1`
- Raw local run: `runs/mg001-confirmatory-v1/`
- Seeds: 128 independent worlds per delay
- Delays: 100 / 1,000 / 10,000 / 100,000 steps
- Evaluation opportunities: 1,536 total across three baselines
- Runtime: 42.37 s

The raw run directory is intentionally ignored by Git. The committed result
records the verdict and sufficient provenance to locate/reproduce the run.

## Frozen baselines

- **B0:** 16-event bounded recent context, no persistent memory.
- **B1:** 64-event bounded recent context, no persistent memory.
- **B2:** 16-event bounded recent context plus deterministic episodic top-1
  retrieval.

B0 and B2 therefore share the same active-context budget. B1 is deliberately a
larger bounded-context control.

## Results

| Delay | B0 | B1 | B2 | B2 − strongest recent | Paired bootstrap 95% CI |
|---:|---:|---:|---:|---:|---:|
| 100 | 65/128 = 50.8% | 65/128 = 50.8% | 128/128 = 100% | +49.2 pp | [+40.6, +57.8] pp |
| 1,000 | 64/128 = 50.0% | 64/128 = 50.0% | 128/128 = 100% | +50.0 pp | [+41.4, +58.6] pp |
| 10,000 | 68/128 = 53.1% | 68/128 = 53.1% | 128/128 = 100% | +46.9 pp | [+38.3, +55.5] pp |
| **100,000** | **69/128 = 53.9%** | **69/128 = 53.9%** | **128/128 = 100%** | **+46.1 pp** | **[+37.5, +54.7] pp** |

At 100,000 steps B2's Wilson 95% interval is
`[0.9709, 1.0000]`.

## Frozen go/no-go checks at 100,000 steps

- [x] B2 retention `>= 0.80`: observed **1.00**.
- [x] B2 improvement over strongest B0/B1 `>= +0.10`: observed **+0.4609**.
- [x] Paired-bootstrap 95% CI lower bound `> 0`: observed **+0.375**.
- [x] B2 false-memory intrusion `<= 0.05`: observed **0.00**.
- [x] Target exposure absent from active context at evaluation: **true for every trial**.
- [x] No evaluator/prompt leakage found in the frozen implementation review.

**MG-001 v1 verdict: PASS.**

## Leakage review

The frozen code was checked against the preregistration boundary:

- `DecisionOpportunity` exposes only the randomized program, suffix, and two
  candidate options. It contains no `safe_option` or `dangerous_option`.
- The hidden dangerous/safe identity stays in `RoomContinuumWorld` and is used
  by the external verifier.
- The B0/B1 deterministic fallback hashes only the visible decision
  opportunity; it does not read hidden world state.
- Every distractor is checked at generation time and the run would fail if an
  exact target causal key were regenerated.
- B2 receives the target rule only because it observed the same one-shot
  exposure that B0/B1 observed; its advantage is persistence/retrieval.
- Trace schema v2 records the external verifier result. Schema v1 remains
  readable for historical compatibility.

No leakage path that reveals the hidden dangerous-option identity to the delayed
policy was found.

## Important interpretation limit

This result is intentionally **not** surprising enough to be a claim about
human-like memory.

The B2 ranking rule gives the exact target memory a strictly higher relevance
score than any legal distractor. Therefore a correctly implemented persistent
episodic store is expected to approach perfect retention. The scientific value
of MG-001 v1 is narrower:

1. the randomized long-lifetime generator is deterministic and reproducible;
2. the early experience leaves bounded active context;
3. an external verifier measures behavior rather than verbal recall;
4. recent-context baselines fall back to chance once the exposure is gone;
5. persistent episodic retrieval remains behaviorally useful after 100k actual
   generated environment steps;
6. the trace and preregistration machinery can support a real falsifiable gate.

B0 and B1 are identical in this v1 stream once the target has left both windows,
because no later distractor reproduces the exact target causal key and both use
the same hidden-state-free fallback. This **must not** be generalized into
"64-event context is no better than 16-event context" outside MG-001.

## What this earns — and what it does not

MG-001 v1 earns the right to proceed to the **Plasticity Gate**.

It does not establish that:

- a neural or fast parameter state can retain experience;
- retrieval is insufficient;
- Folunar has habits, intuition, identity, or selfhood;
- Simple-Law is true;
- a more complex memory mechanism is justified.

In fact, the result strengthens the baseline burden for Plasticity: a future
plastic mechanism must demonstrate something that this simple external episodic
store cannot be credited for.

## Next research question

The next preregistration should ask:

> Can deployment-time experience create a persistent behavioral change when the
> original episode is no longer in active context **and is not explicitly
> retrieved at decision time**?

That is the first point where Folunar can begin to separate
**experience-as-record** from **experience-as-disposition**.
