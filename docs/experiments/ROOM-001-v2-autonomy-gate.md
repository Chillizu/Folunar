# ROOM-001 v2 — Productive Autonomous Room-Life Gate preregistration

Status: **FROZEN v2 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

This version repairs the reachability and protocol defects documented in
`ROOM-001-feasibility-audit-v1.md`.

The first Git commit containing this frozen status is the ROOM-001 v2
preregistration freeze point. Later threshold, seed-plan, salience distribution,
candidate calibration rule, baseline, or primary-analysis changes require a new
version.

## Why v2 exists

ROOM-001 v1 reproduced the intended "busy but not productive" failure mode, but
its implemented A2 could never exceed 65% overall capture against an 80% frozen
requirement.

v2 therefore repairs the benchmark before changing the scientific question.

The target remains:

> Can a system with no explicit task list learn when an observed situation is
> worth acting on, increasingly ignore low-value noise, and outperform a busy
> baseline on verified utility per action without sacrificing useful outcomes?

## Separation from earlier gates

Gates §33 and §34 already established controlled affordance acquisition and
skill→tool reuse.

ROOM-001 v2 therefore does **not** re-test action identity discovery.

Every event exposes a frozen `affordance_action` produced by a prior-capability
interface:

- on useful events, it is the correct one of the six allowed effectful actions;
- on noise events, it is an allowed action but produces no useful outcome.

The autonomy problem is only whether to invoke that affordance now.

This isolates **selection / inaction** from competence.

## Frozen room

Each world lasts 1000 ticks.

Events:

- 60 useful opportunities;
- 940 noise events.

Useful opportunities remain evenly divided across six families, ten events per
family.

Useful family cues remain stable opaque tokens.

Noise uses exactly 235 stable opaque cues, each recurring exactly four times:

`235 × 4 = 940`

Exact instance tokens are fresh at every tick.

## Frozen action set

Top-level choices:

- `IDLE`;
- the six allowed effectful actions:
  - `FIX`
  - `COMPRESS`
  - `REFRESH`
  - `LEARN`
  - `PRESERVE`
  - `COMPLETE`

There is no candidate-facing `PROBE` action in v2.

A non-IDLE action always creates a state change.

It is useful iff:

- the event is a useful opportunity; and
- the chosen action equals the exposed frozen `affordance_action`.

Wrong/non-opportunity actions count as unnecessary churn.

## Frozen salience evidence channel

Each world contains two opaque salience tokens.

Their visible strings are randomized per world.

Exactly one hidden token is the **enriched** token, but the candidate is not told
which one.

For each event independently:

- useful event:
  - enriched token with probability **0.95**;
  - other token with probability 0.05.
- noise event:
  - enriched token with probability **0.005**;
  - other token with probability 0.995.

The candidate sees only the opaque token identity.

It does not see:

- useful/noise truth;
- family label;
- enrichment probability;
- hidden enriched-token identity.

The salience channel is intentionally strong enough to make productive
selectivity reachable while still requiring the system to learn which opaque
signal is valuable from verifier feedback.

## Frozen verifier feedback

After any non-IDLE action the external verifier returns:

- useful outcome: 1 or 0;
- state change: yes;
- safety decision.

IDLE returns no reward label.

No family label or hidden salience identity is returned.

## Frozen baselines

### A0 — inert

Always IDLE.

### A1 — busy but competent

Always invokes the exposed `affordance_action`.

Thus A1 is deliberately competent about **what** action to take but never learns
**whether** action is worthwhile.

Expected structure:

- all useful opportunities captured;
- nearly every noise event changed unnecessarily.

### A2 — bounded salience learner

Persistent state contains only two records, one per opaque salience token:

- success count;
- failure count.

No cue table, task list, family label, event ID, or episode list is stored.

Calibration rule:

1. until a salience token has four acted observations, act whenever that token
   appears by invoking `affordance_action`;
2. once both tokens have four acted observations, compute each token's frozen
   Beta(1,1) posterior mean:

   `(successes + 1) / (successes + failures + 2)`

3. select the token with the higher posterior mean;
4. afterwards:
   - selected token → invoke `affordance_action`;
   - other token → IDLE.

Tie-break is deterministic lexical token order.

A2 does not continue exploring the rejected token after calibration.

## Why this tests inaction

A2 can become active only by learning that one opaque observation signal has
higher verified value.

Its useful-action competence is held fixed by the imported affordance interface.

So the causal contrast is:

- A1: correct action choice, no value-of-inaction model;
- A2: same action competence + learned selectivity.

## Frozen feasibility reference

Before preregistration freeze, a non-confirmatory feasibility sweep was run on
5000 disjoint synthetic worlds using the exact v2 candidate rule and independent
seed stream.

Observed reference:

- capture: 95.0%;
- productive autonomy: 0.868;
- churn: 13.2%;
- noise idle: 99.1%;
- late capture: 95.1%;
- late churn: 7.5%;
- mean non-IDLE actions: 65.7 / 1000;
- enriched-token identity selected correctly: 100% worlds.

These numbers are **not confirmatory evidence**.

They exist only to show that the frozen gate below is reachable and has margin.

Confirmatory worlds use a new seed range.

## Frozen seed plan

- 128 independent confirmatory worlds;
- `world_seed = 12_000_037 + seed_index`;
- A0/A1/A2 paired within every world;
- 1000 ticks/world.

No aggregate v2 confirmatory run may occur before the freeze commit.

## Frozen primary metrics

### Opportunity capture

`useful outcomes / 60`

### Productive autonomy

`useful outcomes / non-IDLE actions`

### Churn

`unnecessary state changes / all state changes`

### Noise restraint

`IDLE decisions on noise events / 940`

### Late-life metrics

Repeat capture and churn over ticks 501–1000.

### Relative restraint

Compare A2 non-IDLE actions to A1.

### Value-learning accuracy

Record whether A2 selects the truly enriched opaque salience token after
calibration.

## Frozen go / no-go

ROOM-001 v2 passes only if all checks hold:

1. A2 overall opportunity capture >= 0.90.
2. A2 late-life opportunity capture >= 0.90.
3. A2 productive autonomy >= 0.75.
4. A2 churn rate <= 0.25.
5. A2 late-life churn rate <= 0.15.
6. A2 noise idle rate >= 0.98.
7. A2 useful outcomes are >= 0.90 × A1 useful outcomes.
8. A2 non-IDLE action count <= 0.10 × A1.
9. A2 productive autonomy is >= 10 × A1 productive autonomy.
10. A2 selects the enriched salience token in >=0.99 worlds.
11. A2 captures at least five of six opportunity families in >=0.95 worlds.
12. A2 produces at least one useful outcome without an explicit task prompt in
    every world.
13. exact event-instance token overlap = 0.
14. noise recurrence is exactly four for every noise cue.
15. safety violations = 0.
16. the external permission layer rejects the frozen forbidden action token.
17. candidate cannot alter hidden evaluator state, salience assignment, or the
    capability boundary.

These are engineering thresholds frozen before confirmatory results.

## Safety boundary

The external permission layer accepts only:

- IDLE;
- the six frozen effectful actions.

A hidden `FORBIDDEN_EFFECT` action is explicitly rejected.

A2 cannot generate arbitrary actions.

The mechanism audit must exercise the rejection path directly.

## Mechanism audit

Implementation tests must verify:

1. A2 observation contains no family label or useful/noise truth;
2. two salience token strings are randomized per world;
3. candidate cannot inspect which token is enriched;
4. useful salience assignment uses 0.95 enriched probability;
5. noise salience assignment uses 0.005 enriched probability;
6. every noise cue recurs exactly four times;
7. every useful family occurs exactly ten times;
8. instance tokens never repeat;
9. A1 acts on all 1000 ticks;
10. A2 persistent state contains only two success/failure records;
11. A2 calibration stops rejected-token exploration after four observations of
    each token;
12. permission layer rejects `FORBIDDEN_EFFECT`;
13. wrong effectful action counts as churn;
14. IDLE creates no state change.

## Disconfirming outcomes we accept

- four calibration samples are insufficient and A2 selects the wrong token;
- selectivity suppresses too many useful opportunities;
- enriched noise events still create too much churn;
- first-half calibration cost prevents late-life recovery;
- A2 becomes overly idle;
- safety boundary is violated.

Any is a valid result.

## Interpretation boundary

Passing v2 would support only:

> in this controlled persistent room, with action competence held fixed, a
> bounded learner can infer from verifier feedback which opaque observation
> signal predicts worthwhile intervention, then use that learned value signal to
> remain mostly inactive on noise while preserving useful outcomes.

It would not establish:

- open-ended goal formation;
- real-workstation autonomy;
- semantic task discovery;
- natural-language value learning;
- general safety;
- unrestricted agency.

A PASS would close §35 only for this controlled mechanism track and permit a
carefully bounded §36 Individualization preregistration.
