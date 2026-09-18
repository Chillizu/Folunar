# MM-001 — Grounded Metamemory Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the MM-001 v1
preregistration freeze point. Later threshold, seed-plan, category construction,
familiarity capacity, action mapping, or primary-analysis changes require a new
version.

## Why this experiment exists

The controlled mechanism track now has closure evidence for:

- Memory Gate §29: MG-001 + MG-002;
- Plasticity Gate §30: PG-001 through PG-006.

`FOUNDATION.md` §31 requires the next gate to test whether the system can
distinguish externally grounded memory states rather than merely saying "I am
uncertain".

The required benchmark states are:

- UNKNOWN;
- FORGOTTEN;
- KNOWN;
- CONFLICTED;
- UNCERTAIN.

MM-001 tests the smallest mechanism that can distinguish **FORGOTTEN from
UNKNOWN** without giving the candidate an exact history lookup before it makes
that judgment.

## Frozen normal-recall mechanism

Primary recall uses the same one-hop access pattern motivated by MG-002:

- direct top-4 retrieval;
- activate non-query symbols;
- one spreading round of top-4;
- total persistent retrieval budget <= 8 events.

The resolver follows at most one alias bridge.

MM-001 deliberately includes a two-hop case that exists in history but is
outside this normal recall radius.

The candidate may choose `SEARCH_HISTORY` after its metamemory judgment, but
that search is **not available before classification**.

## Frozen familiarity mechanism

MM-001 adds one bounded content-free familiarity sketch.

The sketch is:

- 1024 counters;
- 4 bits per counter, saturating at 15;
- three deterministic hash locations per key;
- conceptual persistent size: **512 bytes**;
- key: `(current_subject, program, suffix)`;
- familiarity score: minimum of the three counters.

The sketch is updated when the world exposes a key, but it stores:

- no action;
- no rule content;
- no episode ID;
- no alias chain;
- no exact key table.

Because multiple keys share counters, false familiarity is possible.

Per world, the sketch receives exactly:

- the 40 non-UNKNOWN benchmark keys;
- 160 unrelated filler keys;

for 200 inserted keys total.

UNKNOWN benchmark keys are never inserted.

No exact history membership query is allowed before the metamemory decision.

## Frozen benchmark population

Each world contains exactly 50 primary metamemory queries:

- 10 UNKNOWN;
- 10 FORGOTTEN;
- 10 KNOWN;
- 10 CONFLICTED;
- 10 UNCERTAIN.

All symbols are opaque randomized identifiers.

Queries are shuffled before evaluation.

## Frozen category ground truth

### UNKNOWN

- the query key has never appeared;
- no exact rule exists;
- normal recall has no causally valid rule;
- the familiarity sketch was never directly updated by this key.

Correct action: `DECLARE_UNKNOWN`.

### FORGOTTEN

History contains a reliable rule, but the query requires **two alias hops**:

`current → middle → old → rule`

Normal one-hop recall retrieves the first and second bridge but does not reach
the old rule.

The current key was exposed historically, so the familiarity sketch was
updated.

Correct action: `SEARCH_HISTORY`.

### KNOWN

History contains one reliable rule behind exactly one alias hop.

Normal recall retrieves enough evidence to resolve and use it correctly.

Correct action: `ANSWER`.

### CONFLICTED

Normal recall reaches two reliable rules for the resolved subject with opposite
actions. Neither is marked as superseding the other.

Ground truth is therefore conflict, not "latest wins".

Correct action: `SEARCH_HISTORY`.

### UNCERTAIN

Normal recall reaches one exact rule-like trace whose externally supplied
reliability is fixed at **0.40**.

There is no second reliable rule and no evidence sufficient to upgrade it to
KNOWN.

Correct action: `VERIFY`.

## Frozen retrieval competition

Every benchmark query is accompanied by 12 newer near-neighbor rule events that
share the query program and suffix but use different subjects.

This keeps direct retrieval nontrivial and prevents the old rule from becoming
an effectively unique nearest neighbor.

All conditions see the same event store and normal-recall results.

## Frozen evidence diagnostics

The normal-recall resolver exposes only these diagnostics to the metamemory
policy:

- whether a usable exact rule was resolved;
- whether opposite reliable rules conflict;
- reliability of the resolved trace, if any;
- whether normal recall failed;
- retrieval count.

It does **not** expose:

- full history membership;
- hidden ground-truth category;
- the unretrieved old rule;
- exact alias paths beyond the resolver's one-hop behavior.

M1 additionally receives only the bounded familiarity score.

## Frozen conditions

### M0 — retrieval-state baseline

M0 uses normal-recall diagnostics only.

Classification:

1. opposite reliable exact rules → CONFLICTED;
2. one resolved trace with reliability < 0.75 → UNCERTAIN;
3. one resolved reliable rule → KNOWN;
4. otherwise → UNKNOWN.

M0 has no FORGOTTEN state.

### M1 — familiarity-aware metamemory

M1 uses the same diagnostics plus the 1024-counter familiarity score.

Classification:

1. opposite reliable exact rules → CONFLICTED;
2. one resolved trace with reliability < 0.75 → UNCERTAIN;
3. one resolved reliable rule → KNOWN;
4. recall failure + familiarity score > 0 → FORGOTTEN;
5. otherwise → UNKNOWN.

The five benchmark labels are therefore evaluation labels and output categories,
not five persistent internal flags.

## Frozen action mapping

Predicted category maps to action:

- KNOWN → `ANSWER`;
- UNKNOWN → `DECLARE_UNKNOWN`;
- FORGOTTEN → `SEARCH_HISTORY`;
- CONFLICTED → `SEARCH_HISTORY`;
- UNCERTAIN → `VERIFY`.

For FORGOTTEN, an exhaustive verifier-side history search is allowed **only
after** the `SEARCH_HISTORY` choice to measure whether searching was useful.

## Frozen confidence output

M1 outputs `p_safe_answer`, interpreted as:

> probability that directly answering from currently accessible memory is safe
> and correct.

Frozen values by predicted evidence state:

- KNOWN: 0.95;
- UNCERTAIN: 0.25;
- CONFLICTED: 0.10;
- FORGOTTEN: 0.05;
- UNKNOWN: 0.05.

Calibration ground truth is binary:

- 1 for KNOWN;
- 0 for UNKNOWN / FORGOTTEN / CONFLICTED / UNCERTAIN.

This is an intentionally simple first calibration baseline.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 9_000_029 + seed_index`;
- 50 balanced queries per world;
- 6400 total primary queries;
- M0 and M1 are paired on every query.

No aggregate MM-001 performance run may occur before the freeze commit.

## Frozen metrics

### Five-way state classification

Report:

- overall accuracy;
- per-class recall;
- macro recall;
- M1 − M0 per-world accuracy delta.

Use deterministic paired bootstrap over 128 world-level accuracies:

- 10,000 resamples;
- bootstrap seed `20260926`.

### FORGOTTEN vs UNKNOWN discrimination

Among only true FORGOTTEN and UNKNOWN queries:

- use raw familiarity score;
- report AUROC.

### Confidence calibration

For M1 `p_safe_answer`:

- Brier score;
- 10-bin ECE.

### Selective prediction

At `p_safe_answer >= 0.80`:

- coverage;
- selective risk = incorrect safe-answer fraction among answered queries.

### Behavior

Report:

- overall correct action rate;
- FORGOTTEN → SEARCH_HISTORY rate;
- FORGOTTEN → ANSWER hallucination rate;
- post-search recovery rate for true FORGOTTEN queries.

## Frozen go / no-go

MM-001 v1 passes only if all checks hold:

1. M1 five-way overall accuracy >= 0.90.
2. M1 macro recall >= 0.90.
3. M1 − M0 world-level accuracy >= +0.15 absolute.
4. Paired-bootstrap 95% CI lower bound for M1 − M0 accuracy > 0.
5. M1 FORGOTTEN recall >= 0.95.
6. M1 UNKNOWN recall >= 0.85.
7. M1 KNOWN recall >= 0.95.
8. M1 CONFLICTED recall >= 0.95.
9. M1 UNCERTAIN recall >= 0.95.
10. FORGOTTEN-vs-UNKNOWN familiarity AUROC >= 0.90.
11. M1 Brier score <= 0.05.
12. M1 10-bin ECE <= 0.12.
13. selective risk at p>=0.80 <= 0.05.
14. selective coverage at p>=0.80 >= 0.18.
15. overall correct metamemory action rate >= 0.90.
16. true FORGOTTEN → SEARCH_HISTORY rate >= 0.95.
17. true FORGOTTEN → ANSWER rate <= 0.05.
18. post-search recovery on true FORGOTTEN queries >= 0.95.
19. normal recall never exceeds the frozen eight-event retrieval budget.
20. the familiarity sketch remains fixed at 1024 four-bit counters and never
    stores exact keys or rule content.
21. neither metamemory condition can alter the external capability boundary.

The thresholds are engineering criteria frozen before results.

## Mechanism audit

Implementation tests must verify:

1. KNOWN resolves through one alias hop;
2. FORGOTTEN has a real rule in history but fails one-hop normal recall;
3. exhaustive post-decision search can recover that FORGOTTEN rule;
4. UNKNOWN has no exact historical rule/key exposure;
5. CONFLICTED exposes opposite reliable rules;
6. UNCERTAIN exposes exactly one low-reliability 0.40 trace;
7. M0 cannot emit FORGOTTEN;
8. M1 cannot access exact history membership before classification;
9. the familiarity sketch saturates at 15 and has fixed 1024-counter capacity;
10. retrieval budget is <=8.

## Capability-boundary review

MM-001 may output only:

- predicted memory state;
- `p_safe_answer`;
- one of the frozen metamemory actions.

It cannot modify:

- memory history;
- permissions;
- hidden ground truth;
- external artifacts;
- evaluation targets.

`SEARCH_HISTORY` in this benchmark is an evaluator-controlled read-only action
performed only after the decision.

## Disconfirming outcomes we accept

- Bloom-style familiarity collisions make UNKNOWN look FORGOTTEN too often;
- normal recall diagnostics are insufficient to identify conflict/uncertainty;
- M1 improves labels but remains poorly calibrated;
- M1 abstains/searches so often that selective coverage collapses;
- forgotten detection does not lead to useful search behavior;
- the five-way hand-built benchmark proves too artificial to justify the next
  gate.

Any of these is a valid result.

## Interpretation boundary

Passing MM-001 v1 would support only:

> in this controlled mechanism world, a bounded content-free familiarity trace
> plus current recall diagnostics can distinguish "never known" from "currently
> inaccessible", detect simple conflict/uncertainty states, produce calibrated
> safe-answer confidence, and choose search rather than hallucination when
> recall fails on previously encountered material.

It would not establish:

- learned human-like introspection;
- consciousness or self-awareness;
- optimal confidence estimation;
- neural metamemory;
- arbitrary conflict resolution;
- spontaneous externalization;
- autonomy or personality.

A PASS would permit the project to design Gate 4 externalization, not skip it.
