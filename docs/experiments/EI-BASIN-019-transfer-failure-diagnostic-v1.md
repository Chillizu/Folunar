# EI-BASIN-019 transfer-failure spent diagnostic v1

Status: **SPENT DIAGNOSTIC ONLY**

Formal verdicts remain unchanged:

- EI-BASIN-018: SUPPORT
- EI-BASIN-019 N6: TRANSFER-SUPPORT
- EI-BASIN-019 N10: TRANSFER-NO-SUPPORT
- EI-BASIN-019 overall: NO-SUPPORT

This diagnostic uses only already-opened N6/N8/N10 populations and outcomes.
It does not open a fresh namespace and cannot rescue EI-BASIN-019.

## Question

Why does frozen B8 fail in the 10-owner / 80-handle regime even though
Spearman(B8,B16) remains high?

Candidate explanations:

1. larger pools increase calibration-context dispersion;
2. decision-relevant basis rank changes;
3. B8 approximates B16 less accurately;
4. the frozen observational model suffers regime calibration shift;
5. the fixed B8 context composition becomes conditionally misaligned with
   outcomes even when average coordinate error remains small.

## Regime reconstruction

Primary spent states reconstructed:

- N6: **172**
- N8: **216**
- N10: **203**

All 16 boundary calibration values were recomputed per state from the frozen
regime-specific seed contracts.

## Decision-relevant basis rank

Observed canonical-basis rank:

- N6: **47 / 172 states**
- N8: **48 / 216 states**
- N10: **48 / 203 states**

Thus basis rank separates N6 from N8/N10, but cannot explain why N10 fails while
N8 supports B8.

Median retained singular-value min/max ratio:

- N6: **0.000973**
- N8: **0.02038**
- N10: **0.05000**

This geometry changes with pool size, but no simple rank-collapse occurs at N10.

## Calibration-context dispersion

Mean within-state standard deviation of the 16 boundary values:

- N6: **0.02890**
- N8: **0.02867**
- N10: **0.03145**

Median:

- N6: **0.02609**
- N8: **0.02480**
- N10: **0.02605**

90th percentile:

- N6: **0.04251**
- N8: **0.04836**
- N10: **0.05211**

N10 has a modestly heavier dispersion tail, but the shift is not large enough
to describe the failure as a simple explosion of context variance.

## B8 versus B16 coordinate approximation

Mean absolute |B8-B16|:

- N6: **0.00690**
- N8: **0.00628**
- N10: **0.00676**

Median absolute error:

- N6: **0.00539**
- N8: **0.00444**
- N10: **0.00471**

90th percentile:

- N6: **0.01408**
- N8: **0.01455**
- N10: **0.01490**

Mean absolute B8/B16 prediction difference:

- N6: **0.02723**
- N8: **0.02573**
- N10: **0.02472**

Therefore N10 does **not** fail because the average B8/B16 coordinate or
probability approximation error suddenly becomes much larger.

## Predictive loss gap

Mean B8-minus-B16 log-loss degradation:

- N6: **+0.001177**
- N8: **+0.001906**
- N10: **+0.013419**

The approximation error magnitude is similar across regimes, but its predictive
consequence is much larger in N10.

## Error/outcome alignment

Let:

    dp = p(B8) - p(B16)

and:

    residual = observed_reexpression_rate - p(B16)

Positive dp*residual means the B8 approximation moves the frozen probability
toward the observed outcome; negative means it moves away.

Mean alignment:

- N6: **+0.000471**
- N8: **+0.000264**
- N10: **-0.001479**

Spearman(dp, residual):

- N6: **+0.0418**
- N8: **-0.0419**
- N10: **-0.1702**

Fraction of states with positive alignment:

- N6: **55.2%**
- N8: **45.8%**
- N10: **42.9%**

Thus in N10, similarly sized B8-vs-B16 probability perturbations are more
systematically aligned in the wrong direction relative to the outcome
residual.

## Loss-tail structure

B8-minus-B16 state-level log-loss penalty:

### N6

- mean **+0.00118**
- median **-0.00041**
- q95 **+0.08629**
- max **+0.18679**

### N8

- mean **+0.00191**
- median **+0.00076**
- q95 **+0.08876**
- max **+0.38029**

### N10

- mean **+0.01342**
- median **+0.00146**
- q95 **+0.11045**
- max **+0.43443**

The N10 median is already positive, so the failure is not solely one outlier.

The ten largest positive N10 penalties account for approximately **81.7%** of
the net B8-minus-B16 loss gap, indicating an important high-leverage tail on
top of the broad directional shift.

## Mean calibration bias

Mean predicted probability minus observed re-expression rate:

### N6

- q50: **-0.04175**
- B8: **+0.02218**
- B16: **+0.02078**

### N8

- q50: **+0.02013**
- B8: **+0.02039**
- B16: **+0.02309**

### N10

- q50: **-0.01376**
- B8: **-0.01372**
- B16: **-0.01396**

N10 therefore does not show a large mean calibration-bias split between B8 and
B16. The problem is conditional/state-level rather than a simple global
intercept error.

## Spent block-held-out logit recalibration

As a diagnostic only, each frozen B8/B16 probability was transformed to its
logit and a two-parameter intercept+slope recalibration was fit on three blocks
and evaluated on the held-out fourth block.

No formal result uses these fits.

LOBO recalibrated log loss:

### N6

- B8: **0.49068**
- B16: **0.48997**
- gap: **+0.00071**

### N8

- B8: **0.50463**
- B16: **0.50365**
- gap: **+0.00098**

### N10

- B8: **0.48781**
- B16: **0.47780**
- gap: **+0.01001**

Simple recalibration improves N10 B8 relative to its frozen score
(0.49086 -> 0.48781), showing some regime calibration shift.

However, the B8-vs-B16 gap remains approximately 0.01 after block-held-out
recalibration. Therefore global intercept/slope calibration shift alone does
not explain the compression failure.

## Full B16 versus q50 in N10

Spent descriptive block bootstrap for:

    logloss(q50) - logloss(B16)

N10:

- mean **+0.04977**
- one-sided lower95 **-0.00168**
- two-sided95 **[-0.01279, +0.10428]**

B16 has a substantially better mean score and strong outcome rank association
(rho **-0.6438**), but this post-hoc descriptive bootstrap does not justify a
new formal transfer claim for B16.

The owner-boundary signal remains visible; fixed-model transfer at N10 is less
certain.

## Fixed-order N10 context-budget curve

The context order was fixed before EI-BASIN-017 outcomes:

    [15,10,2,0,13,1,4,12,6,3,14,8,7,9,5,11]

After EI-BASIN-019 was spent, every nested prefix k=1..16 was evaluated
descriptively on the N10 outcomes.

Mean frozen-model log-loss degradation versus B16:

- k1: **+0.06343**
- k2: **+0.03610**
- k3: **+0.02070**
- k4: **+0.01353**
- k5: **+0.00938**
- k6: **+0.00940**
- k7: **+0.01073**
- k8: **+0.01342**
- k9: **+0.01207**
- k10: **+0.00822**
- k11: **+0.00593**
- k12: **+0.00500**
- k13: **+0.00239**
- k14: **+0.00159**
- k15: **+0.00140**
- k16: **0**

The curve is **not monotonic**.

In particular, k5/k6 look better than k7/k8 on this spent N10 population, and
k10+ progressively recover toward B16.

Therefore the N10 failure should not be summarized as merely "eight contexts
are too few."

A stronger spent interpretation is:

> context **composition** becomes regime-sensitive. The particular fixed B8
> subset that transferred in N6/N8 is no longer an outcome-neutral
> approximation of the most predictive full-context geometry in N10.

The apparent k5/k6 or k10+ advantages are post-hoc and must not be promoted
directly to fresh claims.

## Current failure decomposition

The evidence argues against four overly simple explanations:

- **not** a basis-rank collapse;
- **not** a large increase in mean B8/B16 coordinate error;
- **not** a large increase in mean prediction difference;
- **not** a pure global intercept/slope calibration problem.

The strongest current spent interpretation is a combination of:

1. moderate regime shift in the frozen probability mapping; and
2. regime-dependent **conditional alignment** of the fixed B8 context subset.

This produces a larger predictive penalty at N10 even while B8 and B16 remain
highly rank-correlated.

## Next research direction

Do not select a fresh k from the N10 outcome budget curve.

That would be post-hoc context-count/subset shopping.

A cleaner next step is to develop an **outcome-independent, geometry-only
cross-regime context selection rule** using spent N6/N8/N10 states.

Such a rule could optimize approximation to B16 geometry without reading
future re-expression outcomes, for example by minimizing context-subset
reconstruction error across owner-count regimes.

Only after that rule is frozen should a new fresh transfer experiment test
whether a compressed coordinate generalizes across pool sizes.

Alternative high-information direction:

- hold B16 fixed and formally validate B16 transfer across N6/N10 first,
  separating reaction-coordinate transfer from compression transfer.

## Files

- diagnostic runner:
  `experiments/ei_basin019_transfer_failure_diagnostic.py`
- reconstruction output:
  `runs/ei-basin019-poolsize-transfer-diagnostic-v1.json`
- N10 spent budget curve:
  `runs/ei-basin019-poolsize-transfer-n10-budget-curve-v1.json`
