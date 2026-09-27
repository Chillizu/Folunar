# EI-BASIN-019 dual pool-size transfer contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-018 remains formally closed as SUPPORT.
EI-BASIN-017 remains formally closed as NO-SUPPORT.

EI-BASIN-019 tests whether the already-frozen eight-context owner-boundary
predictor transfers outside the historical eight-owner / 64-handle pool.

The candidate update law is unchanged.

## Transfer regimes

Historical pool:

- 8 owner worlds
- 8 handles/world
- 64 handles total

Fresh transfer regimes:

### N6

- 6 owner worlds
- 48 handles total

### N10

- 10 owner worlds
- 80 handles total

Only lifetime pool cardinality changes.

EI-008 state size, update law, decision rule, chapter semantics, wash semantics,
B8 subset, q50 definition, frozen prediction coefficients, calibration-context
count, outcome horizon, and scoring rules remain unchanged.

## Frozen predictor

Frozen EI-BASIN-016 model artifact:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Frozen SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Frozen B8 context indices:

    [15,10,2,0,13,1,4,12]

No model parameter, mean, scale, intercept, feature transform, B8 subset, or
non-inferiority margin may be refit or altered on fresh EI-BASIN-019 data.

## Development basis

Spent development commit:

`49b3670 Develop EI-BASIN-019 pool-size transfer`

Development used spent EI-BASIN-016 roots only.

N6 development:

- primary states: 44 / 64
- blocks: 13 / 12 / 9 / 10
- B8 log loss: 0.392356
- q50 log loss: 0.583282
- B16 log loss: 0.388509
- B8 over q50 mean improvement: +0.190926
- B8 minus B16 degradation: +0.003848
- Spearman(B8,B16): 0.985201

N10 development:

- primary states: 60 / 64
- blocks: 15 / 16 / 15 / 14
- B8 log loss: 0.437232
- q50 log loss: 0.549014
- B16 log loss: 0.430028
- B8 over q50 mean improvement: +0.111782
- B8 minus B16 degradation: +0.007205
- Spearman(B8,B16): 0.978049

These values motivate transfer testing but do not enter formal power tuning.

## Fresh population size

Each regime receives exactly:

    **64 worlds/block = 256 worlds**

Total across both regimes:

    **512 regime-worlds**

No staged accrual.
No extra roots if a regime misses its population gate.

Per-regime primary common-subset gate:

- at least **80** primary states total
- at least **16** primary states in every block

A primary state requires:

- natural dormant state found
- finite positive canonical q50
- finite B8 and B16

Population sizing uses only spent development eligibility yield.

Worst N6 development block:

    9 / 16 = 0.5625

Exact one-sided 90% Clopper-Pearson lower bound:

    approximately 0.37504

At this conservative yield and 64 worlds/block:

- P(single block >=16) approximately 0.98786
- approximate four-block joint probability approximately 0.95232
- P(total >=80 out of 256) approximately 0.98437

N10 feasibility is higher.

## N6 fresh roots

Block bases:

- block 0: **1800889064**
- block 1: **1810535569**
- block 2: **1820652190**
- block 3: **1830567184**

Root:

    block_base + 1000 * seed_index

with seed_index 0..63.

N6 namespaces:

- discovery: **4766880802**
- calibration: **4853800644**
- future: **4966793009**

N6 bootstrap seeds:

- B8-over-q50 superiority: **3886025745**
- B8-vs-B16 non-inferiority: **2331440623**

## N10 fresh roots

Block bases:

- block 0: **1900673310**
- block 1: **1910610567**
- block 2: **1920117580**
- block 3: **1930541976**

Root:

    block_base + 1000 * seed_index

with seed_index 0..63.

N10 namespaces:

- discovery: **5079424546**
- calibration: **5155973276**
- future: **5279925508**

N10 bootstrap seeds:

- B8-over-q50 superiority: **3141071474**
- B8-vs-B16 non-inferiority: **1121045498**

These literals had no repository matches before preregistration.

## Seed formulas

For each regime independently:

Discovery:

    root + discovery_namespace + pair*100 + branch*40 + step

with pair 0..3, branch 0..1, step 0..15.

Calibration:

    root + calibration_namespace + context_index*20

with context_index 0..15.

Outcome:

    root + future_namespace + environment*20 + step

with environment 0..15, step 0..3.

Exact pre-preregistration audit:

- per regime: 32768 discovery, 4096 calibration, 16384 outcome seeds
- internal discovery/calibration/outcome overlap: 0
- all six N6/N10 seed spaces mutually disjoint
- audit against **37** checked EI-BASIN-004..018 historical/development spaces:
  - N6 discovery/calibration/outcome collisions: **0 / 0 / 0**
  - N10 discovery/calibration/outcome collisions: **0 / 0 / 0**

## Natural dormant-state discovery

Reuse the established four-pair x sixteen-step discovery process.

A candidate requires:

- genuine prior owner-decision divergence
- slow separation >1e-12
- exact owner agreement under the shared fast midpoint

Each pair keeps its earliest candidate; each world keeps the earliest candidate
across pairs, tie-broken by lowest pair index.

## Alternative lifetime builder

The regime-specific lifetime builder is experiment-only.

For owner_count N:

- instantiate worlds root+0 through root+(N-1)
- process the same chapter semantics for each owner world
- use wash seed root+30+owner_index after each acquisition chapter
- form one pool from all N worlds
- preserve exact handle->owner mapping

No modification to `src/folunar/ei008.py` is permitted.

## Observational coordinates

q50:

- unchanged canonical shared-context definition
- computed over the regime-specific pool

B16:

- mean weaker-branch signed distance to the strongest different-owner decision
  boundary over all 16 frozen calibration contexts

B8:

- same quantity over fixed context indices
  `[15,10,2,0,13,1,4,12]` only

No intervention is applied.

## Population freeze before outcomes

For each regime:

1. run all 256 worlds through discovery
2. compute q50, B8 and B16
3. freeze the primary common subset
4. evaluate the regime population gate
5. only if the regime gate passes may that regime's outcome bank be opened

If either regime population gate fails:

    overall EI-BASIN-019 = **INCONCLUSIVE**

No outcome from the other regime may rescue a failed population gate.

## Untreated outcome

For each eligible state:

- restore original dormant pair
- set both branches to shared fast midpoint
- 16 matched future environments
- H=4
- shared wash within pair
- ordinary same-owner chapter updates
- first exact owner divergence = re-expression

## Frozen predictions

Apply the original EI-BASIN-016 frozen q50/boundary models without refitting.

Boundary model is evaluated twice:

- B8 feature
- B16 feature

All normalization means/scales and coefficients remain the original 8-owner
training values.

## Per-regime Primary A: B8 superiority over q50

State log loss uses the 16 future environments.

Define:

    D_8Q = logloss(q50) - logloss(B8)

Positive means B8 is better.

Use exactly **100000** block-stratified paired state bootstrap replicates.

Pass iff:

- observed mean D_8Q > 0
- one-sided 95% lower percentile bound > 0

## Per-regime Primary B: B8 non-inferiority to B16

Define:

    D_8_16 = logloss(B8) - logloss(B16)

Frozen non-inferiority margin:

    **0.01**

Use exactly **100000** block-stratified paired state bootstrap replicates.

Pass iff:

    one-sided 95% upper percentile bound(D_8_16) < 0.01

## Per-regime status

For each of N6 and N10:

- TRANSFER-SUPPORT iff population gate + Primary A + Primary B all pass
- TRANSFER-NO-SUPPORT if population gate passes but either predictive primary
  fails
- TRANSFER-INCONCLUSIVE if population gate fails

## Overall EI-BASIN-019 verdict

- **SUPPORT** iff N6 and N10 are both TRANSFER-SUPPORT
- **NO-SUPPORT** iff both population gates pass and at least one regime is
  TRANSFER-NO-SUPPORT
- **INCONCLUSIVE** if either regime population gate fails

One regime cannot rescue the other.

## Secondary analyses

Report but do not use for formal verdict:

- Brier analogues
- Spearman(B8,B16)
- B8/B16 prediction MAE
- q50, B8, B16 outcome rank associations
- block-level losses
- natural-state occurrence rates
- re-expression rates

## Interpretation boundary

SUPPORT would show that the frozen B8 owner-boundary predictor transfers in
both directions away from the historical 8-owner pool, to 6-owner and 10-owner
regimes, without model refitting.

It would not establish transfer to arbitrary pool sizes or unrelated
memory-generation processes.

NO-SUPPORT would preserve EI-BASIN-016/018 support in the original regime.

EI-BASIN-017 remains NO-SUPPORT regardless of EI-BASIN-019.