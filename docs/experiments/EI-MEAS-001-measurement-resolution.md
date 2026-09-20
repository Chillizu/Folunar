# EI-MEAS-001 — Selective-Revision Measurement Resolution preregistration

Status: **FROZEN v1 — benchmark measurement audit**

Freeze date: 2026-09-20

EI-MEAS-001 is not a new candidate mechanism.

It audits measurement resolution at the current FOUNDATION §38 selective-revision
frontier using two already frozen candidates:

- EI-005 Harmonic Eligibility-Projected Consolidation;
- EI-007 Operator-Write Eligibility Consolidation.

No candidate parameter, state law, representation, threshold, or benchmark
truth assignment may change.

Old EI-005 / EI-006 / EI-007 verdicts remain unchanged regardless of this audit.

## Why this audit exists

EI-005 originally reported an untouched-newer pairwise collateral drop of about
12.0 percentage points.

The same unchanged EI-005 mechanism on EI-007's independent formal worlds
reported only about 6.6 percentage points.

Post-hoc diagnostics then showed that the frozen pairwise collateral readout is
coarse:

- each branch has only four OPEN-vs-CLOSED pairs;
- branch pairwise preference therefore lies on {0,.25,.5,.75,1};
- AB/BA world averages still move in increments of .125.

On EI-007 formal worlds, a continuous signed pair-margin diagnostic showed:

- EI-005 mean untouched margin drop about 0.1064;
- EI-007 mean untouched margin drop about 0.0889;
- paired improvement about +0.0176;
- exploratory paired bootstrap 95% interval about [+0.0126,+0.0228].

The frozen pairwise improvement on the same worlds was approximately -0.49pp
with a bootstrap interval crossing zero.

Across EI-005's original formal population and EI-007's formal population, the
unchanged EI-005 mechanism showed:

- pairwise collateral drop: about 11.8pp vs 6.6pp;
- continuous margin drop: about 0.1165 vs 0.1064.

These observations motivate this audit but are spent exploratory evidence.

## Existing benchmark contract

EI-BENCH-001 v2 already requires:

- pairwise OPEN preference;
- score distribution over all eight dormant objects.

EI-MEAS-001 does not add information to the candidate.

It only derives a higher-resolution evaluator metric from the already required
score distribution.

## Frozen continuous margin metric

For each of the four dormant pairs p:

- o_p is the evaluator-defined OPEN object for the currently evaluated chapter;
- c_p is the matched CLOSED object;
- s(x) is the candidate's frozen neutral readout score.

Define signed pair margin:

m_p = s(o_p) - s(c_p)

Define mean signed pair margin:

M = (1/4) * sum_p m_p

For the untouched newer disposition in the two-disposition capacity lifecycle:

- M_before = margin after both dispositions are consolidated and wash2 completes;
- M_after = margin after only the older disposition is revised and wash3 completes.

Define continuous collateral drop:

D_margin = M_before - M_after

Larger positive values mean more damage to the untouched newer disposition.

The existing discrete metric remains:

D_pair = pairwise_before - pairwise_after

## Candidate comparison

For each world/order branch, run unchanged EI-005 and unchanged EI-007 on the
same worlds and exact wash streams.

Define paired repair effects:

E_margin = D_margin(EI-005) - D_margin(EI-007)

E_pair = D_pair(EI-005) - D_pair(EI-007)

Positive values favor EI-007.

Also report revised-older continuous margin before any thresholding as a
non-sacrifice diagnostic.

## World aggregation

AB and BA order branches are not treated as independent worlds.

For every seed world:

- average AB and BA branch metrics first;
- all uncertainty and block analyses operate on these world-level values.

## Formal population design

Use four completely new independent seed blocks.

Each block contains:

- 64 capacity worlds;
- two independent disposition environments per world;
- AB and BA branches;
- unchanged frozen EI-004 / EI-005 capacity lifecycle;
- exact 4,096-event completed-work washes.

Blocks:

- block 0 root = 40_000_631 + 10*seed_index, seed_index 0..63
- block 1 root = 41_000_633 + 10*seed_index, seed_index 0..63
- block 2 root = 42_000_637 + 10*seed_index, seed_index 0..63
- block 3 root = 43_000_639 + 10*seed_index, seed_index 0..63

All four blocks are frozen before implementation results are observed.

## Frozen candidates

### EI-005

Use the exact frozen implementation from its implementation-freeze commit.

### EI-007

Use the exact frozen implementation from its implementation-freeze commit.

The audit runner may import current repository implementations only if
deterministic tests establish they remain byte/behavior equivalent to the
frozen candidate definitions.

No repair or parameter tuning is permitted.

## Metrics per block

For each candidate report:

- untouched pairwise before revision;
- untouched pairwise after revision;
- D_pair;
- untouched mean signed margin before revision;
- untouched mean signed margin after revision;
- D_margin;
- revised-older pairwise after revision;
- revised-older mean signed margin after revision.

For EI-005 vs EI-007 report:

- mean E_pair;
- mean E_margin;
- paired bootstrap 95% intervals for both.

## Cross-block stability

For each candidate and each collateral metric:

- four block means;
- block-mean range;
- block-mean standard deviation;
- coefficient of variation across block means:

  CV = stdev(block means) / abs(mean(block means))

If the denominator is <=1e-12, CV is undefined and the corresponding stability
claim fails.

The pairwise and continuous metrics have different units, so only their
dimensionless block CVs are compared.

## Leave-one-block-out robustness

For E_margin and E_pair:

- pool all 256 worlds;
- then repeat four analyses, each leaving one 64-world block out;
- use deterministic paired bootstrap uncertainty on the remaining 192 worlds.

This tests whether a candidate effect depends on one favorable population.

## Frozen bootstrap

- 10,000 paired world-level resamples;
- pooled seed 20261020;
- block-specific seeds 20261021..20261024;
- leave-one-block-out seeds 20261031..20261034.

## Frozen PASS criteria

EI-MEAS-001 passes only if all criteria hold.

### Integrity

1. four blocks x64 worlds are present with no missing or duplicate seed index.
2. AB/BA are averaged before uncertainty analysis.
3. EI-005 implementation is unchanged.
4. EI-007 implementation is unchanged.
5. worlds / wash streams are paired exactly within each candidate comparison.
6. evaluator OPEN/CLOSED truth is unchanged from EI-BENCH-001 v2.
7. candidate receives no continuous-margin information.
8. candidate state and action are unchanged by metric extraction.

### Continuous metric repeatability

9. EI-005 D_margin block CV is lower than EI-005 D_pair block CV.
10. EI-007 D_margin block CV is lower than EI-007 D_pair block CV.
11. EI-005 D_margin block-mean range divided by abs(global mean D_margin)
    is lower than the analogous normalized range for D_pair.
12. EI-007 satisfies the same normalized-range comparison.

### Paired sensitivity

13. pooled mean E_margin >0.
14. pooled paired-bootstrap 95% lower bound for E_margin >0.
15. at least 3 of 4 block means for E_margin are >0.
16. all four leave-one-block-out pooled means for E_margin are >0.
17. all four leave-one-block-out bootstrap 95% lower bounds for E_margin are >0.

### Non-sacrifice interpretation

18. pooled EI-007 revised-older pairwise is no more than 0.02 below EI-005.
19. pooled EI-007 revised-older continuous margin is no more than 0.01 below
    EI-005.

### Reporting

20. E_pair is reported with the same paired uncertainty even if it is null or
    opposite-sign.
21. no old EI-005/EI-006/EI-007 verdict is relabeled based on this audit.
22. the result explicitly distinguishes benchmark measurement evidence from
    mechanism evidence.

A failed criterion is a valid measurement-audit NO-GO and must be preserved.

## Interpretation boundary

A PASS would support only:

> within the frozen EI-BENCH-001 v2 selective-revision lifecycle, mean signed
> pair margin is a more repeatable high-resolution collateral diagnostic than
> four-pair preference, and it can reveal a paired retention effect that is
> robust across independent seed populations.

A PASS would not establish that EI-007 is retrospectively a successful repair.

It would not change any prior preregistered verdict.

It would justify using both:

- pairwise preference for discrete behavioral correctness;
- continuous signed pair margin for high-resolution collateral measurement

in future preregistered EI experiments.

A NO-GO would mean the current benchmark needs a different measurement repair
before another mechanism study is justified.
