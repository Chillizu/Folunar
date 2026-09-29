# EI-BASIN-029 adaptive weighted k=8 proposal-budget frontier design v1

Status: **DEVELOPMENT DESIGN / OUTCOME-INDEPENDENT**

EI-BASIN-024 formally established transfer support for adaptive weighted k=8
using:

- 16 calibration-fast proposals;
- 8 expensive owner-boundary evaluations;
- exhaustive 8-of-16 fast-geometry support search;
- convex fast-barycenter weighting.

EI-BASIN-027/028 indicate that further minor reductions in the expensive
boundary-evaluation budget are not currently justified by the spent geometry.
The next compute question is therefore the **proposal budget**.

## Question

How many calibration-fast proposals are needed before the already-supported
adaptive weighted k=8 mechanism retains a strong enough geometry reconstruction
profile to justify a fresh transfer test?

## Candidate family

Proposal budgets:

`M in {8,9,10,11,12,13,14,15}`

Integrity baseline:

`M = 16`

For each state and each M:

1. generate only calibration-fast contexts with indices `0 .. M-1`;
2. define the runtime target as the mean of those M generated fast vectors;
3. enumerate all `C(M,8)` eight-context subsets;
4. choose the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast mean and the M-proposal target;
5. on that selected eight-context support, solve nonnegative sum-to-one convex
   weights minimizing weighted-fast barycenter distance to the same M-proposal
   target;
6. evaluate owner-boundary distance on exactly those 8 selected contexts;
7. define the weighted coordinate `B8w_M`;
8. map `B8w_M` through the unchanged frozen EI-BASIN-016 boundary model.

Crucially, a candidate at budget M may **not** read or reconstruct proposal
indices `M .. 15` during support selection or weighting.

The full 16-context fast mean and full B16 boundary coordinate may be used only
as **spent-development evaluators**, never as candidate runtime inputs.

The prefix schedule is intentional: proposal indices are independently seeded,
so stopping after M contexts corresponds to a real reduction in calibration
work without introducing a root- or data-dependent proposal-selection rule.

## Development source

Use only the already-spent pre-EI-BASIN-024 geometry population:

- N6: 172 states;
- N8: 216 states;
- N10: 203 states;
- total: 591 states.

Allowed evaluator information:

- cached full-16 owner-boundary geometry;
- full-16 fast vectors for offline evaluator diagnostics only;
- frozen EI-BASIN-016 model for B-to-probability reconstruction.

Forbidden for candidate construction:

- EI-BASIN-024 future outcomes;
- EI-BASIN-026 future outcomes;
- any future rollout or re-expression statistic;
- outcome log loss/Brier;
- future owner identity;
- proposal indices >= M;
- regime-specific tuning.

Artifact must record:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`

## Frozen integrity baseline

The M=16 implementation must reproduce the established EI-BASIN-023 adaptive
weighted k=8 development metrics to numerical tolerance.

Historical adaptive weighted k=8 geometry metrics:

- worst-regime coordinate nRMSE:
  **0.09998486302433728**
- mean-regime coordinate nRMSE:
  **0.09664146760010252**
- worst regime×block probability RMSE:
  **0.03149426989139483**
- mean regime×block probability RMSE:
  **0.02452675638838783**

If M=16 does not reproduce these metrics, EI-BASIN-029 is invalid and no
proposal-budget conclusion may be drawn.

## Frozen development GO gate

The reduced-proposal candidate must retain at least **75% of the reconstruction
improvement** that adaptive weighted k=8 achieved over the historical
geometry-only fixed-eight B8G baseline.

Historical B8G metrics:

- worst-regime coordinate nRMSE: **0.135998**
- mean-regime coordinate nRMSE: **0.134041**
- worst regime×block probability RMSE: **0.039451**
- mean regime×block probability RMSE: **0.033304**

For each metric independently, the acceptance ceiling is:

`k8_metric + 0.25 * (B8G_metric - k8_metric)`

Frozen ceilings:

1. worst-regime coordinate nRMSE <=
   **0.10898814726825296**
2. mean-regime coordinate nRMSE <=
   **0.10599135070007688**
3. worst regime×block probability RMSE <=
   **0.033483452418546125**
4. mean regime×block probability RMSE <=
   **0.02672106729129087**

A budget M is **GO-CANDIDATE** only if all four gates pass.

No single metric, average score, or secondary diagnostic may rescue a failed
budget.

## Frontier selection

All budgets M=8..15 are frozen before execution.

After execution:

- report every budget, regardless of result;
- define the **proposal-frontier candidate** as the smallest M that passes all
  four gates;
- if no M<16 passes, status is `DEVELOPMENT-NO-GO`;
- do not introduce an unregistered intermediate M, alternative proposal order,
  new hash salt, or relaxed threshold after seeing the results.

The chosen M is a development candidate only. It is not transfer evidence.

## Diagnostics

For each M report:

- per-regime B8w_M vs B16 RMSE / nRMSE / MAE / bias / Spearman;
- regime×block frozen-probability reconstruction RMSE / MAE / bias;
- support diversity;
- support overlap with the full-16 adaptive k8 support;
- weight effective sample size and maximum weight;
- weighted-fast residual to the M-proposal target;
- M-proposal target drift relative to the full-16 fast mean;
- boundary support inclusion frequencies;
- compute ratios relative to M=16:
  - proposal count M/16;
  - support-search combinations C(M,8)/C(16,8).

These diagnostics cannot alter the frozen verdict.

## Fresh-test boundary

Only the smallest passing M may advance to a new fresh transfer
preregistration.

Before any fresh world is opened:

- freeze the proposal budget and prefix schedule;
- freeze the selector and convex weight rule;
- use new seed namespaces;
- keep the expensive boundary budget fixed at 8;
- keep the frozen EI-BASIN-016 model unchanged;
- preregister population and primary outcome criteria.

## Scientific scope

A GO means only that a reduced proposal budget is a credible geometry candidate
for fresh transfer validation.

It does not prove:

- transfer at that proposal budget;
- that the selected M is globally minimal under other proposal schedules;
- that prefix ordering is optimal;
- that exhaustive subset search is necessary;
- that proposal generation is the dominant wall-clock cost;
- generality outside the tested N6/N8/N10 development geometry.
