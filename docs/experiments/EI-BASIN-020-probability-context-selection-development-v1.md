# EI-BASIN-020 probability-preserving cross-regime context selection development v1

Status: **DEVELOPMENT / CANDIDATE FROZEN BEFORE OUTCOME INSPECTION**

This is a separate selector stage after the geometry-only B8G candidate was
frozen.

It does not alter B8G.

## Goal

Select a fixed eight-context subset that preserves the **frozen B16 prediction
probability** across N6/N8/N10, without reading future outcomes.

This target is closer to the formal EI-BASIN-018/019 predictive contract than
raw B-coordinate RMSE while remaining outcome-independent.

## Inputs

Only:

- spent N6/N8/N10 eligibility rows;
- cached 16-context boundary geometry;
- frozen EI-BASIN-016 boundary-model coefficients/means/scales.

Not read:

- re-expression count;
- re-expression rate;
- rollout;
- log loss;
- Brier score;
- future owner divergence;
- any outcome-derived statistic.

The development runner records:

    outcomes_read = false

## Frozen budget

Exactly:

    k = 8 contexts

No context-count search is performed.

## Probability reconstruction target

For each state:

    B16 = mean(all 16 boundary contexts)

The frozen EI-BASIN-016 boundary model maps B16 plus the unchanged baseline
features to:

    p16 = p_frozen(B16)

For candidate subset S:

    B_S = mean(contexts in S)
    p_S = p_frozen(B_S)

No model coefficient, intercept, feature mean/scale, or transform is refit.

## Robust selection objective

For each of the 12 regime x block cells:

    RMSE_cell(S) = RMSE(p_S - p16)

Primary objective:

    minimize maximum RMSE_cell across all 12 cells

Secondary objective:

    minimize mean RMSE_cell across all 12 cells

Final deterministic tie-break:

    lexicographically smallest subset

Search space:

    C(16,8) = 12870 subsets

## Existing comparators

Old EI-BASIN-018/019 B8:

    [15,10,2,0,13,1,4,12]

Geometry-only EI-BASIN-020 B8G:

    [0,1,2,3,4,7,10,11]

## Probability-preserving candidate

Selected candidate:

    **B8P = [0,4,6,8,9,12,13,15]**

Full spent probability-reconstruction metrics:

### old B8

- worst-cell RMSE: **0.060376**
- mean-cell RMSE: **0.039527**

### geometry-only B8G

- worst-cell RMSE: **0.039451**
- mean-cell RMSE: **0.033304**

### probability-preserving B8P

- worst-cell RMSE: **0.036415**
- mean-cell RMSE: **0.032408**

Thus B8P improves over old B8 by:

- worst-cell RMSE: **0.023961**
- mean-cell RMSE: **0.007119**

and is modestly better than B8G on the same frozen-probability reconstruction
objective.

## Cell-level B8P RMSE

N6:

- block0: 0.026677
- block1: 0.035860
- block2: 0.033518
- block3: 0.026608

N8:

- block0: 0.034801
- block1: 0.029147
- block2: 0.031350
- block3: 0.036415

N10:

- block0: 0.035433
- block1: 0.033919
- block2: 0.029815
- block3: 0.035356

No full-data cell exceeds 0.036415.

## Block-held-out stability

Leave-one-block-out selection still chooses four different subsets.

Held-out worst-cell improvement versus old B8:

- block0: **+0.015364**
- block1: **+0.003312**
- block2: **+0.000223**
- block3: **-0.006393**

Therefore the probability-preserving selector is **not fully block-stable**.

This caveat is frozen with the candidate.

## Leave-one-regime-out sensitivity

Leaving out N6, N8, or N10 yields different selected subsets.

Held-out regime worst-cell probability RMSE:

- omitted N6: **0.041291**
- omitted N8: **0.055056**
- omitted N10: **0.056729**

Thus B8P must be treated as a cross-regime development candidate, not a uniquely
identified universal context subset.

## Freeze boundary

At the commit containing this document:

- B8P is frozen as `[0,4,6,8,9,12,13,15]`;
- k remains exactly 8;
- the probability-preserving objective above is frozen;
- no future outcome has been used to choose B8P.

Only after this freeze may already-spent N6/N8/N10 outcomes be inspected as a
post-freeze development sanity check.

Those outcomes may determine whether a fresh EI-BASIN-020 transfer experiment
is worth running.

They must not be used to alter B8P.

If B8P performs poorly on spent outcomes, abandon or redesign in a separately
named development stage rather than selecting another subset from outcome
scores.

## Files

Runner:

`experiments/ei_basin020_probability_context_selector_dev.py`

Raw result:

`runs/ei-basin020-probability-context-selector-dev-v1.json`
