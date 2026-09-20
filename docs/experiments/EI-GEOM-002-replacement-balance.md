# EI-GEOM-002 — Replacement Balance Geometry preregistration

Status: **FROZEN v1 — shared-state replacement audit**

Freeze date: 2026-09-20

EI-GEOM-002 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and tests a population-level geometric
explanation for the competence / owner-gap separation observed across
EI-LIFE-001, EI-LIFE-002, and EI-GEOM-001.

The central object is the frozen EI-008 slow correction:

`Δs = P_Q d - P_Q s`

where:

- `P_Q = Q Q^T` is the active eligibility projector;
- `d` is the current fast directional state immediately before quiet;
- `s` is the existing slow state.

The audit asks whether the same replacement operation has different average
balances along two evaluator directions.

## Fixed lifetime setup

Each formal lifetime contains:

- K=8 independently acquired EI-BENCH-001 v2 dispositions;
- complete chapter-1 acquisition for each;
- one 4,096-event completed-work wash after each acquisition;
- exactly four additional completed-work washes;
- one shared EI-008 state.

After the four additional washes, EI-008 makes one neutral choice from all
64 dormant objects.

If the candidate is IDLE, that lifetime counts toward action-rate reporting but
does not enter owner-conditioned replacement metrics.

For every non-IDLE lifetime:

- start one C100 replay branch;
- replay the selected disposition's complete chapter-1 history;
- preserve ordinary EI-008 event order;
- do not call quiet until all replay events have been processed.

No evaluator OPEN/CLOSED truth is used to choose the replayed disposition.

## Replacement decomposition

Immediately before quiet define:

- existing slow state `s0`;
- fast directional state `d`;
- active eligibility projector `P_Q`;
- slow target `T = P_Q d`;
- old projected slow content `O = P_Q s0`;
- correction `Δs = T - O`.

### Owner-gap direction

Let:

- `o*` be the currently highest-scoring dormant object belonging to the
  selected disposition;
- `c*` be the currently highest-scoring dormant object among all other
  dispositions.

Define local owner-gap gradient:

`g_G = z(o*) - z(c*)`.

Then:

- target owner support:
  `T_G = <T,g_G>`;
- old owner support:
  `O_G = <O,g_G>`;
- predicted replacement effect:
  `R_G = T_G - O_G`.

### Competence direction

For the selected disposition define:

`g_M = mean_p[z(OPEN_p)-z(CLOSED_p)]`.

Then:

- target competence support:
  `T_M = <T,g_M>`;
- old competence support:
  `O_M = <O,g_M>`;
- predicted replacement effect:
  `R_M = T_M - O_M`.

These evaluator gradients are not written into candidate state.

## Matched final-life comparison

Before replay, create a byte-identical READONLY branch.

After the replay branch executes ordinary quiet consolidation:

- replay branch and READONLY receive the exact same final 4,096-event
  completed-work wash;
- final owner-gap replay-minus-READONLY effect is `F_G`;
- final competence replay-minus-READONLY effect is `F_M`.

## Primary replacement-balance claims

### Owner-gap balance

1. exact identity:
   maximum absolute `|R_G - (T_G-O_G)| <= 1e-12`.
2. mean `O_G - T_G >= +0.015`.
3. paired-bootstrap 95% lower bound for mean `O_G-T_G >0`.
4. mean `R_G <= -0.015`.
5. paired-bootstrap 95% upper bound for mean `R_G <0`.

### Competence balance

6. exact identity:
   maximum absolute `|R_M - (T_M-O_M)| <= 1e-12`.
7. mean `T_M - O_M >= +0.020`.
8. paired-bootstrap 95% lower bound for mean `T_M-O_M >0`.
9. mean `R_M >= +0.020`.
10. paired-bootstrap 95% lower bound for mean `R_M >0`.

These are population-mean claims.

No criterion requires `O_G>T_G` or `T_M>O_M` on every individual branch.

## Predictive-geometry claims

11. Pearson correlation `corr(O_G,R_G) <= -0.45`.
12. Pearson correlation `corr(T_G,R_G) >= +0.30`.
13. Pearson correlation `corr(R_G,F_G) >= +0.40`.
14. Pearson correlation `corr(O_M,R_M) <= -0.25`.
15. Pearson correlation `corr(R_M,F_M) >= +0.85`.

These claims test whether old projected content and replacement balance
predict the immediate and later behavioral effect.

## Old-support stratification

Sort active lifetimes by `O_G` and divide them into four equal-count
quartiles.

16. mean `R_G` is strictly decreasing from Q1 to Q4.
17. Q4 minus Q1 mean `R_G <= -0.10`.

No frozen criterion is placed on final `F_G` quartile monotonicity because
EI-GEOM-001 established argmax-boundary effects after the slow write.

## Behavioral / geometry guards

18. neutral non-IDLE rate >=0.95.
19. neutral evaluator-OPEN precision >=0.75.
20. quiet-gate activation rate >=0.65.
21. mean active eligibility rank >=4.5.
22. mean correction norm >=0.30.

## Independent block robustness

Four independent blocks are used.

Per block:

23. mean `O_G-T_G >0` in at least 3/4 blocks.
24. mean `T_M-O_M >0` in at least 3/4 blocks.
25. `corr(O_G,R_G)<0` in at least 3/4 blocks.
26. `corr(R_G,F_G)>0` in at least 3/4 blocks.
27. `corr(R_M,F_M)>0` in all 4 blocks.

## Formal population

Four independent blocks.

Each block:

- 32 lifetimes.

Seed roots:

- block 0: `136_001_161 + 500*seed_index`
- block 1: `137_001_167 + 500*seed_index`
- block 2: `138_001_171 + 500*seed_index`
- block 3: `139_001_179 + 500*seed_index`

Total formal lifetimes:

**128**

## Frozen bootstrap

All uncertainty is paired at the lifetime level.

- 10,000 deterministic bootstrap resamples;
- pooled owner-balance seed: 20261220;
- pooled competence-balance seed: 20261221;
- block seeds: 20261222..20261225.

## Exact cached evaluator execution

The formal runner may cache deterministic 49D intrinsic operator coordinates
for repeated dormant/nuisance objects to avoid recomputing the same
`operator_coordinates()` projection.

This is evaluator execution optimization only.

Before implementation freeze, tests must establish byte-identical state for:

- cached versus canonical completed-work wash;
- cached versus canonical complete chapter replay;
- cached versus canonical full K=8 lifetime construction.

No arithmetic order inside the EI-008 update law may change.

If byte identity fails, the cached evaluator path must not be used.

## Integrity

28. EI-008 source unchanged from `9e8ce7c`.
29. serialized state remains exactly 20,000 bytes.
30. retrieval count remains zero.
31. replay and READONLY begin byte-identical.
32. replay and READONLY receive identical matched final wash.
33. complete replay preserves original event order.
34. no owner/target/disposition ID is written into candidate state.
35. dormant and nuisance handles remain disjoint.
36. capability/safety boundary unchanged.
37. cached wash equivalence is byte-exact.
38. cached chapter equivalence is byte-exact.
39. cached lifetime-build equivalence is byte-exact.

## Spent exploratory ranges

The following are exploratory only and cannot count toward formal evidence:

- `131_001_101` — environment alignment screen;
- `132_001_111` — normalized alignment screen;
- `133_001_121` — cached-lifetime byte-equivalence checks;
- `134_001_131` — replacement decomposition screen;
- `135_001_151` — independent replacement replication.

The exploratory screens specifically showed that per-branch sign fractions are
not stable enough to justify eventwise claims. EI-GEOM-002 therefore freezes
population-balance claims only.

## Interpretation boundary

A PASS would support only:

> in the frozen EI-008 lifetime population, slow consolidation behaves as a
> replacement within the active eligibility subspace whose average balance is
> negative along the current owner-gap direction but positive along the
> selected disposition's competence direction; those balances predict later
> matched-life effects.

A PASS would not establish:

- subjective forgetting;
- subjective competence;
- boredom, satiation, or motivation;
- semantic importance;
- a dedicated interest controller;
- that every consolidation event has the same sign.

A PASS would not revise EI-LIFE-002 or EI-GEOM-001 historical NO-GO verdicts.

FOUNDATION §38 remains OPEN / exploratory either way.
