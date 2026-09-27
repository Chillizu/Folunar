# EI-BASIN-020 post-freeze B8P spent outcome sanity v1

Status: **SPENT SANITY ONLY / NO FRESH CLAIM**

Upstream formal verdicts remain unchanged:

- EI-BASIN-018: SUPPORT
- EI-BASIN-019 N6: TRANSFER-SUPPORT
- EI-BASIN-019 N10: TRANSFER-NO-SUPPORT
- EI-BASIN-019 overall: NO-SUPPORT

## Freeze chronology

The probability-preserving candidate was frozen before any outcome inspection:

- candidate:
  `B8P = [0,4,6,8,9,12,13,15]`
- freeze commit:
  `ee61e1e Freeze EI-BASIN-020 probability-preserving B8 candidate`

Selection inputs were outcome-independent:

- eligibility rows;
- cached 16-context boundary geometry;
- frozen EI-BASIN-016 boundary-model parameters.

No re-expression outcome was used to choose B8P.

## Post-freeze spent sanity

After the freeze, already-spent N6/N8/N10 outcomes were inspected only to
decide whether a future fresh B8P validation was worth running.

No model was refit.

### N6

Mean log loss:

- q50: **0.564303**
- old B8: **0.489552**
- B8P: **0.490759**
- B16: **0.488375**

B8P over q50:

- mean **+0.073544**
- one-sided lower95 **+0.037041**

B8P minus B16:

- mean **+0.002384**
- one-sided upper95 **+0.008146 < 0.01**

Spent sanity: **passes the old transfer shape**.

### N8

Mean log loss:

- q50: **0.604269**
- old B8: **0.503995**
- B8P: **0.500230**
- B16: **0.502089**

B8P over q50:

- mean **+0.104039**
- one-sided lower95 **+0.052074**

B8P minus B16:

- mean **-0.001859**
- one-sided upper95 **+0.004261 < 0.01**

Spent sanity: **passes the old transfer shape**.

### N10

Mean log loss:

- q50: **0.527217**
- old B8: **0.490864**
- B8P: **0.489165**
- B16: **0.477445**

B8P over q50:

- mean **+0.038052**
- one-sided lower95 **-0.014382**

B8P minus B16:

- mean **+0.011720**
- one-sided upper95 **+0.018128 > 0.01**

Spent sanity: **fails**.

Thus the outcome-independent probability-preserving selector improves geometric
and probability reconstruction but does not repair the N10 predictive transfer
failure.

## Interpretation

Two outcome-independent selector objectives have now failed to produce a
compelling eight-context N10 rescue:

1. raw B16-coordinate reconstruction (B8G);
2. frozen B16-probability reconstruction (B8P).

Therefore do not continue searching 8-context subsets against spent N10
outcomes.

The remaining ambiguity is more fundamental:

- compression may be regime-sensitive;
- the frozen full B16 probability model may itself undergo meaningful transfer
  shift at N10;
- both effects may coexist.

## Next step

Before any new compressed-context fresh experiment, formally test **full B16
transfer** across the N6 and N10 pool-size regimes with a fresh preregistered
contract.

This separates:

- reaction-coordinate/model transfer; from
- compression transfer.

If B16 fails fresh N10 transfer, subset optimization is not the primary issue.

If B16 succeeds but compressed variants fail, the failure localizes to
compression.

Do not alter B8G or B8P after this sanity check.
