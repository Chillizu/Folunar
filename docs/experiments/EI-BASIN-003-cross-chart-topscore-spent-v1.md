# EI-BASIN-003 stronger cross-chart top-score match — spent-root result v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This follow-up strengthens the previous cross-chart actual-G construction.
Across different adjacent max-identity charts, each pair now matches all of:

- actual selected-owner maximum score;
- actual strongest-other maximum score;
- actual owner gap G, which is their difference;
- perturbation norm.

No fresh formal namespace or success threshold was opened. The frozen
EI-BASIN-003 result remains **38 / 40 NO-GO**.

## Feasibility

The construction projects the crossing normal into the orthogonal complement
of the boundary displacement, the sum of the old/new selected-max vectors, and
the sum of the old/new strongest-other vectors. Actual max identities and
actual scores are then checked after construction.

All **114 / 114** d-norm-eligible spent worlds remain feasible.

Precision:

- max selected-max score residual: **3.33e-16**;
- max strongest-other score residual: **4.44e-16**;
- max G residual: **5.00e-16**;
- max perturbation-norm residual: **1.67e-16**.

Locality is essentially unchanged:

- <=10% perturbation/slow: **72 / 114**;
- <=15%: **94 / 114**;
- <=20%: **107 / 114**;
- <=25%: **112 / 114**;
- maximum: **29.35%**.

Crossing groups remain 105 other-owner-pool and 9 selected-owner.

Raw geometry output:
runs/ei-basin003-cross-chart-topscore-feasibility-spent-v1/

## H=8 matched futures

The 114 pairs were evaluated under four matched spent future environments,
giving **456 matched world×environment pairs**.

Overall:

- mean capture absolute difference: **0.33991 / 8**;
- lifetime-bootstrap 95%: **[0.20395, 0.48904]**;
- capture differs in **10.96%** of environment pairs;
- mean selected-owner occupancy absolute difference: **0.41009 / 8**;
- occupancy 95%: **[0.27851, 0.55702]**;
- first future owner differs in **14.69%**;
- next-same differs in **3.29%**;
- mean H=8 owner-sequence Hamming fraction: **14.47%**.

The <=10% locality subset still shows:

- 72 worlds;
- capture absolute difference **0.44792 / 8**;
- capture 95% **[0.25347, 0.67708]**;
- first-owner difference **16.32%**;
- owner-sequence Hamming **15.89%**.

Thus the divergence is not explained by a few distant pairs.

## Crossing-group diagnostic

For the 105 other-owner-pool crossings:

- capture absolute difference: **0.36905 / 8**;
- capture 95%: **[0.22143, 0.53571]**;
- occupancy absolute difference: **0.43810 / 8**;
- first-owner difference: **15.95%**;
- owner-sequence Hamming: **15.39%**.

For the 9 selected-owner crossings:

- capture absolute difference: **0 / 8**;
- occupancy absolute difference: **0.08333 / 8**;
- first-owner difference: **0%**;
- owner-sequence Hamming: **3.82%**.

The selected-owner subgroup is too small to support a positive equivalence
claim.

## Interpretation

The stronger controls do not restore cross-chart trajectory equivalence.

Matching the two top score levels separately rules out a simple explanation in
which the previous result was caused only by an unmatched common-mode shift of
the selected and competing maxima.

The defensible conclusion is narrower:

> scalar G and the two active top-score values are still insufficient global
> state coordinates across max-identity charts.

The remaining information may live in max identity itself, the changed local
gradient, margins to non-active competitors, or broader slow-score geometry.
This experiment does not identify which of those is causal.

The previous and current cross-chart probes have similar aggregate divergence,
but they use different projected directions. Their numerical difference should
not be interpreted as an effect size for adding the top-score controls.

## Next question

The next spent-root probe should inspect the **runner-up margin / local score
landscape** before adding more trajectory experiments.

For the dominant other-owner-pool transitions, compare whether cross-chart
pairs can additionally match a compact set of local competitor margins, for
example the margin from the active strongest-other handle to the next
non-active competitor on each side.

First perform geometry feasibility and characterize how many independent score
constraints can be matched while retaining opposite chart identities and
reasonable locality. Do not define a fresh formal threshold from these spent
results.
