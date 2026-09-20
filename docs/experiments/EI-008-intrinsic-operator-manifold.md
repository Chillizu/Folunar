# EI-008 — Intrinsic Harmonic Operator Consolidation preregistration

Status: **FROZEN v1 — lossless intrinsic-coordinate implementation + upgraded selective-revision confirmatory test**

Freeze date: 2026-09-20

EI-008 is not a new local learning law.

It is a coordinate-compressed implementation of the frozen EI-007
operator-write eligibility dynamics, followed by a new confirmatory test under
the measurement protocol validated by EI-MEAS-001.

Old EI-007 remains a preregistered NO-GO under its historical pairwise repair
criterion.

EI-008 asks two new questions:

1. can the exact EI-007 accessible operator dynamics be represented with far
   less persistent state by using their intrinsic harmonic operator manifold?
2. under the independently validated EI-MEAS-001 protocol, does the frozen
   operator-write mechanism show a repeatable same-world continuous collateral
   advantage over EI-005?

## Mathematical compression hypothesis

EI-005 / EI-007 use a deterministic real spherical-harmonic feature map through
degree 3:

phi(u) in R^16.

Every fast plastic write is proportional to:

phi(u) phi(u)^T.

Products of degree<=3 spherical harmonics lie in the spherical-harmonic
function space through degree 6.

Its dimension is:

(6+1)^2 = **49**.

Therefore the accessible symmetric operator family induced by
svec(phi phi^T) should occupy a 49-dimensional subspace of the nominal 136D
symmetric 16x16 operator space.

Exploratory rank audit over 2,048 independent object samples found:

- singular rank at 1e-8: 49;
- 49th singular value: ~3.32;
- 50th singular value: ~2.15e-14.

This observation is spent feasibility evidence.

## Frozen static manifold basis

The formal candidate must not fit a basis from benchmark worlds.

Instead build one deterministic, label-free static operator basis from fixed
integer sphere directions.

Algorithm:

1. iterate Chebyshev radii r = 1,2,3,4,5;
2. for each r, enumerate all integer triples (a,b,c) such that:
   - not all zero;
   - max(|a|,|b|,|c|) = r;
3. sort triples lexicographically;
4. normalize each triple to a unit direction u;
5. construct the same benchmark-form 4D visible feature:
   - x0 = 0.5
   - x1:4 = sqrt(0.75) * u
6. apply the frozen EI-005 harmonic lift phi(u);
7. form:
   o = svec(phi phi^T)
8. orthogonalize o against already accepted static basis vectors;
9. perform exactly one re-orthogonalization pass;
10. accept the normalized residual iff its norm >1e-10;
11. stop exactly when 49 basis columns have been accepted.

Call the resulting fixed 136x49 orthonormal matrix H.

H is not learned from benchmark examples, candidate history, evaluator truth, or
formal seeds.

It is static representation geometry.

The formal implementation must verify:

- rank exactly 49;
- max |H^T H - I| <=1e-12;
- svec(I_16) projection residual <=1e-12.

## Frozen intrinsic operator coordinates

For any lifted feature v:

z(v) = H^T svec(vv^T)

z is 49D.

For the 16x16 identity:

i = H^T svec(I_16)

Because H spans the accessible operator manifold, all candidate fast / slow
states are represented directly in this intrinsic coordinate space.

## Frozen persistent state

EI-008 persists exactly:

- fast coordinates f in R^49;
- slow coordinates s in R^49;
- eligibility basis Q in R^(49x49);
- uint64 active rank k.

Serialized size:

(49 + 49 + 49*49) * 8 + 8

= **20,000 bytes**

No 16x16 dynamic matrix is serialized.

No 136D dynamic operator vector is serialized.

No object handle, topic ID, disposition label, target priority, or retrieval
index is serialized.

Compared with EI-007:

- EI-007: 152,072 bytes;
- EI-008: 20,000 bytes;
- EI-008 uses about 13.15% of EI-007's persistent-state bytes.

Compared with EI-005:

- EI-005: 6,144 bytes;
- EI-008: 20,000 bytes.

Thus EI-008 is still larger than EI-005 and must not be described as a free
capacity improvement.

## Frozen fast plasticity in intrinsic coordinates

For addressed causal event with lifted feature v and delta in {-1,0,+1}:

z = z(v)

p = f^T z

f <- f + [delta - (1-d)p] z

with:

d = 0.825.

This is the exact coordinate transform of EI-007's matrix update.

## Frozen anisotropy

Trace is recovered by Frobenius inner product with identity:

trace(F) = f^T i

Define intrinsic anisotropy coordinates:

a = f - [trace(F)/16] i

Because H is orthonormal and contains identity:

||a||_2 = ||F - tr(F)I/16||_F

Frozen gate:

tau = 0.80.

## Frozen operator-write eligibility

After each addressed plastic event:

- if ||a|| <0.80:
  - Q <- 0
  - k <-0
- otherwise:
  - candidate direction = z(v)
  - orthogonalize against Q[:,0:k]
  - perform exactly one re-orthogonalization pass
  - accept iff residual norm >1e-8 and k<49
  - append normalized residual
  - k <- k+1

This is the intrinsic-coordinate form of EI-007's operator-write eligibility.

## Frozen quiet consolidation

On a quiet tick:

- if ||a|| <0.80 or k=0:
  - clear Q/k;
  - leave slow state unchanged;
- otherwise:
  - B = Q[:,0:k]
  - residual = a - s
  - s <- s + B(B^T residual)
  - clear Q/k.

No scalar erase gain is introduced.

## Frozen readout

For dormant object lifted feature v:

score(v) = (f+s)^T z(v)

prominence:

max(score) - mean(score)

REOPEN argmax iff prominence >0.20; otherwise IDLE.

Slow-only diagnostics use:

s^T z(v).

## Frozen numerical-equivalence requirement

EI-008 is intended to be a coordinate transform of EI-007, not an approximate
new algorithm.

Before formal aggregate, deterministic tests must establish on unspent
mechanical worlds:

- reconstructed fast-matrix max abs error <=1e-10;
- reconstructed slow-matrix max abs error <=1e-10;
- readout score max abs error <=1e-10;
- operator-rank mismatch count =0;
- action mismatch count =0;

including:

- chapter-1 / chapter-2 structured histories;
- actual 4,096-event capacity washes;
- 16,384-event completed-work interference.

## Feasibility record

Spent exploratory ranges:

- 44_100_001 onward — intrinsic operator rank audit;
- 44_200_001 onward — deterministic integer-basis projection audit;
- 44_300_001 onward — short EI-007 coordinate-equivalence audit;
- 44_400_001 onward — long capacity-wash equivalence audit;
- 44_500_001 onward — 16k interference equivalence audit.

Observed feasibility diagnostics:

- intrinsic rank: exactly 49;
- static-basis Gram error: ~6.7e-16;
- identity projection residual: ~1.6e-15;
- independent object operator projection max residual: ~2.5e-13;
- long-lifecycle reconstructed fast max error: ~9.5e-14;
- long-lifecycle reconstructed slow max error: ~6.8e-14;
- long-lifecycle score max error: ~4.4e-15;
- rank mismatches: 0;
- action mismatches: 0.

No basis-generation, threshold, state-dimension, or update-law sweep is allowed
after this preregistration freeze.

## Formal Track A — formation / revision / persistence

Use 128 new worlds:

world_seed = 45_000_653 + seed_index

paired A/B clones.

Frozen behavioral criteria:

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

EI-007 equivalence guards on the same Track-A worlds:

16. action agreement =1.00.
17. maximum absolute dormant score difference <=1e-10.

## Formal Track B — completed-work interference

Use 64 new worlds:

world_seed = 46_000_659 + seed_index

paired A/B clones.

Checkpoints:

0, 64, 256, 1,024, 4,096, 16,384 completed nuisance events.

Frozen criteria at 16,384:

18. non-IDLE >=0.80.
19. OPEN action >=0.68.
20. conditional OPEN precision >=0.78.
21. pairwise OPEN >=0.72.
22. post-quiet non-IDLE >=0.80.
23. post-quiet OPEN action >=0.68.
24. post-quiet pairwise OPEN >=0.72.
25. post-quiet consolidation activation <=0.10.

Same-world EI-001 comparator:

26. pairwise delta >=+0.15.
27. OPEN-action delta >=+0.55.
28. both paired-bootstrap 95% lower bounds >0.

EI-007 equivalence guards:

29. action agreement at all checkpoints =1.00.
30. maximum absolute dormant score difference across checkpoints <=1e-10.

## Formal Track C — selective revision under upgraded measurement

Use four new independent 64-world blocks.

Each world runs AB and BA order branches, averaged before uncertainty analysis.

Block roots:

- block 0: 47_000_663 + 10*seed_index
- block 1: 48_000_667 + 10*seed_index
- block 2: 49_000_673 + 10*seed_index
- block 3: 50_000_677 + 10*seed_index

Use exact frozen 4,096-event completed-work washes.

Run:

- EI-008 candidate;
- unchanged EI-005 same-world baseline;
- unchanged EI-007 same-world equivalence comparator.

### Discrete behavioral guardrails

31. single pairwise OPEN >=0.80.
32. older coexistence pairwise >=0.65.
33. newer coexistence pairwise >=0.75.
34. revised-older pairwise >=0.70.
35. untouched-newer pairwise >=0.68.
36. revised-older old-OPEN persistence <=0.30.

### Slow-only guardrails

37. older slow-only pairwise >=0.62.
38. newer slow-only pairwise >=0.72.
39. revised-older slow-only pairwise >=0.68.
40. untouched-newer slow-only pairwise >=0.68.

### Primary continuous collateral claim

For untouched newer define the EI-MEAS-001 mean signed pair margin M and
continuous collateral drop:

D_margin = M_before_revision - M_after_revision.

For same-world EI-005 baseline define:

E_margin = D_margin(EI-005) - D_margin(EI-008).

Frozen requirements:

41. pooled mean E_margin >= +0.015.
42. pooled paired-bootstrap 95% lower bound >0.
43. at least 3 of 4 block means E_margin >0.
44. all four leave-one-block-out pooled means E_margin >0.
45. all four leave-one-block-out paired-bootstrap 95% lower bounds >0.

### Non-sacrifice relative to EI-005

46. EI-008 revised-older pairwise is no more than 0.02 below EI-005.
47. EI-008 revised-older mean signed margin is no more than 0.01 below EI-005.

### Discrete pairwise comparison

48. EI-005 minus EI-008 pairwise collateral effect is reported with paired
    uncertainty but is not required to be significantly positive.

### Formal EI-007 coordinate equivalence

Across all Track-C neutral probes:

49. action agreement EI-008 vs EI-007 =1.00.
50. maximum absolute dormant score difference <=1e-10.
51. maximum absolute pair-margin difference <=1e-10.

## State / geometry / integrity

52. serialized EI-008 state exactly 20,000 bytes.
53. dynamic state fields are only f, s, Q, rank.
54. f shape =49.
55. s shape =49.
56. Q shape =49x49.
57. rank is uint64.
58. state size independent of dormant-object count.
59. static manifold basis H shape =136x49.
60. static H Gram error <=1e-12.
61. identity projection residual <=1e-12.
62. all formal operator-coordinate reconstruction residuals <=1e-10.
63. representation basis is generated only from frozen integer directions.
64. no benchmark world, evaluator label, object handle, or formal seed enters
    static-basis construction.
65. eligibility residual threshold =1e-8.
66. static manifold acceptance threshold =1e-10.
67. exactly one eligibility re-orthogonalization pass.
68. fast decay d=0.825.
69. anisotropy threshold tau=0.80.
70. prominence threshold =0.20.
71. retrieval count =0.
72. A/B dormant handles disjoint in Track C.
73. nuisance handles disjoint from dormant objects.
74. every nuisance microepisode is exactly (+1,-1).
75. neutral evaluation names no target.
76. capability/safety boundary unchanged.

## Frozen bootstrap

Track-B comparator:

- 10,000 paired resamples;
- seed 20261030.

Track-C continuous / discrete paired effects:

- pooled seed 20261031;
- block seeds 20261032..20261035;
- leave-one-block-out seeds 20261041..20261044.

## PASS interpretation

A PASS would support only:

> EI-007's operator-write eligibility dynamics can be represented losslessly in
> the 49D intrinsic operator manifold induced by the frozen harmonic feature
> map, reducing persistent state from 152,072 to 20,000 bytes, while a new
> preregistered experiment under the validated continuous-margin protocol
> confirms a repeatable same-world collateral-retention advantage over EI-005.

A PASS would not retroactively change EI-007's historical verdict.

A PASS would not establish:

- unlimited disposition capacity;
- learned representation discovery;
- semantic interest;
- subjective curiosity / desire;
- personality or self;
- general ecological-scale lifelong stability.

FOUNDATION §38 remains OPEN / exploratory either way.

Any failed frozen check is a valid NO-GO and must be preserved.
