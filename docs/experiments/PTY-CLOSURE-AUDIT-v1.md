# PTY / Embodiment Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after PTY-001**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §14–§16 and §33.

## Requirement map

| Requirement | PTY-001 evidence | Audit |
|---|---|---|
| explicit schema comparison | A receives exact mapping | **Covered** |
| raw PTY-only condition | B sees only opaque executable/verbs + byte interface | **Covered** |
| unseen executable | names and verb/effect tokens randomized per world | **Covered** |
| probes-to-affordance | B mean 7.289, maps all in 100% worlds | **Covered** |
| unseen-tool success | B 100% vs B0 11.9% | **Covered** |
| action-effect prediction | B 100% joint effect+latency | **Covered** |
| self-causality accuracy | B 100% combined | **Covered** |
| background vs self-caused separation | 4608 same-effect/wrong-time distractors; B 100% | **Covered** |
| no-action spontaneous events | B NONE judgment 100% | **Covered** |
| accept schema if raw fails | raw did not fail in this benchmark | **Resolved for current mechanism world** |

## Why this is more than "the tool happened to work"

B is not given the affordance map.

Before evaluation it must probe raw actions and construct a compact observed
verb→effect/latency relation.

A no-learning raw condition remains near chance on the actual tool objective:

- B0 unseen-tool success: 11.9%;
- B learned: 100%.

The performance difference is therefore caused by interaction-based affordance
acquisition, not merely exposure to the executable token.

## Minimal body-schema evidence

The candidate also predicts the consequence of its own action before observing
it.

In causal-attribution windows, background processes can emit the same effect
token at a different time. The learned raw condition still identifies the
self-caused event correctly.

That is a minimal computational body/self-causality result:

`action trace + learned effect/latency → causal attribution`

It is not a claim about subjective embodiment.

## Important boundaries

PTY-001 is synthetic.

Open questions include:

- nonstationary executables;
- multi-step interactive processes;
- malformed/partial output;
- interrupts and long-running process control;
- real shell quoting/streaming;
- ecological transfer to Linux;
- competing executables;
- whether affordance maps themselves should be plastic and forgettable.

These do not block the current mechanism-track §33 claim.

## Gate-order consequence

The controlled mechanism track now has:

- **Memory §29: CLOSED**
- **Plasticity §30: CLOSED**
- **Metamemory §31: CLOSED**
- **Externalization §32: CLOSED for primary causal criterion**
- **PTY / Embodiment §33: CLOSED**
- **Skill → Tool §34: NEXT**

## Decision

**PTY / Embodiment Gate §33: CLOSED for the controlled mechanism track.**

The next main-line gate should test whether repeated multi-step behavior becomes
compressed, transferred, externalized into a reusable executable structure, and
maintained when stale.
