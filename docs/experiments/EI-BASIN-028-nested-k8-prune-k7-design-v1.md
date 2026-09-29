# EI-BASIN-028 nested k8-prune weighted k=7 development design v1

Status: **DEVELOPMENT DESIGN / OUTCOME-INDEPENDENT**

EI-BASIN-027 direct global 7-of-16 selection returned DEVELOPMENT-NO-GO:
coordinate reconstruction improved over k=6, but the frozen worst-cell
probability RMSE gate failed at N8 block 3.

The reporting-only spent diagnostic then showed:

- k=7 weighted-fast error improved in all 53 N8 block-3 states;
- downstream probability absolute error improved in 26 and worsened in 27;
- mean k6/k7 support overlap was only 3.96 contexts;
- k7 contained the full k6 support in only 13/53 states.

This motivates a support-continuity mechanism test rather than threshold
relaxation.

## Question

Can a **k=7 child of the already-supported adaptive k=8 support** preserve the
benefit of the extra budget while avoiding the support discontinuity of an
independently solved global 7-of-16 subset?

## Development source

Use only the same already-spent pre-EI-BASIN-024 geometry populations:

- N6: 172 states;
- N8: 216 states;
- N10: 203 states;
- total: 591.

Allowed inputs:

- spent eligibility rows;
- frozen 16-context boundary-geometry cache;
- reconstructed calibration-fast proposals;
- frozen EI-BASIN-022 adaptive k=8 selector;
- frozen EI-BASIN-016 boundary-model coefficients for B-to-probability
  reconstruction.

Forbidden:

- EI-BASIN-024 future outcomes;
- EI-BASIN-026 future outcomes;
- any future rollout or re-expression statistic;
- outcome log loss/Brier;
- future owner identity;
- boundary values during support selection;
- regime-specific tuning.

Artifact must record:

- `outcomes_read = false`
- `ei_basin024_outcomes_read = false`
- `ei_basin026_outcomes_read = false`

## Frozen nested k=7 candidate

For each state:

1. generate the same 16 calibration-fast proposals;
2. obtain the frozen EI-BASIN-022 adaptive k=8 support;
3. enumerate exactly its 8 possible seven-context children, each formed by
   dropping one context from that k=8 support;
4. for each child, solve nonnegative sum-to-one convex weights minimizing
   weighted-fast barycenter distance to the full-16 fast barycenter;
5. choose the child with minimum weighted-fast residual;
6. break exact residual ties by lexicographic child tuple;
7. evaluate owner-boundary values only on that selected seven-context child;
8. define `B7n` as the convex weighted boundary mean.

The selected k=7 support must therefore be a strict subset of the frozen k=8
support for every state.

Weight solver:

- SLSQP;
- uniform 1/7 initialization;
- [0,1] bounds;
- exact sum(w)=1;
- ftol 1e-14;
- maxiter 300;
- no regularizer;
- no learned correction;
- no regime-specific parameter.

## Frozen development gate

Use **exactly the same four outcome-independent gates frozen for
EI-BASIN-027**. No threshold is changed after seeing the 027 result.

GO-CANDIDATE iff all pass:

1. worst-regime nRMSE(B7n,B16) <= **0.132273**;
2. mean-regime nRMSE(B7n,B16) <= **0.127659**;
3. worst regime×block RMSE(p(B7n)-p(B16)) <= **0.038396**;
4. mean regime×block RMSE(p(B7n)-p(B16)) <= **0.029142**.

If any fails:

`DEVELOPMENT-NO-GO`

No secondary diagnostic may rescue a failed gate.

## Descriptive diagnostics

Report:

- all coordinate/probability reconstruction metrics;
- comparison to direct k=7 (EI-BASIN-027);
- comparison to adaptive weighted k=8;
- k7 child identity and dropped k8 context;
- weight effective sample size;
- max weight;
- fast-barycenter residual;
- child-selection diversity;
- whether downstream probability-cell monotonicity improves.

## Fresh-test boundary

Only a GO-CANDIDATE may advance to a new fresh transfer experiment.

Any future transfer test must use:

- a separately frozen implementation;
- new seed namespaces;
- preregistration before opening roots;
- the same strict 0.01 non-inferiority interpretation unless a new scientific
  question is explicitly designed before data opening.

## Scientific scope

A GO would support only the claim that support nesting is a credible
outcome-independent way to stabilize the seven-evaluation approximation.

It would not establish transfer, minimality, or generality beyond the tested
development geometry.
