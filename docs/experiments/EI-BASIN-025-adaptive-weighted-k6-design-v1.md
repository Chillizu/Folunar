# EI-BASIN-025 adaptive weighted k=6 budget-frontier design v1

Status: **DEVELOPMENT DESIGN / OUTCOME-INDEPENDENT**

This stage begins only after EI-BASIN-024 formally established that the frozen
state-adaptive weighted eight-context compressor transfers across N6/N8/N10.

EI-BASIN-024 outcomes must not be used to tune the k=6 candidate.

## Question

Can the same pre-outcome calibration-fast geometry support a useful
**six-boundary-evaluation** approximation to full B16?

This is a budget-frontier question, not another fixed-subset search.

## Development source

Use only the already-spent pre-EI-BASIN-024 N6/N8/N10 geometry populations:

- N6: 172 primary states;
- N8: 216 primary states;
- N10: 203 primary states;
- total: 591 states.

Allowed inputs:

- spent eligibility rows;
- frozen 16-context boundary-geometry cache;
- deterministically reconstructed calibration-fast proposals;
- frozen EI-BASIN-016 boundary-model coefficients for B-to-probability
  reconstruction only.

Forbidden during candidate development:

- EI-BASIN-024 outcomes;
- any re-expression count/rate;
- future rollout;
- outcome log loss or Brier score;
- future owner identity;
- regime-specific outcome tuning.

The development artifact must record:

`outcomes_read = false`

## Frozen candidate class

For each state:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,6)=8008` six-context subsets;
3. select the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast mean and the full-16 fast mean;
4. on those six selected fasts solve nonnegative sum-to-one convex weights
   minimizing weighted-fast barycenter distance to the full-16 fast mean;
5. evaluate the already-cached boundary values on those six selected contexts;
6. define `B6w` as the convex weighted boundary mean.

Weight solve:

- SLSQP;
- uniform 1/6 initialization;
- bounds [0,1];
- exact equality sum(w)=1;
- ftol = 1e-14;
- maxiter = 300;
- no regularizer;
- no learned correction;
- no regime-specific parameter.

## Comparator

The minimum credibility bar is the previously developed geometry-only fixed
eight-context B8G baseline:

`B8G = [0,1,2,3,4,7,10,11]`

Frozen B8G development metrics:

- worst-regime coordinate nRMSE: **0.135998**
- mean-regime coordinate nRMSE: **0.134041**
- worst regime×block frozen-probability RMSE: **0.039451**
- mean regime×block frozen-probability RMSE: **0.033304**

Rationale:

A six-boundary candidate should not receive a fresh outcome experiment merely
for being cheaper. It should first show that state-adaptive weighting recovers
at least the reconstruction quality already available from a fixed eight-point
geometry baseline.

## Predeclared development GO gate

EI-BASIN-025 development is **GO-CANDIDATE** only if all four conditions pass:

1. worst-regime nRMSE(B6w,B16) <= **0.135998**;
2. mean-regime nRMSE(B6w,B16) <= **0.134041**;
3. worst regime×block RMSE(p(B6w)-p(B16)) <= **0.039451**;
4. mean regime×block RMSE(p(B6w)-p(B16)) <= **0.033304**.

If any condition fails:

`DEVELOPMENT-NO-GO`

and do **not** open a fresh k=6 outcome bank.

No threshold may be relaxed after results.

## Descriptive diagnostics

Report but do not use to rescue a failed gate:

- per-regime RMSE / nRMSE / MAE / bias;
- per-cell frozen-probability RMSE / MAE / bias;
- Spearman(B6w,B16);
- selected-subset diversity;
- context inclusion frequencies;
- weight effective sample size;
- maximum single weight;
- uniform vs weighted fast-barycenter error;
- comparison to adaptive weighted k=8.

## Fresh-test boundary

A fresh EI-BASIN-025 transfer experiment may be designed only if the
outcome-independent GO gate passes.

Even then:

- the k=6 algorithm must be frozen before any new formal root;
- EI-BASIN-024 outcomes remain forbidden for candidate tuning;
- any fresh contract requires new seed namespaces and preregistration.

## Scientific scope

A GO would mean only that six weighted adaptive boundary evaluations are a
credible candidate for fresh validation.

It would not mean that k=6 transfers, that k=6 is minimal, or that proposal
generation cost has been solved.
