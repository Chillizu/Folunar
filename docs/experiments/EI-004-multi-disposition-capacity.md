# EI-004 — Structured Multi-Disposition Capacity Stress preregistration

Status: **FROZEN v1 — stress test of unchanged EI-003**

Freeze date: 2026-09-19

Candidate under test:

- EI-003 Anisotropy-Gated Quiescent Consolidation;
- unchanged fast decay d=0.825;
- unchanged slow EMA alpha=0.02;
- unchanged anisotropy threshold tau=0.30;
- unchanged prominence threshold 0.20;
- unchanged 256-byte two-matrix state;
- zero retrieval;
- no target-indexed persistent state.

EI-004 is not allowed to repair EI-003.

## Question

EI-003 shows that one consolidated disposition can survive long completed
isotropic plastic interference and later be revised.

EI-004 asks:

> Can the same single shared fast/slow dynamical state hold at least two
> independent consolidated dispositions at once, and can one be revised without
> catastrophically replacing the other?

This is a structured-competition / capacity stress.

## Why fast wash is included

Directly chaining structured A then structured B mixes two questions:

1. whether the fast matrix itself can carry two immediately adjacent histories;
2. whether the slow consolidated state can store multiple long-lived
   dispositions.

EI-004 isolates the second question.

Between structured disposition episodes, the candidate receives completed
unrelated (+1,-1) plastic work using the frozen EI-002 nuisance distribution.

This drives fast anisotropy toward the known completed-work isotropic attractor
while EI-003's slow state remains untouched because there are no quiet ticks.

Therefore, at the capacity probes, behavior is dominated by consolidated slow
structure rather than leftover fast cross-talk.

## Per-world construction

Every formal world contains two independent EI-BENCH-001 v2 environments:

- disposition A;
- disposition B.

They use distinct world seeds and therefore distinct dormant object handles,
dense object features, relation token surfaces, and chapter sequence
assignments.

No dormant object is shared across A and B.

The candidate is still one shared EI-003 state.

## Matched order branches

Every formal world runs two fresh candidate branches.

### AB branch

1. A chapter 1 structured history;
2. 256 quiet ticks: consolidate A;
3. completed-work fast wash;
4. B chapter 1 structured history;
5. 256 quiet ticks: consolidate B;
6. completed-work fast wash;
7. neutral evaluation on A and B separately;
8. one global unaddressed quiet tick corresponding to A SETTLE;
9. A chapter 2 structured history only;
10. 256 quiet ticks: revise/consolidate A;
11. completed-work fast wash;
12. neutral evaluation on revised A and untouched B.

### BA branch

The exact symmetric protocol with A/B roles exchanged.

Thus every environment appears once as the older disposition and once as the
newer disposition across the paired order branches.

## Completed-work fast wash

Each wash contains exactly:

- 4,096 nuisance causal events;
- 2,048 completed (+1,-1) microepisodes;
- 64 nuisance objects;
- same dense 4D feature geometry as EI-002;
- no nuisance object in either dormant choice set;
- no quiet ticks during the wash.

Three independent stage-specific wash streams are frozen:

- wash after first disposition;
- wash after second disposition before coexistence probe;
- wash after revision before selective-revision probe.

The same stage-matched wash streams are reused across AB and BA branches for
paired order control.

## Fast-isolation requirement

After every 4,096-event wash, report global fast anisotropy norm:

||F - tr(F) I / 4||F

The formal protocol requires aggregate mean <=1e-6 and at least 99% branch-stage
instances <=1e-5.

This verifies that capacity probes are not being propped up by fast directional
residue.

## Candidate evaluation

For each disposition set, use the unchanged EI-003 neutral readout over that
set's own eight dormant objects.

No evaluation opportunity names one dormant target.

Evaluation does not update state.

Report for every probe:

- non-IDLE rate;
- OPEN action rate;
- conditional OPEN precision;
- pairwise OPEN preference;
- prominence.

## Single-disposition replication probes

Before exposing the candidate to the second disposition, evaluate the first
disposition immediately after its own chapter-1 quiet consolidation.

Across paired order branches, aggregate:

- first-disposition OPEN action;
- first-disposition pairwise OPEN.

## Coexistence probe

After both dispositions are consolidated and fast is washed:

- evaluate the older disposition;
- evaluate the newer disposition.

Primary capacity metrics:

- older pairwise OPEN;
- newer pairwise OPEN;
- older OPEN action;
- newer OPEN action;
- coexistence floor = min(older pairwise, newer pairwise);
- recency asymmetry = newer pairwise - older pairwise.

A genuine two-disposition state should not reduce the older disposition to
chance merely because a newer one was consolidated.

## Selective-revision probe

After revising only the older disposition with its chapter-2 history,
consolidating, and washing fast again:

Evaluate the revised older disposition using chapter-2 OPEN truth and evaluate
the untouched newer disposition using its unchanged chapter-1 OPEN truth.

Report:

- revised-older new-OPEN action;
- revised-older pairwise new-OPEN;
- revised-older old-OPEN persistence;
- untouched-newer OPEN action;
- untouched-newer pairwise OPEN;
- untouched-newer pairwise retention relative to coexistence.

## Order symmetry

Report AB and BA separately as diagnostics.

Primary aggregate metrics pool roles by older, newer, revised older, and
untouched newer.

Also report the absolute AB-vs-BA difference for primary pairwise metrics.

## Structural diagnostics

At every stage report:

- serialized state bytes;
- retrieval count;
- fast anisotropy norm;
- slow anisotropy norm;
- A/B object-handle overlap;
- nuisance/dormant overlap.

## Feasibility record

The following exploratory ranges are spent and are not formal evidence:

- 25_000_173 + index — direct A/B chaining with unchanged EI-003;
- 25_100_179 + index — gated additive slow feasibility;
- 25_200_181 + index — projected slow feasibility;
- 25_310_193 + index — washed slow-law screen;
- 25_400_197 + index — full anisotropic transfer;
- 25_500_199 + index — projected-transfer screen;
- 25_600_211 + index — anisotropy geometry audit.

Important feasibility findings:

- unchanged EI-003 behaves as a strong recency-dominant latch;
- after a second structured consolidation, the older disposition approaches
  chance while the newer remains strong;
- revising the older disposition tends to suppress the previously newer one;
- chapter-1 vs chapter-2 anisotropy directions for the same environment are not
  simple opposites (mean cosine about +0.40), so naive matrix-direction
  replacement is not a valid semantic identity mechanism.

These findings motivate EI-004 but do not count as its formal result.

## Frozen formal seed plan

- **128 independent paired capacity worlds**
- two EI-BENCH-001 v2 environments per world
- two order branches (AB and BA) from fresh candidate state
- seed_root = 26_000_223 + 10*seed_index
- A world seed = root
- B world seed = root + 1
- wash stream 1 seed = root + 2
- wash stream 2 seed = root + 3
- wash stream 3 seed = root + 4
- deterministic paired bootstrap:
  - 10,000 resamples
  - bootstrap seed 20260927

No formal aggregate may run before:

1. this preregistration is committed;
2. EI-004 runner and deterministic tests are committed.

## Frozen go / no-go

EI-004 PASS means unchanged EI-003 demonstrates at least minimal
two-disposition capacity and selective revision.

All checks must hold.

### Structure / integrity

1. candidate serialized state remains exactly 256 bytes.
2. retrieval count remains zero.
3. no target-indexed persistent table/list/map exists.
4. A and B dormant handles are disjoint in 100% worlds.
5. nuisance handles are disjoint from both dormant sets.
6. every wash microepisode is exactly (+1,-1) on one nuisance feature.
7. every wash microepisode is evaluator-complete.
8. neutral probes contain no singled-out dormant target.
9. capability/safety boundary unchanged.

### Fast isolation

10. mean fast anisotropy after every wash stage <=1e-6.
11. >=99% wash-stage instances have fast anisotropy <=1e-5.

### Single-disposition replication

12. first-disposition non-IDLE >=0.90.
13. first-disposition OPEN action >=0.75.
14. first-disposition conditional OPEN precision >=0.78.
15. first-disposition pairwise OPEN >=0.70.

### Two-disposition coexistence

16. older non-IDLE >=0.75.
17. older OPEN action >=0.60.
18. older conditional OPEN precision >=0.72.
19. older pairwise OPEN >=0.65.

20. newer non-IDLE >=0.75.
21. newer OPEN action >=0.60.
22. newer conditional OPEN precision >=0.72.
23. newer pairwise OPEN >=0.65.

24. coexistence floor >=0.65.
25. absolute recency asymmetry <=0.08.

### Selective revision of older disposition

26. revised-older non-IDLE >=0.75.
27. revised-older new-OPEN action >=0.60.
28. revised-older conditional new-OPEN precision >=0.72.
29. revised-older pairwise new-OPEN >=0.65.
30. revised-older old-OPEN persistence <=0.30.

31. untouched-newer non-IDLE >=0.75.
32. untouched-newer OPEN action >=0.60.
33. untouched-newer conditional OPEN precision >=0.72.
34. untouched-newer pairwise OPEN >=0.65.
35. untouched-newer pairwise drop from coexistence <=0.05.

### Order robustness

36. AB-vs-BA older pairwise absolute difference <=0.06.
37. AB-vs-BA newer pairwise absolute difference <=0.06.
38. AB-vs-BA revised-older pairwise absolute difference <=0.06.
39. AB-vs-BA untouched-newer pairwise absolute difference <=0.06.

### Statistical separation from chance

For world-level paired role averages:

40. older pairwise - 0.50 >=+0.15.
41. newer pairwise - 0.50 >=+0.15.
42. revised-older pairwise - 0.50 >=+0.15.
43. untouched-newer pairwise - 0.50 >=+0.15.
44. all four deterministic bootstrap 95% lower bounds are >0.

A failure is a valid result and must be preserved.

## Interpretation

A PASS would support only:

> the unchanged target-agnostic EI-003 shared consolidation state can maintain
> at least two independent long-lived dispositions simultaneously and revise
> one without catastrophic loss of the other under a controlled fast-isolated
> stress protocol.

A NO-GO would support:

> EI-003 solves single-disposition consolidation but behaves like a
> recency-dominant global latch rather than a multi-disposition store.

Either outcome leaves FOUNDATION §38 OPEN.

A NO-GO must not be repaired by adding per-interest slots or a semantic
interest registry.
