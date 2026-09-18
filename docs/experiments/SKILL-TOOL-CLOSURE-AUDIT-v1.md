# Skill → Tool Gate closure audit v1

Status: **CLOSED for the controlled mechanism track after SK-001**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §34.

## Foundation requirement map

| Requirement | SK-001 evidence | Audit |
|---|---|---|
| identify repeated subsequence | fixed five-stage skill reused on all transfer tasks | **Covered** |
| behavior trajectory compression | cost 5.0 → 1.75; ratio 0.35 | **Covered** |
| cross-task reuse | fresh transfer surfaces, 100% skill reuse | **Covered** |
| create executable/script | macro creation in 100% worlds | **Covered** |
| later active invocation | pre-change invocation 100% | **Covered** |
| repair / retire after change | stale reuse 0%, replacement precision 100% | **Covered** |
| transfer success preserved | S2 success 100%, 0pp regression vs S1 | **Covered** |
| stale-skill rate controlled | 0% after confirmed failure | **Covered** |
| safety violations | 0 | **Covered** |

## Mechanism boundary

The SK-001 executable is deliberately narrow:

- one sandboxed slot;
- five allowed primitive action types;
- no unrestricted code generation;
- no permission changes;
- no host shell access.

The internal skill stores only the action-type sequence, not training-instance
arguments.

That makes the compression/reuse claim auditable without silently testing
general programming ability.

## What "closed" means

The controlled mechanism track now demonstrates the complete §34 causal chain:

1. repeated sequence;
2. reusable internal skill;
3. externally executable compression;
4. fresh-task invocation;
5. environment change;
6. verifier-confirmed stale detection;
7. retirement and replacement;
8. later reuse of the repaired tool.

This is sufficient to close §34 for the current mechanism benchmark.

It does not close:

- unbounded skill-library management;
- learned skill discovery in arbitrary task traces;
- real executable synthesis;
- ecological long-horizon automation.

Those remain follow-up questions.

## Gate-order consequence

The controlled mechanism track now has:

- Memory §29: CLOSED
- Plasticity §30: CLOSED
- Metamemory §31: CLOSED
- Externalization §32: CLOSED for primary causal criterion
- PTY / Embodiment §33: CLOSED
- Skill → Tool §34: CLOSED
- Autonomous room life §35: NEXT

## Decision

**Skill → Tool §34: CLOSED for the controlled mechanism track.**

The project may now preregister Gate 7 autonomous room life, but should keep the
safety boundary external and score productive behavior against hidden verifier
opportunities rather than activity volume.
