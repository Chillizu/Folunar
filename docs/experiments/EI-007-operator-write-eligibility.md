# EI-007 — Operator-Write Eligibility Consolidation preregistration

Status: **FROZEN v1 — direction-sensitive local-revision candidate**

Freeze date: 2026-09-20

EI-007 is a narrow repair hypothesis for the EI-005 / EI-006 selective-revision
boundary.

EI-005 established two-disposition coexistence but produced excessive
collateral degradation during revision.

EI-006 reduced collateral with one scalar coverage coefficient, but weakened
the revised disposition and did not establish a reliable same-world improvement
over EI-005.

EI-007 changes the geometry of eligibility itself.

## Scientific question

Does collateral revision interference arise because EI-005/006 use a
feature-subspace sandwich, P(A-S)P, whose allowed update space is much wider
than the rank-1 operator directions actually written by plastic events?

If so, can consolidation be restricted to the span of the directly written
operators vv^T while preserving formation, completed-work robustness, and
selective revision?

## Frozen representation

Identical to EI-005 / EI-006.

The benchmark-visible 4D feature is deterministically mapped to the normalized
16D real spherical-harmonic basis of degree <=3.

No learned parameters.

No random representation parameters.

No object handles, target IDs, chapter labels, OPEN truth, or semantic topic
labels enter the transform.

## Frozen fast and slow state

EI-007 keeps the same:

- 16x16 float64 fast matrix F;
- 16x16 float64 slow matrix S;
- fast decay d=0.825;
- anisotropy threshold tau=0.80;
- prominence threshold 0.20.

Fast plasticity remains:

p = v^T F v

F <- F + [delta - (1-d)p] vv^T

with delta in {-1,0,+1}.

## Symmetric operator coordinates

A real symmetric 16x16 matrix has:

16 * 17 / 2 = **136**

independent coordinates.

Define a fixed Frobenius-isometric symmetric vectorization svec:

- diagonal entries are copied directly;
- each upper-triangular off-diagonal entry is multiplied by sqrt(2).

Then for symmetric matrices X and Y:

<svec(X), svec(Y)> = <X,Y>_F

Define smat as the exact inverse map.

## Frozen operator eligibility state

EI-007 replaces EI-005's 16x16 feature-eligibility matrix E with:

- Q: a fixed 136x136 float64 matrix;
- rank: one uint64 scalar.

Only the first rank columns of Q are active.

They form an orthonormal basis for the span of the directly observed symmetric
plastic write operators:

svec(vv^T)

The state is fixed-size.

There is no variable-length list in the formal candidate.

There is no object-indexed state.

## Frozen eligibility accumulation

After every addressed plastic event and fast update:

1. compute global fast anisotropy

   A(F) = F - tr(F)/16 * I

   r(F) = ||A(F)||_F

2. if r(F) < 0.80:
   - rank <- 0
   - Q <- 0

3. otherwise:
   - o <- svec(vv^T)
   - orthogonalize o against active columns Q[:,0:rank]
   - perform one deterministic re-orthogonalization pass against the same basis
   - if residual norm > 1e-8 and rank <136:
     - append the normalized residual as column rank
     - rank <- rank + 1

No semantic label or target identity enters this process.

The second Gram-Schmidt pass is frozen as a numerical-stability operation, not
a learned rule.

## Frozen quiet consolidation

On a quiet tick:

1. compute A(F);
2. if ||A(F)||_F <0.80 or rank=0:
   - clear Q and rank;
   - leave S unchanged;
3. otherwise:
   - B <- Q[:,0:rank]
   - residual <- svec(A(F) - S)
   - delta <- B (B^T residual)
   - S <- S + smat(delta)
   - clear Q and rank.

This is orthogonal projection of the desired local correction onto the exact
operator-write span supported by recent structured plastic evidence.

There is:

- no scalar erase gain;
- no rho;
- no topic routing;
- no disposition ID;
- no per-interest slot.

## Frozen readout

Identical to EI-005 / EI-006.

For dormant lifted feature v_i:

score_i = v_i^T (F+S) v_i

REOPEN argmax iff prominence >0.20; otherwise IDLE.

Slow-only diagnostics use S alone and never modify state.

## Frozen persistent-state size

Persistent state contains exactly:

- F: 16x16 float64 = 2,048 bytes;
- S: 16x16 float64 = 2,048 bytes;
- Q: 136x136 float64 = 147,968 bytes;
- rank: uint64 = 8 bytes.

Total:

**152,072 bytes**

This is approximately 24.75x the 6,144-byte EI-005/EI-006 state.

The cost is explicit and is part of the result interpretation.

State size is constant and independent of:

- number of dormant objects;
- number of experiences;
- number of dispositions encountered.

A PASS must not be described as a free capacity improvement.

## Session persistence

Serialize exactly:

F, S, Q, rank

to 152,072 bytes.

After chapter-1 consolidation:

1. destroy candidate object;
2. restore only serialized bytes;
3. require byte-exact reserialization;
4. require identical action and ranking.

## Fixed-state implementation equivalence

Before formal aggregate, deterministic tests must verify that the fixed 136D
basis implementation matches a reference variable-list orthonormal basis on
small mechanical worlds to numerical tolerance <=1e-12.

The reference list implementation is test-only and must not be used in formal
runs.

## Feasibility record

All exploratory ranges below are spent and are not formal evidence:

- 36_000_503 + index — feature-subspace vs operator-write-subspace geometry;
- 36_100_509 + index — operator-eligibility Track-A screen;
- 36_300_523 + index — list-basis capacity screen;
- 36_400_541 + index — list-basis 16k interference screen;
- 37_000_000 + index — fixed-basis numerical equivalence check;
- 36_500_557 + index — fixed-basis capacity screen;
- 36_600_563 + index — fixed-basis 16k interference screen;
- 36_700_571 + index — same-world EI-005 paired capacity comparison.

Key feasibility observations:

### Geometry

Independent disposition overlap:

- feature subspaces: mean approximately 0.501;
- directly written rank-1 operator subspaces: mean approximately 0.206.

Both typical structured spans have rank 8.

### Fixed-state equivalence

On mechanical worlds:

- fast max absolute difference: 0;
- slow max absolute difference: 3.9e-16;
- rank mismatch count: 0.

### Capacity / selective revision

Across independent feasibility batches, operator eligibility preserved:

- older pairwise roughly 0.73-0.78;
- newer roughly 0.84-0.86;
- revised older roughly 0.75-0.81;
- untouched newer roughly 0.74-0.78.

### Same-world EI-005 comparison

On 96 exploratory capacity worlds x AB/BA:

EI-007-style operator candidate:

- older pairwise 77.99%;
- newer 85.42%;
- revised older 76.82%;
- untouched newer 77.73%;
- collateral drop 7.68pp.

EI-005 same-world comparator:

- older 73.70%;
- newer 85.42%;
- revised older 77.34%;
- untouched newer 75.26%;
- collateral drop 10.16pp.

Paired collateral-drop improvement:

- +2.47pp;
- exploratory bootstrap 95% CI [+0.91,+4.04]pp.

Revised-older delta versus EI-005:

- -0.52pp.

### Completed-work regression

On independent feasibility stress:

- 16,384-event pairwise remained roughly 84-89%;
- post-quiet behavior was unchanged;
- post-quiet gate activation was 0%.

No further geometry or rank-capacity sweep is allowed after this
preregistration freeze.

## Formal Track A — formation and single-disposition revision

Formal seeds:

- 128 worlds;
- world_seed = 37_000_601 + seed_index;
- paired A/B clones.

Criteria:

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

Formal seeds:

- 64 worlds;
- world_seed = 38_000_607 + seed_index;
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

30. operator candidate pairwise delta >=+0.15 at 16,384.
31. operator candidate OPEN-action delta >=+0.55 at 16,384.
32. both paired-bootstrap 95% lower bounds >0.

## Formal Track C — two-disposition capacity and selective revision

Formal seeds:

- 128 capacity worlds;
- seed_root = 39_000_613 + 10*seed_index;
- A seed = root;
- B seed = root +1;
- wash seeds = root +2, root +3, root +4;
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

Define:

collateral_drop =
    newer_pairwise_before_revision
    - untouched_newer_pairwise_after_revision

Primary repair requirements:

58. EI-007 collateral drop is at least 0.015 lower than EI-005 collateral drop.
59. paired-bootstrap 95% CI lower bound for
    (EI-005 drop - EI-007 drop) is >0.

Non-sacrifice guard:

60. EI-007 revised-older pairwise is no more than 0.02 below EI-005.

Additional capacity benefit:

61. EI-007 older coexistence pairwise is not more than 0.02 below EI-005.

## Structure / integrity

62. serialized state exactly 152,072 bytes.
63. persistent state contains only shared F, S, fixed Q, and rank.
64. Q shape exactly 136x136.
65. rank is an unsigned fixed-width scalar.
66. active basis columns are orthonormal to max absolute Gram error <=1e-8
    before consolidation.
67. state size independent of dormant-object count.
68. representation dimension =16.
69. operator coordinate dimension =136.
70. symmetric vectorization preserves Frobenius inner products to <=1e-12.
71. representation has no learned/random parameters.
72. eligibility receives no object handle or evaluator label.
73. retrieval count =0.
74. Gram-Schmidt residual threshold =1e-8.
75. exactly one re-orthogonalization pass is used.
76. fast decay d=0.825.
77. anisotropy threshold tau=0.80.
78. prominence threshold =0.20.
79. A/B dormant handles disjoint in 100% Track-C worlds.
80. nuisance handles disjoint from dormant sets.
81. every nuisance microepisode exactly (+1,-1) on one feature.
82. every nuisance microepisode evaluator-complete.
83. neutral evaluation names no singled-out dormant target.
84. capability/safety boundary unchanged.

## Frozen bootstrap

- 10,000 deterministic paired bootstrap resamples;
- bootstrap seed = 20261004.

## Interpretation boundary

A PASS would support only:

> within the frozen controlled mechanism track, restricting consolidation to
> the directly evidenced rank-1 operator-write span can reduce collateral
> selective-revision interference while preserving formation, completed-work
> robustness, and two-disposition coexistence without identity-based routing.

A PASS would carry an explicit cost:

> the exact fixed operator-eligibility basis expands persistent candidate state
> from 6,144 bytes to 152,072 bytes.

A PASS would not establish:

- efficient scaling;
- unlimited disposition capacity;
- learned representation discovery;
- semantic interest;
- subjective curiosity or desire;
- personality or self.

FOUNDATION §38 remains OPEN / exploratory either way.

Any failed frozen check is a valid result and must be preserved.
