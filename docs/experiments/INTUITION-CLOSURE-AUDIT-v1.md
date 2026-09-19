# Slow-thinking → Intuition closure audit v1

Status: **CLOSED for the controlled mechanism track after INT-001**

Audit date: 2026-09-19

Normative source: `FOUNDATION.md` §37.

## Requirement map

| Foundation requirement | INT-001 evidence | Audit |
|---|---|---|
| no separate fast/slow models | one recurrent decision function | **Covered** |
| no router | no routing path exists | **Covered** |
| same recurrent/plastic dynamics | identical equation before/after life | **Covered** |
| internal recurrent steps measured | 10.30 → 6.82 | **Covered** |
| active-context tokens measured | 10.30 → 6.82 | **Covered** |
| retrieval measured | always 0 | **Covered** |
| wall-clock recorded | 1.23s → 0.83s aggregate decision time | **Covered** |
| competence preserved/increased | 86.4% → 96.9% | **Covered** |
| learned-state causal control | reset restores ~10.40 steps | **Covered** |
| unseen transfer | zero lifetime/late feature overlap | **Covered** |

## Mechanism boundary

The only persistent learned state is the unchanged 40-byte PG-005 S3 state.

The recurrent computation path is fixed:

1. receive one noisy micro-evidence sample;
2. add the frozen plastic-state drift term;
3. test the same stopping threshold;
4. repeat if needed.

Learning changes Φ, not the algorithm.

There is no explicit shortcut representation.

## What "closed" means

For the controlled mechanism track, INT-001 demonstrates:

1. early competent-but-expensive deliberation;
2. repeated verified lifetime experience;
3. formation of a transferable plastic disposition;
4. improved unseen-task accuracy;
5. lower recurrent-step and active-token cost;
6. unchanged recurrent/stopping algorithm;
7. loss of the speed-up after learned-state reset.

That is sufficient to close the §37 mechanism hypothesis.

## Gate order

- Memory §29: CLOSED
- Plasticity §30: CLOSED
- Metamemory §31: CLOSED
- Externalization §32: CLOSED for primary causal criterion
- PTY / Embodiment §33: CLOSED
- Skill → Tool §34: CLOSED
- Autonomous room life §35: CLOSED
- Individualization §36: CLOSED
- Slow-thinking → intuition §37: **CLOSED**
- Simple-law / emergent-interest hypothesis §38: **OPEN / exploratory**

## Decision

Do not treat §38 as the next routine engineering gate.

Its central risk is circularity: if an explicit curiosity reward, idle-explore
prompt, goal generator, or interest score causes repeated attention, the
"interest" was authored.

Any §38 experiment should therefore begin with a falsifiability audit and
negative controls before a candidate mechanism is frozen.
