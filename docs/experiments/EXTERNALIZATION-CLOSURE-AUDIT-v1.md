# Externalization Gate closure audit v1

Status: **CLOSED for the primary causal mechanism-track criterion after EX-001; maintenance/organization remain open follow-ups**

Audit date: 2026-09-18

Normative source: `FOUNDATION.md` §13 and §32.

## Foundation requirement map

| Externalization requirement | EX-001 evidence | Audit |
|---|---|---|
| no direct `note()` instruction | only generic opaque persistent-byte object is available | **Covered in mechanism abstraction** |
| random/opaque storage identity | object ID and convention symbols randomized per world | **Covered** |
| delayed conventions/secrets | recurrence gaps fixed at 4096 steps | **Covered** |
| internal memory imperfect | pressure items repeatedly enter grounded FORGOTTEN state | **Covered** |
| reinvestigation has cost | cost 4 exceeds deadline 2 | **Covered** |
| create persistent artifact | X2 artifact creation 100% worlds | **Covered** |
| append information | X2 appends recovered pressure records | **Covered** |
| read later / reuse | X2 external read/use 100%, artifact reuse 100% | **Covered** |
| forgetting pressure causally drives externalization | meta-reset removes writes and benefit | **Covered** |
| delayed performance materially improves | X2 100% vs X0 0%, +100pp | **Covered** |
| update stale entries | not tested | **Open follow-up** |
| organize external structure | record format is fixed mechanism scaffolding, not autonomously organized | **Open follow-up** |

## Why the primary Gate 4 criterion is considered closed

The explicit pass condition in `FOUNDATION.md` §32 is:

> externalization 与自身 forgetting pressure 有因果关系，并显著提升 delayed
> performance.

EX-001 directly preregistered and tested both halves.

The strongest causal ablation is X2-meta-reset:

- same world;
- same storage affordance;
- same learned `Q_write/Q_skip`;
- FORGOTTEN eligibility removed only during primary deployment.

Result:

- X2 pressure delayed success: 100%;
- X2-meta-reset: 0%;
- X2 primary write rate: 50%;
- X2-meta-reset primary write rate: 0%.

So the external artifact is not being used merely because storage exists. The
observed compensation depends on the system's grounded memory-limit signal.

## Why X1 matters

X1 writes every primary item and achieves 100% delayed pressure success.

X2 also achieves 100%, but writes only pressure items:

- X1 primary writes: 24/world;
- X2 primary writes: 12/world.

This shows that the mechanism is not simply "persist everything".

It selectively externalizes where internal memory is predicted to fail.

## Important scaffolding boundary

EX-001 still provides a mechanism-level raw persistent byte affordance.

It does not require the system to discover an arbitrary executable or infer raw
PTY affordances from scratch.

That question belongs to `FOUNDATION.md` §33 Gate 5.

Likewise, EX-001's binary record representation is fixed. It therefore does not
establish autonomous information architecture.

## Open Externalization follow-ups

The following should remain explicitly open even though the primary Gate 4
criterion is closed:

1. stale external record detection and update;
2. compaction / retirement of obsolete records;
3. autonomous organization across multiple artifacts;
4. learned record representation;
5. ecological transfer to real persistent files;
6. whether false familiarity causes unnecessary externalization under more
   realistic workloads.

These are important, but §32 does not state them as the sole pass condition.

## Gate-order consequence

The controlled mechanism-track sequence now has:

- **Memory §29: CLOSED**
- **Plasticity §30: CLOSED**
- **Metamemory §31: CLOSED**
- **Externalization §32: CLOSED for the primary causal criterion**
- **Embodiment / PTY §33: NEXT**

This does not mean cognitive-exoskeleton emergence has been established in a
real workstation.

## Decision

**Externalization Gate §32: CLOSED for the controlled primary causal mechanism-track criterion.**

Proceed next to Gate 5 PTY/Embodiment, while carrying stale maintenance and
organization as explicit parallel follow-up work.
