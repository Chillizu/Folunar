# EI-BASIN-029 adaptive weighted k=8 proposal-budget frontier result v1

Status: **DEVELOPMENT-NO-GO**

Design freeze:

`0692506 Design EI-BASIN-029 proposal budget frontier`

Implementation freeze:

`255321e Implement EI-BASIN-029 proposal budget development`

## Purpose

EI-BASIN-029 tested whether the formally supported adaptive weighted k=8
mechanism can reduce the number of calibration-fast proposals below 16 while
keeping the expensive owner-boundary budget fixed at 8.

The candidate family was frozen before execution:

- runtime proposal budgets M=8..15;
- M=16 as an integrity baseline;
- proposal schedule = prefix indices 0..M-1;
- selector and convex weights may read only those M generated proposals;
- full-16 fast/boundary information is evaluator-only.

## Development source

Only the already-spent pre-EI-BASIN-024 geometry population was used:

- N6: 172 states;
- N8: 216 states;
- N10: 203 states;
- total: 591 states.

The artifact records:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`
- `candidate_runtime_reads_suffix_proposals = false`

No future outcome entered proposal selection, support selection, weighting, or
development scoring.

## Integrity baseline

The M=16 implementation exactly reproduced the historical adaptive weighted
k=8 development metrics:

- worst coordinate nRMSE: **0.09998486302433728**
- mean coordinate nRMSE: **0.09664146760010252**
- worst probability-cell RMSE: **0.03149426989139483**
- mean probability-cell RMSE: **0.02452675638838783**

All four deltas against the frozen reference were exactly **0.0**.

Therefore the proposal-budget implementation is aligned with the established
EI-BASIN-022/023 mechanism at M=16.

## Frozen GO gate

A reduced proposal budget had to retain at least 75% of the reconstruction
improvement from the historical fixed-eight B8G baseline to adaptive weighted
k8.

Frozen ceilings:

- worst coordinate nRMSE <= **0.10898814726825296**
- mean coordinate nRMSE <= **0.10599135070007688**
- worst probability-cell RMSE <= **0.033483452418546125**
- mean probability-cell RMSE <= **0.02672106729129087**

All four were required.

## Proposal frontier

| M | proposal ratio | search combos | worst coord nRMSE | mean coord nRMSE | worst prob RMSE | mean prob RMSE | verdict |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 8 | 0.5000 | 1 | 0.185074 | 0.164200 | 0.059483 | 0.040795 | FAIL 4/4 |
| 9 | 0.5625 | 9 | 0.158722 | 0.153090 | 0.060289 | 0.039297 | FAIL 4/4 |
| 10 | 0.6250 | 45 | 0.150593 | 0.142887 | 0.047636 | 0.035991 | FAIL 4/4 |
| 11 | 0.6875 | 165 | 0.141282 | 0.137231 | 0.048900 | 0.034694 | FAIL 4/4 |
| 12 | 0.7500 | 495 | 0.124232 | 0.116869 | 0.034617 | 0.028042 | FAIL 4/4 |
| 13 | 0.8125 | 1287 | 0.124180 | 0.114857 | 0.037443 | 0.026984 | FAIL 4/4 |
| 14 | 0.8750 | 3003 | 0.113574 | 0.112134 | 0.033217 | 0.025561 | FAIL 2/4 |
| 15 | 0.9375 | 6435 | 0.113617 | 0.105013 | 0.034635 | 0.026609 | FAIL 2/4 |
| 16 | 1.0000 | 12870 | 0.099985 | 0.096641 | 0.031494 | 0.024527 | integrity baseline |

No M<16 passed all four gates.

Therefore:

# **EI-BASIN-029 = DEVELOPMENT-NO-GO**

No reduced-prefix proposal budget may advance to a fresh transfer test under
this candidate family.

## Near-frontier behavior

M=14:

- passes both probability-reconstruction gates;
- fails both coordinate gates;
- worst coordinate nRMSE: **0.113574**;
- mean coordinate nRMSE: **0.112134**.

M=15:

- passes mean coordinate and mean probability gates;
- fails worst coordinate and worst probability gates;
- worst coordinate nRMSE: **0.113617**;
- worst probability-cell RMSE: **0.034635**.

The frontier is therefore not simply monotonic in every downstream metric.

## Proposal-target drift

As M approaches 16, the prefix target approaches the full-16 fast mean:

- M=12 mean target drift: **0.032223**
- M=13: **0.026585**
- M=14: **0.020856**
- M=15: **0.013916**
- M=16: **0.000000**

However even M=15 changes the selected support substantially.

Mean support overlap with the full-16 adaptive k8 support:

- M=12: **3.954 / 8**
- M=13: **4.044 / 8**
- M=14: **3.983 / 8**
- M=15: **3.976 / 8**
- M=16: **8.000 / 8**

Exact support matches to M=16:

- M=12: **1 / 591**
- M=13: **5 / 591**
- M=14: **17 / 591**
- M=15: **66 / 591**
- M=16: **591 / 591**

Thus dropping even one proposal changes the runtime target enough to reorganize
the combinatorial support in most states.

## Mechanistic interpretation

The full-16 proposal set serves two roles:

1. it provides candidate contexts;
2. its mean defines the fast-geometry target used to choose and weight the
   eight expensive boundary contexts.

Reducing M changes both roles simultaneously.

The spent evidence indicates that the second role is important: even when only
one proposal is removed, the target shift can produce a substantially
different selected support and worse B16 reconstruction.

This does not prove that 16 proposals are globally minimal. It proves only
that the frozen **prefix-M / mean-of-M target** family does not meet the
predeclared reconstruction standard for any M<16.

## Research decision

Do not open a fresh reduced-proposal transfer bank for EI-BASIN-029.

Do not relax the 75%-retention gate.

Do not try another proposal ordering merely to chase this spent population.

The next higher-information compute frontier is:

> keep all 16 calibration-fast proposals and the supported weighted-k8
> estimator fixed, but replace exhaustive C(16,8)=12870 support enumeration
> with a much cheaper deterministic search procedure.

A natural next candidate is deterministic backward elimination:

1. start from all 16 proposal contexts;
2. target remains the exact full-16 fast mean;
3. repeatedly remove the context whose removal leaves the remaining unweighted
   mean closest to the full target;
4. continue until 8 contexts remain;
5. solve the same convex weights on those 8;
6. keep the expensive boundary budget at 8.

This preserves the full proposal target while reducing support-search
candidates from 12870 to only 100 removal evaluations.

Raw artifacts:

`runs/ei-basin029-proposal-budget-frontier-v1/`
