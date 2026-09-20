# EI-CAP-002 — Affine Slow-Capacity Prediction preregistration

Status: **FROZEN v1 — independent affine-law calibration and slow-state holdout prediction**

Freeze date: 2026-09-20

EI-CAP-002 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and repairs the sole EI-CAP-001 v1
measurement failure by predicting the quantity that the replacement law
actually governs:

`M_j=<s,g_j>`.

Behavioral signed margin is retained only as a secondary evaluator-side
validation after additional completed-work washes remove residual fast state.

## Historical constraint

EI-CAP-001 v1 remains a **53/54 NO-GO**.

Its failed checkpoint fast-anisotropy guard is not weakened or reinterpreted.

EI-CAP-002 uses entirely fresh formal seeds.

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

## Common 32-disposition acquisition life

Each lifetime contains 32 independent EI-BENCH-001 v2 dispositions.

For each disposition `t=0..31`:

1. deliver its complete canonical chapter-1 history;
2. execute ordinary EI-008 quiet consolidation;
3. deliver one 4,096-event completed-work wash.

Dormant handles are disjoint within a lifetime.

No disposition age, K, evaluator truth, retention score, or future checkpoint
is supplied to the candidate.

## Fixed competence gradient

For every disposition `j`, define evaluator-side:

`g_j = mean_pair(z_OPEN-z_CLOSED)`.

The primary slow competence is:

`M_j=<s,g_j>`.

The candidate never receives `g_j`.

# Track A — affine replacement-law calibration

Track A uses a dedicated formal population disjoint from Track B.

Immediately after each complete chapter `t>=1`, before quiet consolidation,
if the frozen quiet gate is active:

`P=Q Q^T`

and for every prior disposition `j<t` record:

`M_j=<s,g_j>`

`T_j=<P d,g_j>`

`E_j=<-P s,g_j>`

`D_j=T_j+E_j=<P(d-s),g_j>`.

Fit pooled OLS with intercept:

`Y=alpha+beta M`

for `Y in {T,E,D}`.

No target filtering, robust-regression substitution, clipping, or outlier
removal is allowed.

Report pooled and per-block:

- gate-active fraction `q`;
- mean gate-active eligibility rank;
- mean prior-gradient projector coverage;
- target slope/intercept;
- erase slope/intercept;
- total-delta slope/intercept.

## Calibration claims

1. gate-active fraction is in `[0.72,0.88]`.
2. mean gate-active rank is in `[7.0,10.0]`.
3. mean prior-gradient coverage is in `[0.18,0.26]`.
4. `|beta_T|<=0.03`.
5. `beta_E in [-0.28,-0.18]`.
6. `beta_D in [-0.28,-0.18]`.
7. `|beta_D-beta_E|<=0.03`.
8. `|alpha_T|<=0.01`.
9. `alpha_D in [0.0,0.008]`.
10. `|alpha_E|<=0.01`.
11. `|(-beta_E)-mean_coverage|<=0.05`.

## Derived affine capacity law

Define without Track-B fitting:

`R = 1 + q*beta_D`

`C = q*alpha_D`.

The predicted cohort recurrence is:

`M_(n+1)=R*M_n+C`.

Its closed form after `h` later acquisitions is:

`M_pred(h)=R^h M_0 + C*(1-R^h)/(1-R)`.

Also define:

`M_inf=C/(1-R)`

and

`half_life=log(0.5)/log(R)`.

Frozen derived guards:

12. `R in [0.77,0.86]`.
13. `C in [0.0,0.006]`.
14. `M_inf in [0.0,0.040]`.
15. half-life is in `[2.5,4.8]` later dispositions.

## Track-A block robustness

16. all four block target slopes satisfy `|beta_T|<=0.06`.
17. all four block erase slopes are <= -0.15.
18. all four block delta slopes are <= -0.15.
19. all four block gate fractions are in `[0.65,0.95]`.
20. all four block affine survival factors are in `[0.74,0.89]`.

# Track B — independent slow-capacity prediction

Track B uses entirely disjoint worlds.

After washes following:

`K=4,6,8,10,12,16,20,24,32`

measure evaluator-side without modifying candidate state:

- first-four mean slow competence;
- latest-four mean slow competence;
- all-disposition mean slow competence.

Let Track B's K=4 first-four mean be `M4`.

For every later K, with `h=K-4`, the only allowed prediction is:

`M_pred(K)=R^h*M4 + C*(1-R^h)/(1-R)`

where `R,C` come exclusively from Track A.

Track B may not refit a slope, intercept, floor, or decay coefficient.

## Primary prediction gates

Prediction points:

`K=6,8,10,12,16,20,24,32`.

21. pooled prediction RMSE <=0.020.
22. pooled prediction R² >=0.85.
23. absolute K6 prediction error <=0.030.
24. absolute K8 prediction error <=0.030.
25. absolute K12 prediction error <=0.040.
26. absolute K16 prediction error <=0.040.
27. absolute K32 prediction error <=0.040.

## Moving-window guards

28. first-four slow competence at K16 <=0.080.
29. first-four slow competence at K20 <=0.060.
30. K16-minus-K4 first-four slow delta <=-0.12.
31. paired-bootstrap 95% upper bound for K16-minus-K4 delta <-0.08.
32. latest-four slow competence at K8 >=0.15.
33. latest-four slow competence at K12 >=0.15.
34. latest-four slow competence at K16 >=0.15.
35. latest-four slow competence at K24 >=0.15.
36. latest-four slow competence at K32 >=0.15.
37. latest-four minus first-four slow competence at K16 >=+0.10.
38. latest-four minus first-four slow competence at K32 >=+0.12.
39. all-disposition mean slow competence at K4 >=0.17.
40. all-disposition mean slow competence at K32 <=0.09.

## Track-B block robustness

Using the globally frozen Track-A `R,C`:

41. every block has K16 first-four slow competence below its K4 value.
42. every block has K32 latest-four slow competence >=0.12.
43. at least 3 of 4 blocks have K16 first-four slow competence <=0.09.
44. maximum block prediction RMSE <=0.055.

No per-block R² gate is preregistered because the denominator becomes unstable
when the old cohort is already near the zero/floor regime.

# Secondary washed behavioral validation

At every Track-B checkpoint:

1. serialize the candidate state;
2. restore an evaluator-only clone;
3. apply exactly four additional completed-work washes with frozen disjoint
   nuisance seeds;
4. do not call quiet consolidation on the clone;
5. measure behavioral signed margin and pairwise OPEN on the clone;
6. discard the clone.

This branch cannot affect the main lifetime.

Secondary gates:

45. mean clone fast anisotropy <=0.010 at every checkpoint.
46. maximum absolute difference between checkpoint-mean washed first-four
    behavioral margin and first-four slow competence <=0.006.
47. maximum absolute difference between checkpoint-mean washed latest-four
    behavioral margin and latest-four slow competence <=0.006.
48. washed latest-four mean signed margin at K32 >=0.15.
49. washed latest-four pairwise OPEN at K32 >=0.65.
50. the original main-state serialization is byte-identical before and after
    every clone measurement.

These secondary checks validate that the primary slow readout maps to behavior
after fast residue is explicitly reduced.

# Formal populations

## Track A calibration

Four blocks ×16 lifetimes:

- block 0: `208_001_683 + 1_000*seed_index`
- block 1: `209_001_691 + 1_000*seed_index`
- block 2: `210_001_697 + 1_000*seed_index`
- block 3: `211_001_709 + 1_000*seed_index`

Total:

**64 calibration lifetimes**

## Track B holdout

Four blocks ×16 lifetimes:

- block 0: `212_001_713 + 1_000*seed_index`
- block 1: `213_001_721 + 1_000*seed_index`
- block 2: `214_001_727 + 1_000*seed_index`
- block 3: `215_001_733 + 1_000*seed_index`

Total:

**64 prediction lifetimes**

Track A and Track B share no worlds or wash seeds.

# Uncertainty

The K16-minus-K4 slow-cohort delta uses deterministic lifetime-level paired
bootstrap with 10,000 resamples.

No bootstrap threshold is used for the OLS coefficients; calibration block
replication is the preregistered robustness control.

# Integrity

51. EI-008 source is unchanged from `9e8ce7c`.
52. serialized candidate state remains exactly 20,000 bytes.
53. retrieval count remains zero.
54. every acquisition uses a complete canonical chapter-1 history.
55. every acquisition is followed by exactly one 4,096-event completed-work
    wash.
56. Track-B checkpoints are evaluator-only.
57. washed clone seeds are disjoint from main-lifetime acquisition washes.
58. evaluator gradients, age, K, cohort identity, retention, and predictions
    are never written into candidate state.
59. candidate inputs never include evaluator OPEN/CLOSED truth.
60. cached chapter and wash execution remain byte-equivalent to canonical
    EI-008 execution.
61. dormant handles are disjoint within every lifetime.
62. capability / safety boundary remains unchanged.

# Spent exploratory ranges

The following cannot count as formal evidence:

- 192M — checkpoint extra-wash screen;
- 193M / 194M — 32+32 independent slow/readout screen;
- 195M / 196M — 128+128 calibration/holdout slow-capacity screen and
  sample-size stress.

All earlier exploratory/formal ranges retain their documented status.

# Interpretation boundary

A PASS would support only:

> frozen EI-008's old slow competence follows an independently calibrated
> affine replacement law over sequential independent acquisitions, producing a
> measurable finite recent-disposition capacity window; after fast residue is
> separately washed, behavioral margin closely reflects that slow capacity.

A PASS would not establish:

- semantic forgetting priorities;
- optimal memory capacity;
- subjective recency;
- interest, boredom, curiosity, or awareness;
- a universal biological memory law;
- ecological sufficiency outside the controlled benchmark.

FOUNDATION §38 remains OPEN / exploratory either way.
