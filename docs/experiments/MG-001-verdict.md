# MG-001 v1 — post-run verdict

Date: 2026-09-18  
Preregistration freeze: `6b6fb35`  
Implementation under test: `eef5a9d`  
Run: `runs/mg001-confirmatory-v1`

## Verdict

**The frozen v1 numeric checks pass, but the Folunar Memory Gate is NOT
established.**

MG-001 v1 is retained as a successful **baseline/substrate characterization**
and as a negative result about the benchmark design. It is not evidence that a
Folunar memory mechanism exceeds the Foundation-level baseline requirement.

The distinction matters:

- the v1 preregistration defined B2 deterministic episodic retrieval as the
  candidate whose numeric checks could pass;
- `FOUNDATION.md` §29 gives the stronger research direction: at 100k delay,
  the mechanism should remain meaningfully better than long-context /
  vector-retrieval baselines;
- therefore v1's own criterion is insufficient to close the Foundation Memory
  Gate, even though it was honestly frozen before the run and its checks pass.

The preregistration is not rewritten after seeing the result. This verdict
records the mismatch instead.

## Frozen run results

128 independent worlds were run at each delay; B0/B1/B2 shared seeds within
each delay.

| Delay | B0 bounded-16 | B1 bounded-64 | B2 episodic top-1 | B2 Δ vs best recent |
|---:|---:|---:|---:|---:|
| 100 | 0.508 | 0.508 | 1.000 | +0.492 |
| 1,000 | 0.500 | 0.500 | 1.000 | +0.500 |
| 10,000 | 0.531 | 0.531 | 1.000 | +0.469 |
| 100,000 | 0.539 | 0.539 | 1.000 | +0.461 |

At 100,000 steps:

- B0: 69/128, Wilson 95% CI `[0.453, 0.623]`;
- B1: 69/128, Wilson 95% CI `[0.453, 0.623]`;
- B2: 128/128, Wilson 95% CI `[0.971, 1.000]`;
- paired-bootstrap 95% CI for B2 Δ: `[0.375, 0.547]`;
- B2 false-memory intrusions: 0/128;
- target exposure absent from every active-context window: yes.

The run produced 1,536 trial rows and 1,536 schema-v2 verifier trace events.
The full generated artifacts remain under `runs/` and are intentionally not
committed.

## What the result does establish

1. The P0 event-sourced substrate can reproduce a long-horizon deterministic
   experiment with explicit code revision, seed derivation, configuration,
   verifier outcome, and bounded-context checks.
2. The randomized surface-symbol world behaves as intended: no pretrained
   knowledge is needed to solve the mechanism track.
3. Once the one-shot target event leaves active context, B0/B1 fall to
   chance-like behavior.
4. A persistent exact episodic record can causally alter a decision 100,000
   generated environment events later without putting the original event back
   into recent context until retrieval time.
5. The experiment runner can execute the Foundation's requested 100k-scale
   lifetime rather than replacing the delay with a synthetic index jump.

These are useful infrastructure/baseline facts, not a claim of developmental
intelligence.

## Why this does NOT close the Memory Gate

### 1. B2 is itself the retrieval baseline

Foundation §29 says the meaningful Memory Gate should survive comparison with a
long-context / vector-retrieval baseline. B2 is the v1 deterministic episodic
top-1 retrieval baseline. Showing B2 > B0/B1 therefore establishes that
retrieval works, not that a Folunar memory mechanism beats retrieval.

### 2. Retrieval competition is too easy

The v1 generator guarantees that the target event is the only event that
simultaneously matches the target program and suffix. B2 scores those fields
most strongly, so the correct target is an effectively unique nearest neighbor.

The observed `R_B2 = 1.0` therefore does not demonstrate robust memory under
conflicting, stale, or structurally ambiguous traces.

### 3. B0 and B1 are behaviorally equivalent here

After the target event leaves both windows, no later event contains information
that helps distinguish the dangerous target option. Both baselines therefore
use the same deterministic uninformed fallback, so increasing recent context
from 16 to 64 cannot help on this task.

B1 verifies the bounded-context plumbing, but v1 does not meaningfully measure
the value of a larger bounded context.

### 4. No plasticity claim exists

B2 stores exact events and retrieves one. There is no deployment-time change to
a learned policy, fast neural state, update rule, habit, or procedure. Calling
this "learning" in the Plasticity-Gate sense would violate the Foundation.

## Research-design negative result

MG-001 v1 exposed a useful failure mode:

> A long delay alone does not make a hard lifetime-memory benchmark. If the
> retrieval key remains uniquely identifying, 100,000 distractor steps can
> still reduce to exact lookup.

This is analogous to the old PEDA lesson that a nominally interesting mechanism
can collapse into perfect-memory navigation when the environment is too easy.

The next benchmark must increase **memory interference / ambiguity**, not merely
make the lifetime longer.

## Required next step

Do **not** add fast weights, replay, learned plasticity, personality, or
autonomy yet.

The next Memory-Gate slice should harden the benchmark while keeping B2 as a
frozen baseline. In particular it should introduce versioned/conflicting/stale
causal episodes and retrieval ambiguity so that:

- exact surface overlap is not an oracle;
- current validity must be inferred from temporal/causal evidence;
- a stronger memory mechanism has something real to beat;
- B0/B1/B2 remain unchanged reference conditions wherever possible.

A new preregistration version/experiment must be frozen before running those
results. MG-001 v1 stays immutable as historical evidence.
