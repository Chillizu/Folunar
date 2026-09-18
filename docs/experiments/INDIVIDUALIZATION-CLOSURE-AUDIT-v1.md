# Individualization Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after IND-001**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §36.

## Requirement map

| Foundation requirement | IND-001 evidence | Audit |
|---|---|---|
| identical initial cores | A/B payloads byte-identical in 128/128 worlds | **Covered** |
| different long-term lives | distinct 80-example lifetime relations | **Covered** |
| same unseen environment | same 64 probe observations fed to both clones | **Covered** |
| no differentiating prompt | clone/life identity absent from observation/state | **Covered** |
| stable behavior difference | 66.3% same-input disagreement | **Covered** |
| history-explainable difference | A/B align 90.3%/90.9% with own life relation | **Covered** |
| not shell/profile artifact | reset→0% disagreement; state swap→100% signature swap | **Covered** |
| remains adaptable | common readaptation reaches 90.7%/91.0% | **Covered** |
| convergence under shared later life | post-readaptation disagreement 5.9% | **Covered** |

## Why this is not a profile test

No explicit individual profile is persisted.

The only persistent state is the same four-float S3 matrix and update counter
used before the Individualization gate.

The strongest causal controls are:

- reset removes the difference;
- swapping only those 40 bytes swaps the behavior signature.

Therefore the measured difference is carried by learned developmental state,
not by identity metadata.

## What "closed" means

The controlled mechanism track now demonstrates:

1. identical initial condition;
2. divergent lived experience;
3. persistent state divergence;
4. stable same-input behavior divergence;
5. causal dependence on learned state;
6. retained capacity to readapt and reconverge.

That is sufficient to close §36 at the controlled mechanism level.

It does not establish human-like personality or selfhood.

## Gate order

- Memory §29: CLOSED
- Plasticity §30: CLOSED
- Metamemory §31: CLOSED
- Externalization §32: CLOSED for primary causal criterion
- PTY / Embodiment §33: CLOSED
- Skill → Tool §34: CLOSED
- Autonomous room life §35: CLOSED
- Individualization §36: **CLOSED**
- Slow-thinking → intuition §37: NEXT

## Decision

Proceed next to a preregistered §37 experiment testing whether repeated
expensive deliberation can become a cheaper learned shortcut while preserving
accuracy and transfer, without directly installing the shortcut.
