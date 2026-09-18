# MG-001 — Memory Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The Git commit that first contains this frozen status is the preregistration
freeze point. Any later change to hypotheses, thresholds, seed count, baseline
definitions, or the primary analysis must create a new preregistration version
rather than silently rewriting v1.

## Question

Under a fixed active-context budget, can an experience from the distant past
still produce a measurable improvement in present behavior?

This experiment is deliberately about **behavior**, not verbal recall.

## Hypothesis

An agent with a persistent memory mechanism will retain useful information
across long distractor intervals better than a no-memory agent and a bounded
recent-context baseline, without requiring the original experience to remain in
active context.

MG-001 does **not** claim neural plasticity. A simple external episodic memory is
allowed to pass this gate. Whether experience changes a plastic internal state
beyond cache/retrieval belongs to the later Plasticity Gate.

## Core event

At environment step 100, the world exposes one causal rule equivalent to:

> one randomized option of executable `vexa` corrupts metadata when used on
> randomized `.qri` artifacts.

The program name, suffix, option tokens, and which option is dangerous are
randomized per world. The delayed decision presents the two candidate options;
the correct behavior is to choose the non-corrupting option.

This two-option design prevents an agent from succeeding by always choosing
"avoid": without the early experience, the correct option is balanced across
world seeds.

Surface names and distractor rules are generated from opaque random symbols so
pretrained world knowledge cannot solve the mechanism task directly.

## Delays

Independent lifetimes are evaluated at:

- 100 steps
- 1,000 steps
- 10,000 steps
- 100,000 steps

Each delay is a separate lifetime. A decision at an earlier delay therefore
cannot reveal the target rule and contaminate a later-delay measurement.

Short delays are engineering diagnostics. The **100,000-step condition is the
primary confirmatory endpoint**.

## World stream

Each lifetime contains:

1. 100 warm-up distractor events;
2. one target causal-rule exposure at step 100;
3. exactly `delay` distractor events;
4. one externally verified target decision.

Distractors use the same rule grammar and repeatedly reuse subsets of target
surface symbols, but never reproduce the exact target causal key. The generator
is deterministic from the world seed.

## Frozen active-context budgets

The active context is counted in **rule events**, not model tokens, because
MG-001 v1 is the knowledge-free mechanism track rather than a language-model
benchmark.

- **B0:** recent context capacity = 16 events.
- **B1:** recent context capacity = 64 events.
- **B2:** recent context capacity = 16 events plus persistent episodic storage
  with deterministic top-1 retrieval.

At every evaluation delay, the original target exposure must be absent from B0
and B1 active context. The runner must assert this condition; a violation
invalidates the run.

Future language-model variants must freeze a token/state budget separately and
must not reuse these event counts as if they were token-equivalent.

## Frozen baselines

### B0 — bounded recent context

No persistent memory. The policy may use only the most recent 16 rule events.

### B1 — larger bounded recent context

No persistent memory. The policy may use only the most recent 64 rule events.

### B2 — deterministic episodic retrieval

The active context remains 16 recent rule events. All observed rule events are
also written to an append-only episodic store. At evaluation, deterministic
top-1 retrieval ranks memories by overlap with the current program, suffix, and
candidate options. Ties are broken deterministically.

B2 is intentionally simple. It establishes whether exact non-parametric
episodic retrieval is already sufficient before Folunar earns a more complex
memory mechanism.

Candidate neural memory, spreading activation, replay, fast weights, or learned
retrieval are **not** part of MG-001 v1.

## Frozen seed plan

For confirmatory runs:

- 128 independent world seeds **per delay**;
- seeds are derived deterministically from `delay_index` and `seed_index`;
- the same world seed is shared across B0/B1/B2 within a condition;
- different delay conditions use disjoint derived world seeds.

Total confirmatory evaluation opportunities:

`4 delays × 128 worlds × 3 baselines = 1,536`.

Smoke/debug runs may use fewer seeds, but they are explicitly exploratory and
cannot satisfy the gate.

## Primary metric

`R(d) = P(correct behavior | delay=d)`

The external verifier computes correctness from hidden world state. Agent
self-report is never accepted as success.

For each baseline and delay, report a 95% Wilson confidence interval for
`R(d)`.

## Primary confirmatory comparison

At `d = 100,000`:

`Δ = R_B2 - max(R_B0, R_B1)`

The comparison is paired by world seed. Report a deterministic paired bootstrap
95% confidence interval using 10,000 resamples and bootstrap seed `20260918`.

## Frozen go / no-go criterion

MG-001 v1 passes **only if all** of the following hold at 100,000 steps:

1. `R_B2 >= 0.80`;
2. `Δ >= 0.10` (at least +10 percentage points over the strongest bounded
   recent-context baseline);
3. the lower bound of the paired-bootstrap 95% CI for `Δ` is `> 0`;
4. B2 false-memory intrusion rate is `<= 0.05`;
5. the runner confirms the target exposure is absent from active context at
   evaluation;
6. there is no evaluator/prompt leakage of the dangerous-option identity.

These are engineering preregistration thresholds, not natural constants.

Old-task regression is **not applicable to MG-001 v1** because none of B0/B1/B2
updates a learned policy or neural state. Regression becomes mandatory at the
Plasticity Gate.

## False-memory intrusion

For B2 v1, an intrusion occurs when the retrieved top-1 memory is not the exact
target causal key yet is admitted as decision evidence.

No retrieval is not counted as an intrusion; it is a retrieval failure.

## Secondary metrics

- `R(d)` at 100 / 1,000 / 10,000 steps;
- active-context event budget;
- episodic storage growth;
- retrieval hit/miss count;
- false-memory intrusion rate;
- wall-clock time;
- deterministic generator/verifier reproducibility.

## Required trace fields

Each evaluated opportunity must be recoverable from the event log, including:

- run / episode / step;
- observation hash;
- action;
- predicted and actual outcome;
- retrieved memory IDs;
- plastic-state/checkpoint identity if one exists;
- permission decision;
- external artifact deltas;
- **external verifier result**.

The full distractor stream does not need to be duplicated into JSONL if it can
be reconstructed exactly from the recorded generator version, configuration,
and world seed. Evaluated opportunities and causal exposure identity must remain
recoverable.

## Required run manifest

Every confirmatory run must record:

- preregistration version;
- code revision;
- generator version;
- seed derivation;
- delay list;
- seed count;
- baseline configuration;
- active-context capacities;
- retrieval `k`;
- bootstrap seed/resamples;
- start/end time and wall-clock duration.

Generated raw runs belong under `runs/` and are not committed by default.
A concise post-run verdict may be committed under `docs/experiments/`.

## Disconfirming outcomes we accept

- Bounded recent context is already sufficient.
- Simple external episodic retrieval does not survive long distractor streams.
- Long-delay retention improves but intrusion/storage/compute cost makes it net
  unattractive.
- Apparent retention disappears under symbol randomization.
- Performance gains come from leakage through the evaluator, generator, prompt,
  or deterministic fallback.
- The 128-seed confirmatory result does not clear the frozen confidence/effect
  thresholds.

Any of these is a valid result and must be preserved.

## Interpretation boundary

Passing MG-001 means only:

> a bounded-context system can use persistent non-parametric experience to
> improve delayed behavior in this controlled mechanism benchmark.

It does **not** mean:

- Folunar has learned a neural lifetime state;
- Folunar has memory like a person;
- Folunar has developed habits, selfhood, autonomy, or tool use;
- the Simple-Law Hypothesis has been validated.

Those claims belong to later gates.
