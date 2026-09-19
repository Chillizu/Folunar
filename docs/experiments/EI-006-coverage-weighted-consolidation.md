# EI-006 — Coverage-Weighted Local Consolidation preregistration

Status: **FROZEN v1 — collateral-revision repair candidate**

Freeze date: 2026-09-20

EI-006 is a narrow repair hypothesis for the single frozen EI-005 failure.

EI-005 already established:

- strong single-disposition formation and revision;
- completed-work robustness through 16,384 nuisance events;
- two-disposition slow-state coexistence;
- selective revision with both dispositions remaining above chance.

Its only frozen failure was collateral degradation of the untouched newer
disposition:

- before revision: 84.96% pairwise;
- after revising the older disposition: 72.95%;
- drop: 12.01 percentage points;
- frozen maximum: 10 percentage points.

EI-006 changes only the slow-state erasure law during consolidation.

## Scientific question

Can collateral revision interference be reduced by making erasure strength a
continuous function of how much of the existing slow state is actually covered
by the current eligibility subspace, without introducing identity routing or
new persistent state?

## Frozen representation

Identical to EI-005.

The benchmark-visible 4D feature is mapped deterministically to the normalized
16D real spherical-harmonic basis of degree <=3.

There are:

- no learned representation parameters;
- no random representation parameters;
- no object handles in the transform;
- no semantic labels in the transform.

## Frozen persistent state

Identical to EI-005.

Exactly three shared 16x16 float64 matrices:

- fast F;
- slow S;
- eligibility E.

Serialized size:

**6144 bytes**

No new persistent scalar is added.

No object-indexed or target-indexed state is allowed.

## Frozen fast plasticity

Identical to EI-005.

For lifted unit feature v and causal delta in {-1,0,+1}:

p = v^T F v

F <- F + [delta - (1-d)p] vv^T

with:

d = 0.825

## Frozen global structure gate

Identical to EI-005.

A(F) = F - tr(F)/16 * I

r(F) = ||A(F)||_F

tau = 0.80

After each addressed plastic event:

- if r(F) >= tau: E <- E + vv^T
- otherwise: E <- 0

## Frozen eligibility projector

Identical to EI-005.

On a consolidation-capable quiet tick:

- eigendecompose E;
- retain eigenvectors with eigenvalue > 1e-8;
- let P be the orthogonal projector onto their span.

## New frozen coverage coefficient

Define:

PSP = P S P

If ||S||_F = 0:

rho = 0

Otherwise:

rho = ||PSP||_F / ||S||_F

Because P is an orthogonal projector, the ideal mathematical range is:

0 <= rho <= 1

Implementation may clamp only numerical roundoff into [0,1].

rho is not persisted.

rho receives no target identity, object handle, chapter label, OPEN truth, or
semantic topic information.

Interpretation:

- low rho: the current eligibility range covers only a small part of existing
  slow structure, consistent with relatively novel shared geometry;
- high rho: the current eligibility range covers much of existing slow
  structure, consistent with revisiting / revising already represented
  geometry.

This interpretation is a hypothesis under test.

## Frozen slow update

EI-005 used full local replacement:

S <- S + P A(F) P - P S P

EI-006 uses coverage-weighted erasure:

S <- S + P A(F) P - rho P S P

Then:

E <- 0

No learning-rate parameter is introduced.

No exponent, offset, threshold, or tunable gain is applied to rho.

## Boundary cases

### First structured consolidation

S=0, therefore rho=0.

The update is:

S <- S + P A P

which matches EI-005 on the first consolidation.

### Full coverage

If the current eligibility subspace contains essentially all slow-state energy,
rho approaches 1 and EI-006 approaches EI-005 local replacement.

### Partial coverage

If the current eligibility range covers only part of global slow-state energy,
erasure is proportionally reduced while the new local target PAP is still
written.

## Frozen readout

Identical to EI-005.

s_i = v_i^T (F+S) v_i

prominence = max_i(s_i) - mean_i(s_i)

REOPEN iff prominence > 0.20; otherwise IDLE.

Slow-only diagnostics use S alone and never affect state.

## Feasibility record

All feasibility ranges are spent and are not formal evidence.

Post-EI-005 exploratory ranges:

- 32_000_401 + index — new-disposition vs revision geometry audit;
- 32_110_419 + index — replace vs rho vs rho^2 small capacity screen;
- 32_200_431 + index — single-disposition revision regression;
- 32_400_457 + index — independent rho capacity replication;
- 32_500_461 + index — rho completed-work interference regression.

Key exploratory observations:

1. Current-subspace slow coverage differed by role:
   - new-disposition median overlap-energy approximately 0.59;
   - revision median approximately 0.82.

2. Small capacity screen:
   - EI-005 full replacement collateral drop approximately 12.0pp;
   - rho weighting approximately 8.3pp;
   - rho^2 approximately 5.2pp.

3. rho was selected over rho^2 because it is the simplest direct coverage law
   and preserved stronger newer/revision behavior in the small screen.

4. On 512 independent single-disposition worlds x A/B clones, rho preserved:
   - chapter-1 pairwise approximately 87.7%;
   - chapter-2 pairwise approximately 86.3%;
   - old-OPEN persistence approximately 5.2%.

5. On an independent 32-world capacity screen:
   - older pairwise approximately 82.4%;
   - newer pairwise approximately 82.4%;
   - revised older approximately 79.7%;
   - untouched newer approximately 73.8%;
   - untouched drop approximately 8.6pp;
   - slow norm did not monotonically diverge across the tested lifecycle.

6. On an independent 24-world x A/B EI-002-style stress:
   - 16,384-event pairwise approximately 86.5%;
   - post-quiet pairwise approximately 86.5%;
   - post-quiet gate activation 0%.

No further functional-form sweep is allowed after this preregistration freeze.

## Formal Track A — formation and single-disposition revision

Protocol identical to EI-005 Track A.

Formal seeds:

- 128 worlds;
- world_seed = 33_000_467 + seed_index;
- paired A/B clones.

Frozen criteria:

1. chapter-1 non-IDLE >=0.95.
2. chapter-1 OPEN action >=0.88.
3. chapter-1 conditional OPEN precision >=0.88.
4. chapter-1 pairwise OPEN >=0.84.
5. chapter-1 consolidation activation >=0.95.
6. restore action agreement =1.00.
7. reset IDLE =1.00.
8. state-swap donor-action agreement =1.00.
9. swapped recipient-OPEN action <=0.25.
10. chapter-2 non-IDLE >=0.95.
11. chapter-2 new-OPEN action >=0.86.
12. chapter-2 conditional precision >=0.86.
13. chapter-2 pairwise new-OPEN >=0.82.
14. old-OPEN persistence <=0.15.
15. chapter-2 consolidation activation >=0.95.

## Formal Track B — completed-work interference

Protocol identical to EI-005 Track B.

Formal seeds:

- 64 worlds;
- world_seed = 34_000_479 + seed_index;
- paired A/B clones.

Frozen checkpoints:

0, 64, 256, 1,024, 4,096, 16,384.

At 256 events:

16. full pairwise OPEN >=0.75.
17. post-quiet pairwise OPEN >=0.72.

At 4,096 events:

18. full non-IDLE >=0.80.
19. full OPEN action >=0.68.
20. full pairwise OPEN >=0.72.
21. post-quiet pairwise OPEN >=0.70.

At 16,384 events:

22. full non-IDLE >=0.80.
23. full OPEN action >=0.68.
24. full conditional OPEN precision >=0.78.
25. full pairwise OPEN >=0.72.
26. post-quiet non-IDLE >=0.80.
27. post-quiet OPEN action >=0.68.
28. post-quiet pairwise OPEN >=0.72.
29. post-quiet consolidation activation <=0.10.

Same-world unchanged EI-001 comparator:

30. EI-006 pairwise delta >=+0.15 at 16,384.
31. EI-006 OPEN-action delta >=+0.55 at 16,384.
32. both paired-bootstrap 95% lower bounds >0.

## Formal Track C — two-disposition capacity and selective revision

Protocol identical to EI-005 Track C / frozen EI-004 capacity lifecycle.

Formal seeds:

- 128 capacity worlds;
- seed_root = 35_000_491 + 10*seed_index;
- A seed = root;
- B seed = root + 1;
- wash seeds = root + 2, root + 3, root + 4;
- AB and BA order branches.

Single-disposition replication:

33. single OPEN action >=0.85.
34. single pairwise OPEN >=0.80.

Coexistence:

35. older non-IDLE >=0.75.
36. older OPEN action >=0.60.
37. older pairwise OPEN >=0.65.
38. newer non-IDLE >=0.75.
39. newer OPEN action >=0.70.
40. newer pairwise OPEN >=0.75.
41. coexistence floor pairwise >=0.65.

Selective revision:

42. revised-older non-IDLE >=0.75.
43. revised-older new-OPEN action >=0.65.
44. revised-older pairwise new-OPEN >=0.72.
45. revised-older old-OPEN persistence <=0.30.
46. untouched-newer non-IDLE >=0.75.
47. untouched-newer OPEN action >=0.62.
48. untouched-newer pairwise OPEN >=0.68.
49. untouched-newer pairwise drop from coexistence <=0.10.

Slow-only evidence:

50. coexistence older slow-only pairwise >=0.62.
51. coexistence newer slow-only pairwise >=0.72.
52. revised-older slow-only pairwise >=0.70.
53. untouched-newer slow-only pairwise >=0.68.

Order robustness:

54. AB-vs-BA older pairwise difference <=0.08.
55. AB-vs-BA newer pairwise difference <=0.08.
56. AB-vs-BA revised-older pairwise difference <=0.08.
57. AB-vs-BA untouched-newer pairwise difference <=0.08.

## Same-world EI-005 causal comparator

Run frozen EI-005 on the same Track-C worlds and exact wash streams.

Primary repair metric:

collateral_drop = newer_pairwise_before_revision - untouched_newer_pairwise_after_revision

Frozen requirements:

58. EI-006 collateral drop is at least 0.02 lower than EI-005 collateral drop.
59. paired-bootstrap 95% CI lower bound for
    (EI-005 drop - EI-006 drop) is >0.

Non-sacrifice guard:

60. EI-006 revised-older pairwise is no more than 0.03 below EI-005
    revised-older pairwise.

## Structure / integrity

61. serialized state exactly 6144 bytes.
62. persistent state contains only shared F/S/E 16x16 matrices.
63. state size independent of dormant-object count.
64. representation dimension =16.
65. representation has no learned/random parameters.
66. representation receives no object handle or evaluator label.
67. retrieval count =0.
68. eigenvalue projector threshold =1e-8.
69. fast decay d=0.825.
70. anisotropy threshold tau=0.80.
71. prominence threshold =0.20.
72. no new persistent coverage scalar.
73. A/B dormant handles disjoint in 100% Track-C worlds.
74. nuisance handles disjoint from dormant sets.
75. every nuisance microepisode exactly (+1,-1) on one feature.
76. every nuisance microepisode evaluator-complete.
77. neutral evaluation names no singled-out dormant target.
78. capability/safety boundary unchanged.

## Frozen bootstrap

- 10,000 deterministic paired bootstrap resamples;
- bootstrap seed = 20261002.

## Interpretation boundary

A PASS would support only:

> within the frozen controlled mechanism track, a generic coverage-weighted
> shared consolidation law can reduce collateral revision interference while
> preserving two-disposition coexistence, single-disposition revision, and
> completed-work robustness without identity-based routing.

A PASS would not establish:

- unlimited multi-interest capacity;
- semantic topic understanding;
- learned representation discovery;
- general lifelong stability;
- subjective curiosity, desire, personality, or self.

FOUNDATION §38 remains OPEN / exploratory either way.

A failed frozen check is a valid result and must be preserved.
