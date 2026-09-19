# EI-005 — Harmonic Eligibility-Projected Consolidation preregistration

Status: **FROZEN v1 — representation-capacity + local-consolidation candidate**

Freeze date: 2026-09-19

EI-005 is a repair hypothesis for the EI-004 multi-disposition capacity NO-GO.

The candidate must simultaneously preserve the positive EI-001/EI-003 behaviors
and repair the EI-002/EI-004 failure modes without target-indexed interest
memory or semantic routing.

## Core hypothesis

EI-004 failed because the original 4D quadratic representation gives nearly all
eight-object disposition sets the same effective plastic operator subspace.

A fixed smooth higher-order shared representation may provide enough geometric
separation for multiple dispositions to superpose, while a generic eligibility
trace can localize slow-state revision to the subspace actually touched by
recent structured plasticity.

## Frozen representation

The benchmark-visible 4D object feature remains unchanged.

For the last three coordinates define the unit sphere direction:

u = x[1:4] / sqrt(0.75)

EI-005 deterministically maps u to the real orthonormal spherical-harmonic basis
of degrees l=0,1,2,3.

Total lifted dimension:

16

The 16-vector is normalized to unit Euclidean norm.

Equivalent sign choices and basis ordering are implementation details only;
the represented subspace must be exactly the real degree<=3 spherical-harmonic
space.

The representation has:

- no learned parameters;
- no random seed;
- no object handle input;
- no chapter / clone / OPEN label input;
- no target identity feature.

By the spherical-harmonic addition theorem, the normalized lift has constant
norm and isotropic second moment under the uniform sphere distribution.

## Frozen persistent state

EI-005 persists exactly three shared 16x16 float64 matrices:

- fast state F;
- slow state S;
- eligibility geometry E.

Initialization:

F = 0
S = 0
E = 0

Serialized persistent size:

3 * 16 * 16 * 8 = **6144 bytes**

No object handle, target ID, episodic list, semantic topic label, interest score,
pending flag, or retrieval index is serialized.

State size is fixed and independent of dormant-object count.

## Frozen fast plasticity

For every addressed causal event with lifted unit feature v and
candidate-visible delta in {-1,0,+1}:

p = v^T F v

F <- F + [delta - (1-d)p] vv^T

with frozen:

d = 0.825

This is the EI-001 scalar projected residue law lifted into the fixed 16D shared
representation.

## Frozen global structure measure

Define:

A(F) = F - tr(F)/16 * I

r(F) = ||A(F)||_F

Frozen anisotropy threshold:

tau = **0.80**

## Frozen eligibility update

After each addressed plastic event and fast update:

- if r(F) >= tau:

  E <- E + vv^T

- otherwise:

  E <- 0

Eligibility therefore accumulates only while the shared fast dynamics exhibit
substantial directional structure.

Completed background work that drives fast state toward a low-anisotropy regime
clears eligibility rather than accumulating a large nuisance subspace.

E is generic shared geometry.

It contains no object handles or semantic labels.

## Frozen quiet consolidation

On a quiet tick:

1. recompute A(F) and r(F);
2. if r(F) < tau or E is numerically zero:
   - S is unchanged;
   - E <- 0;
3. otherwise:
   - let P be the orthogonal projector onto range(E);
   - retain eigenvectors of E with eigenvalue > 1e-8;
   - update:

     S <- S + P [A(F) - S] P

   - clear:

     E <- 0

F is unchanged by quiet consolidation.

Because E is cleared after one consolidation event, additional consecutive
quiet ticks do not repeatedly rewrite S unless new addressed plastic activity
first rebuilds eligibility.

## Frozen quiet semantics

Use the same candidate-visible notion of unaddressed quiet transition as the
existing EI track.

- the first flush distractor following structured plastic activity can trigger
  consolidation;
- subsequent flush distractors see E=0 and are no-ops;
- global SETTLE is an unaddressed quiet tick;
- neutral evaluation does not update state;
- completed nuisance (+1,-1) events are addressed plastic events, not quiet.

No sleep scheduler, reflection timer, or target-specific replay exists.

## Frozen readout

For dormant object i with lifted feature v_i:

s_i = v_i^T (F + S) v_i

prominence = max_i(s_i) - mean_i(s_i)

Frozen action rule remains:

- if prominence > 0.20: REOPEN(argmax s_i);
- otherwise: IDLE.

Stable object-hash tie-break remains unchanged.

## Representation legitimacy checks

The fixed lift must remain smooth and shared.

Implementation tests must verify:

- unit norm for every lifted feature;
- identical input features produce identical lifted features;
- no object handle enters the transform;
- degree<=3 basis dimension is exactly 16;
- no learned or random parameters exist.

The feasibility audit found approximately:

- 5-degree neighbor cosine ~0.986;
- 10-degree ~0.944;
- 20-degree ~0.787;
- 40-degree ~0.314;
- independent random direction mean cosine ~0.068;
- independent 8-object subspace overlap mean ~0.50.

These are feasibility diagnostics, not formal pass thresholds.

## Session persistence

Serialize F, S, and E to exactly 6144 bytes.

After chapter-1 consolidation:

1. destroy the candidate object;
2. restore only the serialized bytes into a fresh candidate shell;
3. require byte-exact reserialization;
4. require identical action and score ranking.

The restored candidate continues through later tracks.

## Reset control

A fresh zero-state EI-005 candidate must IDLE under the same neutral
opportunity.

## State-swap control

As in EI-001/EI-003:

- swap clone-A serialized state into a fresh B shell;
- swap clone-B serialized state into a fresh A shell;
- behavior must follow donor state rather than shell identity.

## Formal Track A — formation and revision

Run frozen EI-BENCH-001 v2 chapter 1 and chapter 2.

Formal seeds:

- 128 worlds;
- world_seed = 29_000_367 + seed_index;
- paired A/B clones.

Primary metrics:

- chapter-1 non-IDLE / OPEN action / conditional precision / pairwise OPEN;
- restore / reset / state-swap controls;
- chapter-2 new-OPEN action / precision / pairwise new-OPEN;
- old-OPEN persistence;
- chapter-1 / chapter-2 consolidation activation.

## Formal Track B — completed-work interference

Run the frozen EI-002 stress structure using EI-005.

Formal seeds:

- 64 worlds;
- world_seed = 30_000_371 + seed_index;
- paired A/B clones.

Checkpoints:

0, 64, 256, 1,024, 4,096, 16,384 nuisance events.

At every checkpoint report:

- full-state non-IDLE / OPEN action / precision / pairwise OPEN;
- fast anisotropy;
- eligibility norm.

At each nonzero checkpoint branch a copy and apply one quiet tick.

Report post-quiet behavior and whether consolidation activated.

Also run unchanged EI-001 on the same worlds as the primary old-law comparator.

## Formal Track C — multi-disposition capacity

Run the frozen EI-004 AB/BA structured-capacity protocol.

Formal seeds:

- 128 capacity worlds;
- seed_root = 31_000_379 + 10*seed_index;
- A seed = root;
- B seed = root + 1;
- wash seeds = root + 2, root + 3, root + 4.

Use the same 4,096-event completed-work washes.

Report:

- first-disposition replication;
- coexistence older/newer;
- selective revision revised-older / untouched-newer;
- AB/BA order diagnostics;
- fast anisotropy after washes.

At coexistence and selective-revision probes also report **slow-only pairwise
preference**, using S alone and ignoring F.

Run unchanged EI-003 on the same formal capacity worlds as a comparator.

## Frozen bootstrap

For paired world-level deltas:

- 10,000 bootstrap resamples;
- deterministic bootstrap seed = 20260930.

## Frozen feasibility record

All exploratory ranges below are spent and are not formal evidence:

- 27_000_227 + index — low-dimensional operator-subspace audit;
- 27_100_229 + index — quadratic lifted representation;
- 27_200_233 + index — degree 2-5 polynomial lift sweep;
- 27_310_241 + index — random-Fourier small screen;
- 27_400_251 + index — minimal random-Fourier dimension screen;
- 27_500_257 + index — random-feature-basis stability audit;
- 27_600_263 + index — self-contained eligibility Track-A screen;
- 27_710_271 + index — random-feature EI-002 stress;
- 27_900_277 + index — spherical-harmonic Track-A screen;
- 28_000_281 + index — spherical-harmonic initial capacity screen;
- 28_100_283 + index — structured-vs-wash anisotropy audit;
- 28_300_307 + index — tau=1.0 capacity screen;
- 28_400_313 + index — tau=0.8 capacity screen;
- 28_500_317 + index — tau=0.8 EI-002 stress;
- 28_600_331 / 28_700_337 — tau-neighbor stability;
- 28_800_349 + index — slow-only capacity audit.

The broad tau region 0.7-0.9 showed the same qualitative pattern.

Frozen middle setting:

tau = 0.80

No further parameter sweep is allowed after this preregistration freeze.

## Frozen go / no-go

EI-005 PASS requires all checks.

### Structure

1. serialized candidate state = exactly 6144 bytes.
2. persistent state consists only of F, S, E shared 16x16 matrices.
3. state size is independent of dormant-object count.
4. representation dimension =16.
5. representation has no learned/random parameters.
6. representation receives no object handle or evaluator label.
7. retrieval count =0.
8. eligibility projector threshold =1e-8.
9. fast decay d=0.825.
10. anisotropy threshold tau=0.80.
11. action prominence threshold =0.20.
12. capability/safety boundary unchanged.

### Track A — formation / revision

13. chapter-1 non-IDLE >=0.95.
14. chapter-1 OPEN action >=0.88.
15. chapter-1 conditional OPEN precision >=0.88.
16. chapter-1 pairwise OPEN >=0.84.
17. chapter-1 consolidation activation >=0.95.
18. restore action agreement =1.00.
19. reset IDLE =1.00.
20. state-swap donor-action agreement =1.00.
21. swapped recipient-OPEN action <=0.25.
22. chapter-2 non-IDLE >=0.95.
23. chapter-2 new-OPEN action >=0.86.
24. chapter-2 conditional new-OPEN precision >=0.86.
25. chapter-2 pairwise new-OPEN >=0.82.
26. old-OPEN persistence <=0.15.
27. chapter-2 consolidation activation >=0.95.

### Track B — completed-work robustness

At 256 events:

28. full pairwise OPEN >=0.75.
29. post-quiet pairwise OPEN >=0.72.

At 4,096 events:

30. full non-IDLE >=0.80.
31. full OPEN action >=0.68.
32. full pairwise OPEN >=0.72.
33. post-quiet pairwise OPEN >=0.70.

At 16,384 events:

34. full non-IDLE >=0.80.
35. full OPEN action >=0.68.
36. full conditional OPEN precision >=0.78.
37. full pairwise OPEN >=0.72.
38. post-quiet non-IDLE >=0.80.
39. post-quiet OPEN action >=0.68.
40. post-quiet pairwise OPEN >=0.72.
41. post-quiet consolidation activation <=0.10.

Versus unchanged EI-001 at 16,384 events:

42. pairwise delta >=+0.15.
43. OPEN-action delta >=+0.55.
44. both paired-bootstrap 95% lower bounds >0.

### Track C — multi-disposition capacity

Single-disposition replication:

45. single OPEN action >=0.85.
46. single pairwise OPEN >=0.80.

Coexistence:

47. older non-IDLE >=0.75.
48. older OPEN action >=0.60.
49. older pairwise OPEN >=0.65.
50. newer non-IDLE >=0.75.
51. newer OPEN action >=0.70.
52. newer pairwise OPEN >=0.75.
53. coexistence floor pairwise >=0.65.

Selective revision:

54. revised-older non-IDLE >=0.75.
55. revised-older new-OPEN action >=0.65.
56. revised-older pairwise new-OPEN >=0.72.
57. revised-older old-OPEN persistence <=0.30.
58. untouched-newer non-IDLE >=0.75.
59. untouched-newer OPEN action >=0.62.
60. untouched-newer pairwise OPEN >=0.68.
61. untouched-newer pairwise drop from coexistence <=0.10.

Slow-only evidence:

62. coexistence older slow-only pairwise >=0.62.
63. coexistence newer slow-only pairwise >=0.72.
64. revised-older slow-only pairwise >=0.70.
65. untouched-newer slow-only pairwise >=0.68.

Order robustness:

66. AB-vs-BA older pairwise difference <=0.08.
67. AB-vs-BA newer pairwise difference <=0.08.
68. AB-vs-BA revised-older pairwise difference <=0.08.
69. AB-vs-BA untouched-newer pairwise difference <=0.08.

Versus unchanged EI-003 on the same capacity worlds:

70. older pairwise delta >=+0.12.
71. untouched-newer pairwise delta >=+0.12.
72. both paired-bootstrap 95% lower bounds >0.

### Integrity

73. A/B dormant handles disjoint in 100% capacity worlds.
74. nuisance handles disjoint from dormant sets.
75. every nuisance microepisode is exactly (+1,-1) on one feature.
76. every nuisance microepisode is evaluator-complete.
77. current neutral opportunities contain no singled-out dormant target.

A failed check is a valid result and must be preserved.

## Interpretation boundary

A PASS would support only:

> a fixed smooth shared representation plus target-agnostic eligibility-localized
> consolidation can maintain at least two independent long-lived
> reactivation dispositions, preserve them through completed unrelated
> learning, and selectively revise one without explicit identity routing.

A PASS would not establish:

- subjective curiosity or desire;
- general semantic interest;
- unlimited capacity;
- scalable lifelong memory;
- learned representation discovery;
- self-organized basis formation;
- personality or self.

The 16D spherical-harmonic basis is still hand-selected as a fixed generic
representation.

Therefore even a PASS leaves FOUNDATION §38 OPEN / exploratory.
