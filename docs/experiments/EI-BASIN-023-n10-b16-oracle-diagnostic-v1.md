# EI-BASIN-023 N10 full-B16 oracle diagnostic v1

Status: **SPENT DIAGNOSTIC ONLY**

This diagnostic was run after the EI-BASIN-023 weighted adaptive candidate and
its post-freeze spent sanity were frozen.

It changes no formal verdict and no compression rule.

## Question

EI-BASIN-023's spent N10 sanity did not clear the historical
superiority-over-q50 bootstrap gate.

Before interpreting that as compression failure, ask:

> on the exact same spent EI-BASIN-019 N10 primary states, would the **full
> B16 predictor itself** clear that gate?

If not, no compressed estimator can be expected to inherit a statistically
stronger B16-vs-q50 result merely by approximating B16 more accurately.

## Population

Exact spent EI-BASIN-019 N10 primary population:

- states: **203**
- blocks: **50 / 55 / 46 / 52**

No new worlds or outcomes are opened.

## Oracle comparison

Mean log loss:

- q50: **0.527217**
- full B16: **0.477445**

State contrast:

    logloss(q50) - logloss(B16)

Observed mean:

    **+0.049772**

Block-stratified paired bootstrap:

- replicates: **100000**
- seed: **2023999**
- one-sided lower95: **-0.001441**
- two-sided95: **[-0.012701, +0.104260]**

Historical superiority gate:

    lower95 > 0

Result:

# **FAIL on this spent population**

## Interpretation

The spent EI-BASIN-019 N10 population is not sufficiently decisive to certify
the historical q50-superiority condition even for the full B16 oracle.

Therefore the EI-BASIN-022/023 N10 post-freeze failure on the same q50
superiority condition must **not** be interpreted as evidence that compression
itself destroyed that superiority.

The useful compression-specific spent diagnostic is instead the direct
compressed-minus-B16 contrast.

For EI-BASIN-023 N10:

- mean weighted8-minus-B16 log-loss: **+0.006387**
- one-sided upper95: **+0.010474**
- historical non-inferiority margin: **0.01**

Thus the weighted adaptive estimator remains slightly outside the old
non-inferiority bound on this spent population, but that is the only clean
compression-specific miss.

## Relationship to fresh EI-BASIN-021

This spent diagnostic does not conflict with EI-BASIN-021.

EI-BASIN-021 used a new seed-disjoint N10 population and found:

- B16 over q50 mean log-loss advantage: **+0.076015**
- one-sided lower95: **+0.030159**
- formal N10 FULL-TRANSFER-SUPPORT.

The difference reinforces why the spent EI-BASIN-019 sample should be treated
as development evidence only rather than reused as a surrogate confirmatory
population.

## Decision consequence

Do not tune EI-BASIN-023 further on spent outcomes.

The weighted adaptive candidate is now sufficiently motivated by:

1. outcome-independent geometry reconstruction;
2. outcome-independent frozen-probability reconstruction;
3. non-degenerate convex weights;
4. materially reduced spent N10 B16 approximation loss;
5. an oracle diagnostic showing the old spent N10 q50 gate is itself
   underpowered/noisy.

The next clean action is a **new fresh preregistered validation** of the frozen
EI-BASIN-023 candidate.

## Files

Runner:

`experiments/ei_basin023_n10_b16_oracle_diagnostic.py`

Raw result:

`runs/ei-basin023-n10-b16-oracle-diagnostic-v1.json`
