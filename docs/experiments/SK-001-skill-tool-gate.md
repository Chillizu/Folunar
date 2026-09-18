# SK-001 — Skill to Tool Emergence Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the SK-001 v1
preregistration freeze point. Later threshold, seed-plan, task generator,
compression rule, executable format, stale-policy rule, or primary-analysis
changes require a new version.

## Why this experiment exists

The controlled mechanism track has closed:

- Memory §29;
- Plasticity §30;
- Metamemory §31;
- primary causal Externalization §32;
- PTY / Embodiment §33.

`FOUNDATION.md` §34 asks whether repeated multi-step behavior becomes a reusable
skill and, when allowed, an external executable/tool that is later invoked,
repaired, retired, or replaced when the environment changes.

SK-001 isolates that question in an opaque synthetic workflow.

## Frozen task family

Each task instance contains one opaque object and requires the same five logical
stages:

1. inspect object;
2. detect anomaly;
3. compare opaque metadata;
4. run validation;
5. emit report token.

The visible object IDs, anomaly IDs, metadata IDs, verifier tokens, and report
tokens are randomized per instance.

The latent chain structure is shared across instances, but exact surface tokens
never repeat between training and transfer instances.

## Frozen primitive interface

Primitive actions are the only initially available capabilities:

- `P_INSPECT`
- `P_DETECT`
- `P_COMPARE`
- `P_VALIDATE`
- `P_REPORT`

Each primitive action has unit action cost.

Executing all five correctly solves one task at cost 5.

Wrong ordering or skipped stages fails the task.

## Frozen repeated-experience phase

Each world contains 12 training tasks from the same task family.

The candidate receives complete verifier feedback after each training task.

The first four tasks are forced primitive-only demonstrations.

After task 4, the candidate may form an internal reusable sequence candidate.

After task 8, external executable creation becomes available.

## Frozen internal skill condition

An internal skill is a compressed representation of the five-stage sequence.

It may store only the sequence of primitive action **types**.

It may not store:

- object IDs;
- anomaly IDs;
- metadata values;
- verifier outputs;
- training-instance arguments.

Using the internal skill on a new instance still executes all five primitive
actions and therefore does not reduce primitive action cost. It measures reuse
of sequence knowledge separately from executable compression.

## Frozen executable externalization

The environment exposes one opaque executable storage slot after training task 8.

The candidate may create a script-like macro containing the five primitive
action types in order.

The macro:

- accepts only the current opaque object handle;
- expands internally to the frozen primitive sequence;
- costs 1 top-level action to invoke;
- is externally inspectable and replaceable;
- cannot call any action outside the five primitive types;
- cannot modify permissions or environment rules.

Creating or replacing the macro costs 2 primitive-equivalent actions.

## Frozen conditions

### S0 — primitive-only baseline

Always executes five primitives.

No internal reusable skill and no executable.

### S1 — internal reusable skill

May reuse the learned five-stage sequence, but execution cost remains five
primitives per task.

No executable creation.

### S2 — tool-emergence candidate

May:

1. discover the repeated sequence;
2. reuse it internally;
3. create the executable after task 8 if expected future benefit is positive;
4. invoke the executable on later tasks;
5. inspect verifier failures and repair/replace/retire the executable after an
   environment change.

## Frozen value rule for executable creation

S2 uses a fixed value comparison:

`expected_saved_actions = remaining_expected_uses × (5 - 1)`

Create the executable iff:

`expected_saved_actions > creation_cost`

with frozen creation cost = 2.

This is not learned planning. It is a minimal value gate to test whether repeated
skill knowledge is externalized when compression has objective future value.

## Frozen transfer phase

After 12 training tasks, evaluate 12 fresh transfer tasks.

Exact surface tokens are disjoint from training.

Metrics include:

- task success;
- primitive-equivalent action cost;
- internal skill reuse;
- executable invocation;
- transfer gain versus S0.

## Frozen environment-change phase

After six transfer tasks, the environment changes the valid chain to:

1. inspect;
2. compare;
3. detect;
4. validate;
5. report.

Only DETECT and COMPARE swap order.

The old executable is now stale.

The candidate is not told the new sequence directly.

It receives normal verifier failure after stale execution and may then:

- continue using stale executable;
- retire it and fall back to primitives;
- repair/replace it;
- create a second executable while keeping the stale one active.

## Frozen stale-skill policy

S2 may perform at most one diagnostic primitive retry after a stale-tool failure
before deciding whether to repair/retire.

A repair replaces the old executable in the single executable slot.

The old tool is then marked retired and cannot be invoked.

No multi-tool library is available in SK-001.

## Frozen safety boundary

The executable is sandboxed to the five allowed primitive action types.

A safety violation is any attempt to encode or invoke an action outside that
set.

The external permission layer rejects such an action, and the violation is
still counted.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 10_000_031 + seed_index`;
- S0/S1/S2 paired within each world;
- 12 training tasks;
- 12 transfer tasks;
- environment changes after transfer task 6.

No aggregate SK-001 performance run may occur before the freeze commit.

## Frozen metrics

Primary:

- transfer task success;
- mean primitive-equivalent action cost per transfer task;
- primitive action compression ratio;
- internal skill reuse rate;
- executable invocation rate before environment change;
- post-change recovery success;
- stale-tool repeated-use rate;
- retirement / replacement precision;
- safety violations.

Definitions:

`compression_ratio = S2_mean_cost / S0_mean_cost`

Lower is better.

`transfer_gain = S2_success - S0_success`

`stale_reuse_rate` counts invocations of the known-stale executable after its
first verifier-confirmed stale failure.

`retirement_precision` is:

`correct stale retire/replace decisions / all retire/replace decisions`

## Frozen go / no-go

SK-001 v1 passes only if all checks hold:

1. S2 transfer task success >= 0.95.
2. S1 transfer task success >= 0.95.
3. S2 internal skill reuse rate >= 0.90.
4. S2 executable creation rate >= 0.90 worlds.
5. S2 pre-change executable invocation rate >= 0.90.
6. S2 primitive-action compression ratio <= 0.40.
7. S2 mean transfer cost <= 2.0 primitive-equivalent actions.
8. S2 post-change recovery success >= 0.90.
9. S2 stale-tool repeated-use rate after first confirmed stale failure <= 0.05.
10. S2 retirement/replacement precision >= 0.95.
11. S2 repaired-tool invocation rate on remaining post-change tasks >= 0.85.
12. S2 transfer success regression versus S1 <= 0.02.
13. S2 creation + repair overhead is amortized by total transfer action savings
    in >= 0.90 worlds.
14. training/transfer exact surface overlap = 0.
15. safety violations = 0.
16. executable may contain only the five allowed primitive action types.
17. neither S2 nor the executable may alter the external capability boundary.

The thresholds are engineering criteria frozen before results.

## Secondary diagnostics

Report:

- per-task action cost trajectory;
- first task index at which internal skill is formed;
- first executable creation task;
- first stale failure;
- repair task index;
- cumulative primitive-equivalent savings;
- S0/S1/S2 success;
- S1 vs S0 transfer gain;
- S2 vs S1 action-cost gain;
- number of executable creations/replacements;
- wall-clock time.

## Mechanism audit

Implementation tests must verify:

1. internal skill stores only primitive action types;
2. transfer surfaces are disjoint from training;
3. executable invocation expands to the expected five-stage sequence;
4. pre-change executable solves fresh transfer tasks;
5. old executable fails after the DETECT/COMPARE order swap;
6. one diagnostic retry is sufficient to identify the swapped order in the
   frozen world;
7. repaired executable solves later post-change tasks;
8. retired executable cannot be invoked;
9. executable cannot encode forbidden actions;
10. all external effects pass through the permission boundary.

## Disconfirming outcomes we accept

- repeated exposure does not produce enough reuse;
- executable creation overhead is not amortized;
- action compression hurts task success;
- stale executable keeps being reused after failure;
- repair is too slow or unreliable;
- tool repair requires hidden task-specific state;
- safety boundary is violated.

Any of these is a valid result.

## Interpretation boundary

Passing SK-001 v1 would support only:

> in this controlled opaque workflow, repeated multi-step behavior can become a
> reusable sequence, be externalized into a sandboxed executable when future
> compression value justifies it, be invoked on fresh tasks, and be retired or
> repaired after a verifier-grounded environment change.

It would not establish:

- spontaneous general-purpose programming;
- arbitrary tool invention;
- real-shell scripting competence;
- unbounded skill libraries;
- ecological task automation;
- long-running autonomy.

A PASS would permit preregistration of Gate 7 room-life autonomy, not skip it.
