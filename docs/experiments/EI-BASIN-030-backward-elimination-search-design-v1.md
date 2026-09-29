# EI-BASIN-030 backward-elimination k=8 search approximation design v1

Status: **DEVELOPMENT DESIGN / OUTCOME-INDEPENDENT**

EI-BASIN-029 found no acceptable prefix proposal budget below 16 under its
frozen proposal-cost gate. The evidence suggested that the full-16 fast mean is
itself an important target: even M=15 changed the selected support strongly.

EI-BASIN-030 therefore keeps the supported scientific estimator fixed on the
important dimensions:

- 16 calibration-fast proposals;
- exact full-16 fast target;
- 8 expensive owner-boundary evaluations;
- nonnegative sum-to-one convex weighting;
- unchanged EI-BASIN-016 boundary model.

Only the **support-search algorithm** changes.

## Question

Can exhaustive `C(16,8)=12870` subset enumeration be replaced by a
deterministic ~100-evaluation search while retaining nearly all of the
outcome-independent reconstruction quality of the supported adaptive weighted
k=8 mechanism?

## Frozen candidate

### Backward-elimination support search

For each state:

1. generate all 16 frozen calibration-fast proposals;
2. compute the exact full-16 fast barycenter target;
3. initialize the active support to all indices `0..15`;
4. while active support size > 8:
   - enumerate dropping each one currently active context;
   - compute the unweighted mean of each resulting child support;
   - score Euclidean distance from that child mean to the full-16 target;
   - choose the child with minimum distance;
   - break exact ties by lexicographic child tuple;
5. after 8 contexts remain, solve the same frozen nonnegative sum-to-one
   convex weights minimizing weighted-fast barycenter distance to the
   full-16 target;
6. evaluate owner-boundary distance on exactly those 8 contexts;
7. form `B8be`;
8. map `B8be` through the unchanged EI-BASIN-016 boundary model.

Support selection reads only calibration-fast vectors.

It must not read:

- owner-boundary values;
- future outcomes;
- outcome reconstruction errors;
- regime identity as a tuning parameter.

## Search-cost contract

At support sizes 16 down through 9, the candidate evaluates one child per
possible deletion.

Total child-support evaluations:

`16 + 15 + 14 + 13 + 12 + 11 + 10 + 9 = 100`

Exhaustive reference:

`C(16,8) = 12870`

Frozen candidate-search ratio:

`100 / 12870 = 0.00777000777000777`

approximately **0.777%** of the exhaustive candidate count.

The one final 8-variable convex weight solve remains unchanged.

## Development source

Use only the already-spent pre-EI-BASIN-024 geometry population:

- N6: 172 states;
- N8: 216 states;
- N10: 203 states;
- total: 591.

Allowed evaluator information:

- cached full-16 boundary geometry;
- frozen EI-BASIN-016 model;
- exact exhaustive weighted-k8 spent reference.

Forbidden for candidate construction:

- EI-BASIN-024 outcomes;
- EI-BASIN-026 outcomes;
- any future rollout or re-expression statistic;
- boundary values during support search;
- outcome log loss/Brier;
- regime-specific tuning.

Artifact must record:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`
- `selector_reads_boundary_values = false`

## Frozen development GO gate

Because EI-BASIN-030 changes only search algorithm, not proposal or boundary
budget, the approximation must be closer to the supported exhaustive k8
reference than the looser EI-BASIN-029 proposal-budget candidates.

It must retain at least **90% of the reconstruction improvement** from the
historical fixed-eight B8G baseline to exhaustive adaptive weighted k8.

Historical exhaustive adaptive weighted k8 metrics:

- worst coordinate nRMSE: **0.09998486302433728**
- mean coordinate nRMSE: **0.09664146760010252**
- worst probability-cell RMSE: **0.03149426989139483**
- mean probability-cell RMSE: **0.02452675638838783**

Historical B8G metrics:

- worst coordinate nRMSE: **0.135998**
- mean coordinate nRMSE: **0.134041**
- worst probability-cell RMSE: **0.039451**
- mean probability-cell RMSE: **0.033304**

Frozen ceilings:

1. worst coordinate nRMSE <= **0.10358617672190355**
2. mean coordinate nRMSE <= **0.10038142084009227**
3. worst probability-cell RMSE <= **0.03228994290225535**
4. mean probability-cell RMSE <= **0.025404480749549048**

All four must pass.

If any fails:

`DEVELOPMENT-NO-GO`

No metric may be rounded, reweighted, or dropped after execution.

## Diagnostics

Report:

- per-regime coordinate RMSE / nRMSE / MAE / bias / Spearman;
- per-cell frozen-probability RMSE / MAE / bias;
- support overlap with exhaustive 8-of-16 support;
- exact-support-match count;
- convex weight ESS and maximum weight;
- final weighted-fast residual;
- unweighted final-support residual;
- per-removal-step residual trajectory;
- context inclusion frequencies;
- deterministic candidate-evaluation count;
- optional wall-clock microbenchmark, clearly labeled non-scientific.

## Fresh-test boundary

Only if all four gates pass may the backward-elimination selector advance to a
fresh transfer preregistration.

A fresh test must:

- freeze this exact deletion/tie-break rule;
- use new seed namespaces;
- keep 16 proposals and 8 boundary evaluations;
- keep the same convex weight rule and frozen observational model;
- preregister population and primary outcome criteria before opening roots.

## Scientific scope

A GO would support only the claim that the exhaustive support search can be
approximated cheaply enough to justify fresh validation.

It would not prove:

- fresh transfer equivalence;
- exact subset equivalence;
- wall-clock equivalence across hardware;
- that backward elimination is globally optimal;
- that proposal count can be reduced;
- that 8 boundary evaluations are globally minimal.
