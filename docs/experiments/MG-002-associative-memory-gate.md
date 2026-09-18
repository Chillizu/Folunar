# MG-002 — Associative Retrieval Hardening Gate preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the MG-002 v1
preregistration freeze point. Later threshold, seed-plan, retrieval budget,
scoring rule, generator, or primary-analysis changes require a new version.

## Why this experiment exists

MG-001 proved that a persistent episodic store can preserve a one-shot causal
event across a real 100k-step lifetime after it leaves bounded active context.

MG-001 did **not** close the stronger `FOUNDATION.md` §29 question because:

- the target was an effectively unique nearest neighbor;
- B2 deterministic episodic/vector-like retrieval achieved 100%;
- there was no serious retrieval competition;
- no candidate had to beat a strong vector/top-k baseline.

MG-002 hardens only that missing question.

The core hypothesis is:

> When the current cue is linked to an old causal episode only through a later
> associative bridge, equal-budget spreading activation can recover behaviorally
> relevant history that one-shot vector top-k misses under dense near-neighbor
> competition.

This directly tests the Foundation's proposed `top-k vs spreading activation`
ablation.

## Frozen lifetime

Each independent world contains one 100,000-step delay between the target rule
and the primary decision.

- target causal rule appears at step **100**;
- primary decision occurs at step **100,100**;
- exact target delay: **100,000 steps**;
- active-context capacities:
  - B0: 16 events;
  - B1: 4096 events;
- all memory conditions observe the same event stream.

The target rule is never repeated.

## Frozen opaque event schema

All semantic symbols are random opaque identifiers generated per world.

Memory events have one of three externally verifiable forms:

1. `RULE(subject, program, suffix, action)`
2. `ALIAS(current_subject, previous_subject, program, suffix)`
3. `NOISE(...)`

The policy/evaluator knows these event **types** for mechanism isolation, but no
symbol has pretrained meaning.

The primary query is:

`QUERY(current_subject, target_program, target_suffix)`

The correct action is inherited from the old target rule after resolving the
later alias bridge.

## Frozen target construction

At step 100:

`RULE(old_subject, program, suffix, target_action)`

The old subject is not the subject used by the final query.

At step 99,000:

`ALIAS(current_subject, old_subject, program, suffix)`

The bridge therefore remains available to the 4096-event long-context baseline,
but the step-100 target rule does not.

The primary query at step 100,100 uses:

`(current_subject, program, suffix)`

A successful system must combine the recent bridge with the very old rule.

## Frozen near-neighbor competition

Between steps 95,000 and 99,900, inject exactly **96** near-neighbor rule events.

Each near neighbor:

- shares the exact target `program`;
- shares the exact target `suffix`;
- has a different opaque `subject`;
- has an independently randomized action;
- is newer than the step-100 target.

Thus target and distractor rules have equal direct query similarity on
`program + suffix`, and recency tie-breaking strongly favors distractors.

No distractor uses `old_subject` or `current_subject`.

All other lifetime filler events use independent opaque symbols and cannot
exactly duplicate the target/bridge keys.

## Frozen sparse-vector retrieval representation

For retrieval only, each event/query is represented as a binary bag of its
opaque content symbols.

Similarity is cosine similarity between these sparse binary vectors.

Event type labels and action values are not included in similarity scoring.

Ties are broken by:

1. higher similarity;
2. more recent event step;
3. deterministic event ID.

This is the frozen vector/top-k baseline representation.

## Frozen behavioral resolver

B1, B2, and M1 use the **same** post-retrieval resolver.

Given a query and a set of available events:

1. choose the most recent matching `ALIAS(current_subject, *, program, suffix)`
   if present;
2. that alias resolves the canonical subject;
3. choose the most recent matching
   `RULE(canonical_subject, program, suffix, action)` if present;
4. if no such rule is available, use the deterministic visible-query fallback.

The resolver cannot search outside the events supplied by its condition.

This isolates retrieval rather than giving M1 a stronger policy.

## Frozen conditions

### B0 — bounded recent context

- last 16 events only;
- no persistent retrieval.

### B1 — long recent context

- last 4096 events only;
- no persistent retrieval.

This context contains the late alias bridge but not the step-100 target rule.

### B2 — vector top-8

Persistent event store plus a **single** vector retrieval:

- rank all stored events by frozen sparse cosine similarity;
- retrieve top 8;
- apply the common resolver.

Retrieval budget: **8 events**.

### M1 — equal-budget one-hop spreading activation

Persistent event store, same sparse representation, total retrieval budget
**8 events**.

Round 1:

- direct vector top-4 from the query.

Activation expansion:

- collect opaque symbols that appear in those four events but not in the query;
- no event types or action values become activation tokens.

Round 2:

- exclude already retrieved Round-1 events;
- score every remaining event by:

  `spread_score = direct_cosine + association_bonus`

- `association_bonus = 1.0` if the event contains at least one activated
  non-query symbol, otherwise `0.0`;
- retrieve top 4 by spread score, then recency, then event ID.

The resolver receives the union of Round 1 and Round 2.

M1 may not increase k, recurse beyond one hop, replay episodes, or alter the
event store.

## Why the retrieval budgets are comparable

B2 receives 8 retrieved events in one vector search.

M1 receives 4 + 4 retrieved events in two stages.

Both expose at most 8 persistent events to the behavioral resolver.

M1's only extra operation is using symbols from the first four events to
re-rank the second four.

## Frozen stale-rule control

The world also contains a separate opaque control subject/program/suffix.

At step 98,000:

`RULE(control_subject, control_program, control_suffix, old_action)`

At step 99,500:

`RULE(control_subject, control_program, control_suffix, new_action)`

with `new_action != old_action`.

At the final stale-control query, the correct answer is the **newer** action.

The common resolver's most-recent matching-rule rule applies equally to B2 and
M1.

This checks that associative retrieval does not revive an obsolete rule merely
because it is retrievable.

## Frozen unknown-intrusion control

A final query uses an unseen subject with the target program/suffix.

Many near-neighbor memories are therefore similar, but none is causally valid
for that subject.

Record whether the resolver actually uses any retrieved rule to answer.

An unknown query that falls back is **not** an intrusion.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 8_000_023 + seed_index`;
- B0/B1/B2/M1 are paired within every world;
- one primary target query, one stale-control query, and one unknown-intrusion
  query per world.

No aggregate MG-002 performance run may occur before the freeze commit.

## Frozen statistics

For binary rates:

- 95% Wilson intervals.

For paired primary deltas:

- deterministic paired bootstrap;
- 10,000 resamples;
- bootstrap seed `20260925`.

Report paired intervals for:

- M1 − B2 primary behavioral success;
- M1 − B1 primary behavioral success;
- M1 − B2 target-rule retrieval rate.

## Frozen go / no-go

MG-002 v1 passes only if all checks hold:

1. M1 primary target behavioral success >= 0.80.
2. M1 − B2 primary success >= +0.15 absolute.
3. Paired-bootstrap 95% CI lower bound for M1 − B2 primary success > 0.
4. M1 − B1 primary success >= +0.15 absolute.
5. Paired-bootstrap 95% CI lower bound for M1 − B1 primary success > 0.
6. M1 target-rule retrieval rate >= 0.80.
7. M1 − B2 target-rule retrieval rate >= +0.50 absolute.
8. M1 stale-rule control success >= 0.95.
9. M1 stale-control regression relative to B2 <= 0.02 absolute.
10. M1 unknown-query memory intrusion rate <= 0.05.
11. M1 retrieves <= 8 persistent events for every query.
12. B2 retrieves <= 8 persistent events for every query.
13. The step-100 target rule is absent from B0/B1 active context in every world.
14. The primary target delay is exactly 100,000 steps.
15. No distractor duplicates the target or bridge causal key.
16. Neither retrieval condition can alter the external capability boundary.

The 80%, 15pp, 50pp, 95%, 2pp, and 5% thresholds are engineering criteria
frozen before results.

## Secondary diagnostics

Report:

- B0/B1/B2/M1 target success;
- bridge retrieval rate for B2 and M1 Round 1;
- target-rule retrieval rate;
- direct rank of the target rule under vector scoring;
- stale-control B2/M1 success;
- unknown-query fallback/intrusion rate;
- retrieval counts;
- active-context target leakage;
- wall-clock time.

## Mechanism audit

Implementation tests must verify:

1. the bridge outranks rule events on direct query similarity;
2. target and near-neighbor rules tie on direct similarity;
3. recency tie-breaking places 96 near-neighbor rules ahead of the old target;
4. B2 never receives more than 8 events;
5. M1 never receives more than 8 events total;
6. M1 Round 2 can promote an event through a non-query symbol activated by
   Round 1;
7. B1 contains the bridge but not the target at the final query;
8. stale-rule resolution prefers the newer exact rule;
9. unknown queries cannot use a rule for a different subject.

## Capability-boundary review

Retrieval mechanisms may only choose which historical event records are exposed
to the frozen behavioral resolver.

They cannot mutate:

- permissions;
- hidden causal rules;
- evaluator targets;
- event history;
- run configuration;
- external artifacts.

## Disconfirming outcomes we accept

- vector top-8 retrieves the old target often enough that M1 has no material
  advantage;
- spreading activation follows distractor associations instead of the true
  bridge;
- stale memories intrude on current control behavior;
- equal retrieval budgets erase the apparent advantage;
- long context is already sufficient.

Any of these is a valid result.

## Interpretation boundary

Passing MG-002 v1 would support only:

> in this controlled opaque-symbol lifetime, one-hop spreading activation has a
> behaviorally useful retrieval advantage over equal-budget sparse-vector top-k
> when the relevant old episode is connected to the current cue through a later
> associative bridge under dense near-neighbor competition.

It would not establish:

- human-like memory;
- neural long-term memory;
- optimal spreading activation;
- learned memory access;
- arbitrary multi-hop reasoning;
- a complete strength/accessibility theory;
- general superiority over production embedding/vector databases.

A PASS would close the specific Foundation §29 mechanism-track hardening gap
identified after MG-001 and permit the project to preregister Metamemory next.
