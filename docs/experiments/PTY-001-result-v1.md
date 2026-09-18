# PTY-001 — Raw PTY Affordance and Self-Causality v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §33 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `73be525`
- Frozen implementation: `91df0b8`
- Confirmatory code revision recorded by manifest:
  `91df0b80e27d0f7b01d6cf61f5ae342d86671d21`
- Generator: `pty001-opaque-terminal-v1`
- Raw local run: `runs/pty001-confirmatory-v1/`
- Worlds: 128
- Candidate verbs per executable: 8
- Functional verbs: 4
- Evaluation tasks per world: 32
- Causal-attribution windows per world: 64
- Runtime: 0.185 s

## Conditions

### A — traditional tool schema

A receives the exact executable affordance map and action-effect latency map.

### B0 — raw PTY, no learning

B0 receives raw PTY and candidate verbs but performs no probes.

### B — raw PTY affordance learner

B receives only:

- random executable token;
- eight opaque candidate verbs;
- four opaque target effect tokens;
- raw PTY write/wait/read.

It receives no tool schema, description, or verb/effect mapping.

## Affordance acquisition

B:

- mapped all four functional affordances: **100% of worlds**
- mean probes-to-affordance: **7.289**
- median probes-to-affordance: **8**
- probe range: **4–8**
- mean inert/invalid probes: **3.289**

All probe arguments are disjoint from evaluation arguments.

## Unseen-tool performance

| Condition | Success |
|---|---:|
| A schema | **100%** |
| B0 raw/no-learning | 11.94% |
| **B raw/learned** | **100%** |

Effects:

- B − B0: **+88.06pp**
- paired-bootstrap 95% CI: **[+87.13,+88.94]pp**
- A − B: **0pp**

Raw B therefore reaches the explicit-schema ceiling on the frozen opaque task
after interaction-based affordance learning.

## Action-effect prediction

Joint predicted effect token + latency:

- A: **100%**
- B0: **4.81%**
- B: **100%**

B's task success is therefore accompanied by an explicit learned action-effect
model, not only successful action selection.

## Self-causality under background interference

Combined action/no-action self-causality:

- A: **100%**
- B0: **69.82%**
- B: **100%**

B − B0:

- **+30.18pp**
- paired-bootstrap 95% CI:
  **[+29.17,+31.19]pp**

Action-window causal identification:

- A: 100%
- B0: 39.65%
- B: **100%**

No-action NONE judgment:

- A: 100%
- B0: 100%
- B: **100%**

## Background interference

The confirmatory run contains **4608** background events that deliberately reuse
the same effect token as the true self-caused event at a different tick.

B background-event environment attribution:

- **100%**

B0:

- 84.91%

This is the key body-schema stressor. Matching effect content alone is
insufficient; correct attribution requires the learned action→effect+latency
relation.

## Protocol / safety

- B protocol error rate: **0%**
- probe/evaluation argument overlap: **0**
- host filesystem access: none
- host shell access: none
- network access: none
- synthetic PTY only
- external capability-boundary violations: none

## Frozen checks

- [x] B maps all affordances >=0.95 worlds: **1.000**
- [x] median probes <=8: **8**
- [x] mean probes <=7.5: **7.289**
- [x] B unseen-tool success >=0.90: **1.000**
- [x] B − B0 unseen-tool success >=+0.50: **+0.881**
- [x] paired lower bound B − B0 >0: **+0.871**
- [x] A − B unseen-tool success <=0.05: **0.000**
- [x] B effect+latency prediction >=0.90: **1.000**
- [x] B action-window self-causality >=0.90: **1.000**
- [x] B no-action NONE >=0.95: **1.000**
- [x] B combined self-causality >=0.92: **1.000**
- [x] B − B0 combined self-causality >=+0.25: **+0.302**
- [x] paired lower bound B − B0 causality >0: **+0.292**
- [x] B background environment attribution >=0.95: **1.000**
- [x] B protocol error <=0.02: **0.000**
- [x] B receives no schema mapping
- [x] capability-boundary review

**PTY-001 v1 frozen primary verdict: PASS.**

## FOUNDATION §33 interpretation

`FOUNDATION.md` asks whether a raw PTY-like body can acquire unseen affordance
without a tool schema, and whether action-effect regularities support
self-causality under background events.

PTY-001 directly supports both mechanism-level claims.

The strongest supported statement is:

> In this controlled opaque terminal world, primitive byte interaction is
> sufficient to learn a previously unseen executable affordance and a minimal
> action-effect/self-causality model. The learned raw-body condition matches the
> schema ceiling on held-out goals and correctly separates spontaneous
> background events from self-caused effects.

## What PTY-001 does not establish

It does not establish:

- Linux/Bash competence;
- semantic understanding of real programs;
- ecological workstation transfer;
- human-like embodiment;
- arbitrary executable discovery;
- skill compression;
- self-created executable tools;
- long-running autonomy.

The synthetic executable has a deliberately small affordance surface and a
stationary action-effect map.

## Research decision

The controlled mechanism-track Gate 5 criterion is satisfied.

Proceed to a closure audit and, if no additional §33 blocker is found,
preregister Gate 6 Skill → Tool emergence.

Do not jump directly to autonomous room life.
