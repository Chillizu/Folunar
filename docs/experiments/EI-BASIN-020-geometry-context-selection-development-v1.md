# EI-BASIN-020 geometry-only cross-regime context selection development v1

Status: **DEVELOPMENT / CANDIDATE FROZEN BEFORE OUTCOME INSPECTION**

This development follows the EI-BASIN-019 asymmetric transfer failure.

Formal upstream results remain unchanged:

- EI-BASIN-018: B8 SUPPORT in the historical 8-owner regime;
- EI-BASIN-019 N6: TRANSFER-SUPPORT;
- EI-BASIN-019 N10: TRANSFER-NO-SUPPORT;
- EI-BASIN-019 overall: NO-SUPPORT.

## Goal

Develop a fixed eight-context subset that approximates full B16 owner-boundary
geometry robustly across N6/N8/N10 without using future re-expression outcomes.

The context budget stays fixed at k=8.

This isolates **context composition** from context count.

## Geometry-only source populations

Only already-spent eligibility/geometry states are used:

- N6: 172 primary states;
- N8: 216 primary states;
- N10: 203 primary states.

No re-expression count, rate, rollout, prediction loss, Brier score, or other
future outcome is read by the selector.

The selector runner records:

    outcomes_read = false

## Candidate search

Enumerate all:

    C(16,8) = 12870

eight-context subsets.

For each subset S and regime r:

    B_S = mean boundary value over contexts in S
    B16 = mean boundary value over all 16 contexts

Compute:

    nRMSE_r(S) = RMSE(B_S, B16) / SD_r(B16)

Primary objective:

    minimize max_r nRMSE_r(S)

Secondary objective:

    minimize mean_r nRMSE_r(S)

Final deterministic tie-break:

    lexicographically smallest subset

Because k=8 exactly halves 16 contexts, every subset and its complement have
identical symmetric B16 reconstruction RMSE. The lexicographic tie-break is
therefore necessary and must not be interpreted as a semantic preference.

## Old fixed B8

EI-BASIN-018/019 B8:

    [15,10,2,0,13,1,4,12]

Full spent geometry:

- worst-regime normalized RMSE: **0.176167**
- mean normalized RMSE: **0.162899**

Per regime:

- N6: **0.176167**
- N8: **0.149686**
- N10: **0.162843**

## Geometry-only candidate

Selected candidate:

    **B8G = [0,1,2,3,4,7,10,11]**

Its complement:

    [5,6,8,9,12,13,14,15]

has exactly the same symmetric B16 reconstruction objective.

B8G full spent geometry:

- worst-regime normalized RMSE: **0.135998**
- mean normalized RMSE: **0.134041**

Per regime:

- N6: **0.132183**
- N8: **0.135998**
- N10: **0.133941**

Improvement over old B8:

- worst-regime normalized RMSE: **+0.040169**
- mean normalized RMSE: **+0.028858**

## Regime x block cell robustness

Against old B8, B8G improves normalized RMSE in **10 / 12** cells.

Improvements are positive in:

- all four N6 blocks;
- N8 blocks 0, 2, 3;
- N10 blocks 0, 2, 3.

Regressions:

- N8 block 1: old 0.144939 -> B8G 0.165300;
- N10 block 1: old 0.130221 -> B8G 0.137654.

A cell-robust max-over-12-cells objective independently selects the same B8G:

- old worst cell: **0.206212**
- B8G worst cell: **0.165300**

Thus B8G is not an artifact of regime pooling alone.

## Block-held-out selector stability

Leave-one-block-out geometry selection produces four distinct optimal subsets.

Held-out worst-regime normalized RMSE improvement versus old B8:

- held-out block 0: **+0.01746**
- held-out block 1: **+0.03251**
- held-out block 2: **+0.00554**
- held-out block 3: **-0.04923**

Therefore the geometry-only selector is **not fully block-stable**.

This is an explicit caveat.

B8G must not be described as a uniquely identified or universally robust
context subset.

## Leave-one-regime-out sensitivity

Training on two regimes and evaluating geometry on the omitted third gives
different selected subsets.

The all-regime B8G is recovered when N8 is omitted, but not when N6 or N10 is
omitted.

This further supports treating B8G as a development candidate requiring fresh
validation rather than a solved selector.

## Freeze boundary

At the commit containing this document:

- B8G is frozen as `[0,1,2,3,4,7,10,11]`;
- k remains exactly 8;
- the selection objective above is frozen;
- no future-outcome evidence has been used to choose B8G.

Only after this freeze may spent EI-BASIN-018/019 outcomes be inspected as a
**post-freeze development sanity check**.

Those spent outcomes may determine whether a fresh EI-BASIN-020 experiment is
worth running, but they must not be used to alter B8G.

If B8G performs poorly on spent outcomes, abandon or redesign the selection
rule in a separately named development stage; do not silently choose another
subset from outcome scores.

## Files

Selector runner:

`experiments/ei_basin020_geometry_context_selector_dev.py`

Raw geometry-only result:

`runs/ei-basin019-geometry-only-context-selector-dev-v1.json`

Geometry reconstruction cache:

`runs/ei-basin019-geometry-only-context-selector-geometry-cache-v1.json`
