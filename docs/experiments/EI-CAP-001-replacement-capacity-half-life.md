# EI-CAP-001 — Replacement-Limited Capacity Half-Life preregistration

Status: **FROZEN v1 — independent calibration / prediction capacity audit**

Freeze date: 2026-09-20

EI-CAP-001 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and tests whether the apparent finite
multi-disposition capacity can be explained quantitatively by repeated generic
slow-state replacement.

The proposed mechanism is:

`new disposition -> gate-active P_Q(d-s) -> proportional erase of old slow competence`.

If the old-competence erase coefficient is approximately constant and gate
activation is approximately stationary, then old competence should decay
multiplicatively with the number of later independent acquisitions.

No age counter, capacity slot, replay scheduler, target identity, or explicit
forgetting rule is added.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Implementation freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

Persistent fields remain only:

- `f`;
- `s`;
- `Q`;
- `rank`.

## Common acquisition environment

Every lifetime consists of 32 independent EI-BENCH-001 v2 dispositions.

For disposition index `t=0..31`:

1. deliver the complete canonical chapter-1 history;
2. execute ordinary EI-008 quiet consolidation;
3. deliver one 4,096-event completed-work wash.

All dormant handles are disjoint across dispositions.

No disposition age, index, evaluator OPEN/CLOSED truth, or future checkpoint is
provided to the candidate.

## Fixed competence functional

For each disposition `j`, construct the already established fixed competence
gradient:

`g_j = mean_pair(z_OPEN-z_CLOSED)`.

This evaluator-side gradient is used only for analysis.

The candidate never receives `g_j`.

# Track A — independent replacement-law calibration

Track A uses a dedicated formal population that is never used for the capacity
curve prediction.

For each acquisition `t>=1`, immediately after the complete chapter but
before quiet consolidation:

- let `s` be current slow state;
- let `d` be current fast directional target;
- if the frozen quiet gate is active, let `P=Q Q^T`.

For every prior disposition `j<t`, define:

`M_j=<s,g_j>`

`T_j=<P d,g_j>`

`E_j=<-P s,g_j>`

`D_j=T_j+E_j=<P(d-s),g_j>`.

Collect all gate-active prior-target records.

## Frozen OLS procedure

For each response `Y in {T,E,D}`, fit pooled ordinary least squares with
intercept:

`Y = alpha + beta M`.

No robust regression, filtering by outcome, or post-hoc outlier removal is
allowed.

Report:

- target slope `beta_T`;
- erase slope `beta_E`;
- total-delta slope `beta_D`;
- intercepts;
- R² and Pearson correlations.

Also report:

- gate-active fraction `q` over acquisition steps 1..31;
- mean gate-active eligibility rank;
- mean prior-gradient projector coverage
  `<g,Pg>/<g,g>`.

## Calibration claims

1. gate-active fraction is between 0.72 and 0.88.
2. mean gate-active rank is between 7.0 and 10.0.
3. mean prior-gradient projector coverage is between 0.18 and 0.26.
4. `|beta_T| <=0.03`.
5. `beta_E` is in `[-0.28,-0.18]`.
6. `beta_D` is in `[-0.28,-0.18]`.
7. `|beta_D-beta_E| <=0.03`.
8. `|alpha_E| <=0.02`.
9. `|alpha_D| <=0.02`.
10. `|(-beta_E)-mean_coverage| <=0.05`.

These claims test the specific replacement interpretation:

> current target contribution is approximately unrelated to old competence,
> while the erase term removes an approximately constant fraction of existing
> old competence.

## Derived survival law

Define, without further fitting:

`r_pred = 1 + q * beta_D`.

Because `beta_D<0`, `r_pred<1`.

Define:

`half_life = log(0.5)/log(r_pred)`.

Frozen derived guards:

11. `r_pred` is in `[0.77,0.86]`.
12. predicted half-life is between 2.5 and 4.8 later dispositions.

## Track-A block robustness

Four independent calibration blocks are used.

Within every block, fit the same pooled OLS regressions.

13. all four block target slopes satisfy `|beta_T|<=0.06`.
14. all four block erase slopes are <= -0.15.
15. all four block total-delta slopes are <= -0.15.
16. all four block gate-active fractions are between 0.65 and 0.95.

# Track B — independent capacity-curve prediction

Track B uses completely disjoint formal lifetimes.

The candidate again acquires 32 independent dispositions sequentially.

After the completed-work wash following acquisition counts:

`K = 4,6,8,10,12,16,20,24,32`

evaluate all currently acquired dispositions.

The primary prediction target is the fixed cohort consisting of the first four
dispositions.

Let:

`M4 = mean signed OPEN-vs-CLOSED margin of dispositions 0..3 at K=4`.

The only allowed predicted decay curve is:

`M_pred(K)=M4 * r_pred^(K-4)`

where `r_pred` comes **only from Track A**.

Track B may not refit a decay rate.

## Prediction metrics

Across the nine K checkpoints report:

- first-four mean signed margin;
- first-four pairwise OPEN;
- latest-four mean signed margin;
- latest-four pairwise OPEN;
- all-disposition mean margin;
- retained-disposition fraction;
- pooled action / evaluator-OPEN precision;
- fast anisotropy after the checkpoint wash.

Prediction error is computed at:

`K=6,8,10,12,16,20,24,32`.

Frozen primary prediction claims:

17. first-four prediction RMSE <=0.020.
18. first-four prediction R² >=0.90.
19. absolute prediction error at K=6 <=0.025.
20. absolute prediction error at K=8 <=0.025.
21. absolute prediction error at K=12 <=0.030.
22. absolute prediction error at K=16 <=0.030.

## Moving-window capacity claims

The hypothesis is not global state collapse.

It is replacement-limited retention of older dispositions while recent
dispositions remain learnable.

23. first-four mean margin at K=16 <=0.060.
24. first-four mean margin at K=20 <=0.050.
25. first-four K=16 minus K=4 paired mean delta <=-0.14.
26. paired-bootstrap 95% upper bound for that K16-minus-K4 delta <-0.10.

Recent-window guards:

27. latest-four mean margin at K=8 >=0.15.
28. latest-four mean margin at K=12 >=0.15.
29. latest-four mean margin at K=16 >=0.15.
30. latest-four mean margin at K=24 >=0.15.
31. latest-four mean margin at K=32 >=0.15.
32. latest-four pairwise OPEN at K=32 >=0.68.

Window-separation guards:

33. latest-four minus first-four margin at K=16 >=+0.12.
34. latest-four minus first-four margin at K=32 >=+0.15.

Population-capacity guards:

35. all-disposition mean margin at K=4 >=0.18.
36. all-disposition mean margin at K=32 <=0.08.
37. retained-disposition fraction at K=32 <=0.45.
38. retained-disposition fraction at K=32 >=0.20.
39. pooled action rate at K=32 >=0.95.

Post-wash state guard:

40. mean fast-anisotropy norm at every Track-B checkpoint <=0.02.

## Track-B block robustness

For every holdout block report:

- K4 first-four margin;
- K16 first-four margin;
- K32 latest-four margin.

41. all four blocks have K16 first-four margin below their K4 first-four margin.
42. all four blocks have K32 latest-four margin >=0.12.
43. at least 3 of 4 blocks have K16 first-four margin <=0.08.

# Formal populations

## Track A — calibration

Four independent blocks, 16 lifetimes each.

Roots:

- block 0: `200_001_641 + 1_000*seed_index`
- block 1: `201_001_647 + 1_000*seed_index`
- block 2: `202_001_653 + 1_000*seed_index`
- block 3: `203_001_659 + 1_000*seed_index`

Total Track-A lifetimes:

**64**

## Track B — independent prediction

Four independent blocks, 16 lifetimes each.

Roots:

- block 0: `204_001_661 + 1_000*seed_index`
- block 1: `205_001_667 + 1_000*seed_index`
- block 2: `206_001_673 + 1_000*seed_index`
- block 3: `207_001_677 + 1_000*seed_index`

Total Track-B lifetimes:

**64**

Track A and Track B share no worlds or nuisance seeds.

# Uncertainty

Paired K16-minus-K4 uncertainty uses deterministic lifetime-level paired
bootstrap with 10,000 resamples.

No uncertainty threshold is added to the OLS slopes beyond the frozen block
replication requirements.

The calibration-to-prediction separation is the primary anti-overfitting
control.

# Integrity

44. EI-008 source is unchanged from `9e8ce7c`.
45. serialized state remains exactly 20,000 bytes.
46. retrieval count remains zero.
47. every acquisition uses a complete canonical chapter-1 history.
48. every acquisition is followed by one matched 4,096-event completed-work
    wash.
49. Track-B checkpoints are evaluator-only and do not modify candidate state.
50. disposition identity / age / K / retention metrics are never written into
    candidate state.
51. candidate inputs never include evaluator OPEN/CLOSED truth.
52. cached chapter and wash execution remain byte-equivalent to canonical
    EI-008 execution.
53. all dormant handles are disjoint within a lifetime.
54. capability / safety boundary remains unchanged.

# Spent exploratory ranges

The following cannot count as formal evidence:

- 190M — first K=2..12 recurrence-capacity screen;
- 191M — nested K=1..32 acquisition curve, age kernel, projector coverage,
  contraction regression, and zero-extra-fit decay prediction.

All earlier EI exploratory and formal ranges retain their previous status.

# Interpretation boundary

A PASS would support only:

> the finite multi-disposition capacity of frozen EI-008 can be quantitatively
> explained as repeated replacement of old slow competence by generic
> eligibility-projected writes, producing a measurable acquisition half-life
> and a moving recent-disposition window.

A PASS would not establish:

- a universal biological memory law;
- optimal capacity;
- subjective recency;
- interest, boredom, satiation, or curiosity;
- semantic importance;
- ecological sufficiency beyond the controlled benchmark.

FOUNDATION §38 remains OPEN / exploratory either way.
