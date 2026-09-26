# EI-BASIN-016 context-compression development v1

Status: **SPENT DEVELOPMENT ONLY / EI-BASIN-016 SUPPORT UNCHANGED**

This development asks whether the 16-context untreated owner-boundary
coordinate can be compressed without refitting the frozen EI-BASIN-016
boundary model.

## Outcome-independent nested context order

A fixed SHA-256 ordering was generated from the label:

    EI-BASIN-017-boundary-context-compression-v1

Result:

    [15, 10, 2, 0, 13, 1, 4, 12, 6, 3, 14, 8, 7, 9, 5, 11]

Only the nested subsets were evaluated:

- k=1:  [15]
- k=4:  [15,10,2,0]
- k=8:  [15,10,2,0,13,1,4,12]
- k=16: all 16

No alternative combination was searched.

## Fixed compression gate

Before running, a compressed k-context coordinate was required to satisfy all:

1. Spearman(B_k, B_16) >= **0.90**
2. frozen boundary-model mean log-loss degradation vs k=16 <= **0.01**
3. frozen boundary_k model still beats frozen q50 model with
   block-stratified one-sided bootstrap 95% lower bound >0

The smallest k passing all three becomes the prospective EI-BASIN-017
candidate.

## Population

Uses the **195 already-spent EI-BASIN-016 primary natural dormant states**.

No new fresh evidence is created here.

The original untreated EI-BASIN-016 outcomes are reused only for development.

## Results

### k=1

Subset:

    [15]

Coordinate fidelity:

    Spearman(B1, B16) = **0.87636**

Frozen boundary-model log loss:

    **0.48109**

Degradation vs B16:

    **+0.04231**

Frozen B1 model advantage over q50:

- mean log-loss advantage: **+0.03095**
- one-sided lower95: **-0.00965**

Verdict under fixed compression gate:

    **FAIL**

### k=4

Subset:

    [15,10,2,0]

Coordinate fidelity:

    Spearman(B4, B16) = **0.97022**

Frozen boundary-model log loss:

    **0.44158**

Degradation vs B16:

    **+0.00280**

Frozen B4 model advantage over q50:

- mean log-loss advantage: **+0.07046**
- one-sided lower95: **+0.02751**
- two-sided95: **[+0.01812, +0.11423]**

Verdict under fixed compression gate:

    **PASS**

### k=8

Subset:

    [15,10,2,0,13,1,4,12]

Coordinate fidelity:

    Spearman(B8, B16) = **0.98579**

Frozen boundary-model log loss:

    **0.44030**

Degradation vs B16:

    **+0.00153**

Frozen B8 model advantage over q50:

- mean log-loss advantage: **+0.07173**
- one-sided lower95: **+0.02806**

Verdict:

    **PASS**

### k=16

Reference coordinate.

Frozen boundary-model log loss:

    **0.43878**

Verdict:

    **PASS**

## Selected prospective compression candidate

The smallest passing subset is:

    **k = 4**

with context indices:

    **[15,10,2,0]**

This reduces calibration-context count by:

    **75%**

while preserving, on spent EI-BASIN-016 development data:

- high coordinate fidelity to B16;
- nearly unchanged frozen-model score;
- strong boundary-over-q50 advantage.

## Interpretation boundary

This is not fresh evidence.

The 4-context subset was evaluated on already-spent EI-BASIN-016 outcomes.

Therefore the defensible statement is only:

> four contexts are the smallest fixed nested subset worth fresh prospective
> validation under the predeclared compression criteria.

Do not claim that B4 is already validated.

## Proposed EI-BASIN-017

Use a completely fresh natural observational population.

Do not search context subsets.

Freeze:

    B4 = mean boundary safety over context indices [15,10,2,0]

Use the same frozen EI-BASIN-016 boundary-model coefficients with B4 inserted in
the boundary feature slot; do not refit.

Primary fresh compression questions should be:

1. does frozen B4 still outperform frozen q50?
2. is frozen B4 predictive log loss non-inferior to frozen B16 within the
   development margin **0.01**?

A fresh SUPPORT result should require both.

## Files

- development runner:
  `experiments/ei_basin016_context_compression_dev.py`
- raw development result:
  `runs/ei-basin016-observational-heldout-v1/context_compression_development_v1.json`
