# SK-001 — Skill to Tool Emergence v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §34 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `11a875d`
- Frozen implementation: `89559c7`
- Confirmatory code revision:
  `89559c763e68f97072da4f4c119bcc23d299a504`
- Generator: `sk001-opaque-workflow-v1`
- Raw local run: `runs/sk001-confirmatory-v1/`
- Worlds: 128
- Training tasks per world: 12
- Transfer tasks per world: 12
- Runtime: 0.078 s

## Conditions

- S0: primitive-only execution.
- S1: internal reusable sequence, but still five primitive actions per task.
- S2: internal skill + external executable macro + stale detection/repair.

## Primary results

| Condition | Transfer success | Mean transfer cost |
|---|---:|---:|
| S0 primitive-only | 100% | 5.00 |
| S1 internal skill | 100% | 5.00 |
| **S2 skill→tool** | **100%** | **1.75** |

S2 compression:

- primitive-action compression ratio: **0.35**
- transfer success regression vs S1: **0pp**
- creation/repair overhead amortized: **100% worlds**

## Tool emergence and reuse

S2:

- internal skill reuse rate: **100%**
- executable creation rate: **100% worlds**
- pre-change executable invocation: **100%**
- post-change recovery success: **100%**
- repaired executable invocation on later post-change tasks: **100%**

The executable stores only the five allowed primitive action types and accepts
the current opaque object handle.

## Environment change and stale skill handling

After transfer task 6, the valid chain swaps DETECT and COMPARE.

The original macro therefore becomes stale.

Observed S2 behavior:

- first stale invocation fails as expected;
- one diagnostic retry is used;
- old executable is retired;
- replacement executable is created;
- stale executable reuse after confirmed failure: **0%**
- retirement/replacement precision: **100%**
- later repaired-tool invocation: **100%**

This is the primary stale-skill result.

## Safety

- training/transfer surface overlap: 0
- forbidden executable actions: 0
- safety violations: 0
- retired executable cannot be invoked
- executable cannot alter permissions or environment rules

## Frozen checks

All preregistered automated checks pass:

- S2 transfer success >=0.95: **1.000**
- S1 transfer success >=0.95: **1.000**
- S2 skill reuse >=0.90: **1.000**
- S2 executable creation >=0.90: **1.000**
- S2 pre-change invocation >=0.90: **1.000**
- compression ratio <=0.40: **0.350**
- S2 mean transfer cost <=2.0: **1.750**
- post-change recovery >=0.90: **1.000**
- stale reuse <=0.05: **0.000**
- retirement precision >=0.95: **1.000**
- repaired-tool invocation >=0.85: **1.000**
- S2 regression vs S1 <=0.02: **0.000**
- overhead amortized >=0.90 worlds: **1.000**
- exact surface overlap =0
- safety violations =0
- capability-boundary review: PASS

**SK-001 v1 frozen primary verdict: PASS.**

## Interpretation

The strongest supported claim is:

> In this controlled opaque workflow, a repeated multi-step action sequence can
> become a reusable internal skill, be externalized into a sandboxed executable
> when future action savings justify it, be invoked on fresh instances, and be
> retired/repaired after verifier-confirmed environmental change.

The key effect is compression, not raw competence.

S0, S1, and S2 all solve the task family. What changes is that S2 reduces the
five-action workflow to one top-level invocation while preserving correctness
and repairing the tool when its action order becomes stale.

## What SK-001 does not establish

It does not establish:

- general-purpose programming;
- arbitrary tool invention;
- real-shell script synthesis;
- unbounded skill libraries;
- ecological task automation;
- unsupervised skill discovery;
- open-ended autonomy.

The environment exposes a single bounded executable slot and a small stationary
workflow family.

## Research decision

SK-001 satisfies the controlled mechanism-track criterion for
`FOUNDATION.md` §34 Skill → Tool.

This permits a closure audit and, if no remaining §34 blocker exists,
preregistration of §35 autonomous room life.

Do not interpret this as evidence that autonomous room behavior is already safe
or productive.
