# EI-BASIN-019 pool-size transfer development v1

Status: **SPENT DEVELOPMENT ONLY**

Goal: test whether the already-frozen eight-context owner-boundary predictor
survives a genuine pool-size regime shift before opening fresh transfer roots.

This development changes only the number of owner worlds in the lifetime pool.
The EI-008 candidate, update law, decision rule, B8 subset, q50 definition,
calibration contexts, frozen EI-BASIN-016 model coefficients, and untreated
future semantics remain unchanged.

## Development population

Reuse spent EI-BASIN-016 roots, indices 0..15 in each of the four blocks.

Per regime:

- 64 worlds total
- 16 worlds/block

No fresh namespace is opened.

## Regimes

Baseline historical regime:

- 8 owner worlds
- 8 handles/world
- 64 handles total

Development transfer regimes:

### N6

- 6 owner worlds
- 48 handles total

### N10

- 10 owner worlds
- 80 handles total

The alternative lifetime builder is experiment-only. It does not modify
`src/folunar/ei008.py`.

## Frozen predictor

Use the fixed B8 context subset:

    [15,10,2,0,13,1,4,12]

Apply the frozen EI-BASIN-016 boundary and q50 models without refitting or
rescaling.

B16 is evaluated only as a full-coordinate reference.

## Spent development results

### N6 / 48 handles

- worlds: **64**
- natural / primary states: **44**
- blocks: **13 / 12 / 9 / 10**
- natural rate: **0.6875**
- q50 mean log loss: **0.583282**
- B8 mean log loss: **0.392356**
- B16 mean log loss: **0.388509**
- B8 over q50 mean improvement: **+0.190926**
- B8 minus B16 degradation: **+0.003848**
- Spearman(B8,B16): **0.985201**
- B8/B16 prediction MAE: **0.024722**
- outcome rho:
  - q50: **-0.53917**
  - B8: **-0.92101**
  - B16: **-0.91572**

### N10 / 80 handles

- worlds: **64**
- natural / primary states: **60**
- blocks: **15 / 16 / 15 / 14**
- natural rate: **0.9375**
- q50 mean log loss: **0.549014**
- B8 mean log loss: **0.437232**
- B16 mean log loss: **0.430028**
- B8 over q50 mean improvement: **+0.111782**
- B8 minus B16 degradation: **+0.007205**
- Spearman(B8,B16): **0.978049**
- B8/B16 prediction MAE: **0.022973**
- outcome rho:
  - q50: **-0.24146**
  - B8: **-0.58072**
  - B16: **-0.60826**

## Development interpretation

Both directions retain the same qualitative geometry:

- frozen B8 remains substantially better than frozen q50;
- B8 remains close to B16;
- B8/B16 coordinate fidelity remains very high.

N10 is particularly informative because q50 weakens substantially under the
larger pool while B8 remains strongly associated with untreated future
re-expression.

These are spent development results only. They do not establish transfer.

## Proposed fresh EI-BASIN-019 population

Use two fully independent fresh regime populations:

- N6: 64 worlds/block = 256 worlds
- N10: 64 worlds/block = 256 worlds

Frozen per-regime common-subset gate:

- at least **80** primary states total;
- at least **16** primary states in every block.

Population planning uses eligibility only.

Worst N6 development block:

    9 / 16 = 0.5625

Exact one-sided 90% Clopper-Pearson lower bound:

    approximately 0.37504

At this conservative yield and 64 worlds/block:

- P(single block >=16) approximately **0.98786**
- four-block joint approximation approximately **0.95232**
- P(total >=80 out of 256) approximately **0.98437**

N10 feasibility is substantially higher.

## Proposed formal transfer criterion

For **each** regime independently require:

1. population gate passes;
2. frozen B8 model is superior to frozen q50 model under state-level
   block-stratified paired log-loss bootstrap;
3. frozen B8 model is non-inferior to B16 under the existing **0.01**
   log-loss margin.

Overall EI-BASIN-019 SUPPORT should require both N6 and N10 to pass.

Do not use one regime to rescue the other.

## File

- development runner:
  `experiments/ei_basin019_poolsize_transfer_dev.py`
- raw spent result:
  `runs/ei-basin016-observational-heldout-v1/ei_basin019_poolsize_transfer_dev_v1.json`
