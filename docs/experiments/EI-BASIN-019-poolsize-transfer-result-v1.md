# EI-BASIN-019 dual pool-size transfer result v1

Status: **NO-SUPPORT**

Per-regime statuses:

- N6 / 6 owners / 48 handles: **TRANSFER-SUPPORT**
- N10 / 10 owners / 80 handles: **TRANSFER-NO-SUPPORT**

EI-BASIN-018 remains formally closed as SUPPORT.
EI-BASIN-017 remains formally closed as NO-SUPPORT.

## Purpose

EI-BASIN-019 prospectively tested whether the already-frozen eight-context
owner-boundary predictor transfers away from the historical eight-owner /
64-handle pool without changing:

- the EI-008 candidate;
- the B8 context subset;
- q50 definition;
- calibration semantics;
- frozen EI-BASIN-016 prediction coefficients;
- future-outcome semantics;
- the 0.01 B8-vs-B16 non-inferiority margin.

The two transfer directions were tested independently:

- N6: 6 owner worlds / 48 handles;
- N10: 10 owner worlds / 80 handles.

Overall SUPPORT required both regimes to pass.

## Frozen artifacts

Spent transfer development:

- `49b3670 Develop EI-BASIN-019 pool-size transfer`

Preregistration:

- `docs/experiments/EI-BASIN-019-poolsize-transfer-preregister-v1.md`
- `acb0555 Preregister EI-BASIN-019 pool-size transfer`

Validator:

- `experiments/ei_basin019_poolsize_transfer.py`
- `e4c5b4e Implement EI-BASIN-019 pool-size transfer validator`

Frozen observational model artifact:

- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- SHA-256:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Frozen B8 subset:

    [15,10,2,0,13,1,4,12]

No model coefficient or feature scaling was refit in either transfer regime.

## N6 fresh transfer

Fresh population:

- worlds: **256**
- natural dormant / primary states: **172**
- block counts: **46 / 42 / 43 / 41**
- population gate: **PASS**
- exclusions: 84 no-natural-dormant-state

Mean fresh log loss:

- q50: **0.564303**
- B8: **0.489552**
- B16: **0.488375**

### N6 Primary A — B8 superiority over q50

    D_8Q = logloss(q50) - logloss(B8)

Observed mean:

    **+0.074751**

100000 block-stratified paired bootstrap replicates:

- one-sided lower95: **+0.038692**
- two-sided95: **[+0.032030, +0.118776]**

Primary A: **PASS**

### N6 Primary B — B8 non-inferiority to B16

    D_8_16 = logloss(B8) - logloss(B16)

Observed mean degradation:

    **+0.001177**

Frozen margin:

    **0.010000**

100000 block-stratified paired bootstrap replicates:

- one-sided upper95: **+0.007923**
- two-sided95: **[-0.007158, +0.009163]**

Primary B: **PASS**

Therefore:

# **N6 = TRANSFER-SUPPORT**

Secondary coordinate fidelity:

- Spearman(B8,B16): **0.980671**
- B8/B16 prediction MAE: **0.027227**
- B8 outcome rho: **-0.613900**
- B16 outcome rho: **-0.625744**
- q50 outcome rho: **-0.337940**

The frozen B8 coordinate therefore transfers successfully from the historical
8-owner / 64-handle pool down to a 6-owner / 48-handle pool.

## N10 fresh transfer

Fresh population:

- worlds: **256**
- natural dormant / primary states: **203**
- block counts: **50 / 55 / 46 / 52**
- population gate: **PASS**
- exclusions: 53 no-natural-dormant-state

Mean fresh log loss:

- q50: **0.527217**
- B8: **0.490864**
- B16: **0.477445**

### N10 Primary A — B8 superiority over q50

Observed mean:

    **+0.036353**

100000 block-stratified paired bootstrap replicates:

- one-sided lower95: **-0.017060**
- two-sided95: **[-0.028660, +0.092988]**

The mean direction remains favorable to B8, but the preregistered lower bound
crosses zero.

Primary A: **FAIL**

### N10 Primary B — B8 non-inferiority to B16

Observed mean B8 degradation:

    **+0.013419**

Frozen margin:

    **0.010000**

100000 block-stratified paired bootstrap replicates:

- one-sided upper95: **+0.021022**
- two-sided95: **[+0.005143, +0.022564]**

The observed degradation already exceeds the 0.01 margin, and the one-sided
upper bound exceeds it substantially.

Primary B: **FAIL**

Therefore:

# **N10 = TRANSFER-NO-SUPPORT**

Secondary coordinate fidelity remains high:

- Spearman(B8,B16): **0.977101**
- B8/B16 prediction MAE: **0.024724**
- B8 outcome rho: **-0.624210**
- B16 outcome rho: **-0.643800**
- q50 outcome rho: **-0.324977**

Thus the N10 failure is not a collapse of ordinal B8/B16 geometry.

Instead, the fixed eight-context summary loses enough calibrated predictive
precision relative to B16 that the frozen transfer contract fails.

Block-level log loss also shows heterogeneity:

- block 0: q50 0.47853, B8 0.39624, B16 0.37950
- block 1: q50 0.58072, B8 0.56176, B16 0.54672
- block 2: q50 0.53962, B8 0.58972, B16 0.56605
- block 3: q50 0.50647, B8 0.41940, B16 0.41997

In particular, block 2 reverses the B8-over-q50 ordering.

## Overall formal verdict

The preregistered rule states:

- SUPPORT iff N6 and N10 are both TRANSFER-SUPPORT;
- NO-SUPPORT iff both population gates pass and at least one regime is
  TRANSFER-NO-SUPPORT;
- INCONCLUSIVE iff either population gate fails.

Both population gates passed.

N6 is TRANSFER-SUPPORT.

N10 is TRANSFER-NO-SUPPORT.

Therefore:

# **EI-BASIN-019 = NO-SUPPORT**

The successful smaller-pool transfer cannot rescue the larger-pool failure.

## Mechanistic interpretation

EI-BASIN-019 reveals an **asymmetric pool-size transfer boundary**.

The fixed B8 owner-boundary coordinate and frozen observational model remain
valid under a moderate reduction from:

    8 owners / 64 handles
    ->
    6 owners / 48 handles

but do not satisfy the same predictive contract under expansion to:

    10 owners / 80 handles

The N10 result is especially informative because B8/B16 rank fidelity remains
very high. The failure is therefore not well described as "the boundary
coordinate disappears."

A more defensible reading is:

> increasing pool size changes the calibration requirements of the local
> owner-boundary summary. Eight contexts still track the full sixteen-context
> coordinate ordinally, but no longer preserve enough calibrated probability
> information to satisfy the frozen B8 transfer contract.

This suggests a distinction between:

- **ordinal reaction-coordinate geometry**, which appears robust; and
- **fixed-budget calibrated prediction**, whose required context budget can
  depend on regime complexity.

## Relationship to earlier results

The formal chain is now:

- EI-BASIN-016: B16 fresh observational SUPPORT in the 8-owner regime;
- EI-BASIN-017: B4 fresh NO-SUPPORT;
- EI-BASIN-018: B8 fresh SUPPORT and non-inferior to B16 in the 8-owner regime;
- EI-BASIN-019 N6: B8 TRANSFER-SUPPORT;
- EI-BASIN-019 N10: B8 TRANSFER-NO-SUPPORT;
- EI-BASIN-019 overall: **NO-SUPPORT**.

None of these results repairs or invalidates another.

## Integrity

Post-run checks:

- EI-008 frozen candidate diff from `9e8ce7c`: empty;
- EI-BASIN-019 preregistration diff from `acb0555`: empty;
- frozen EI-BASIN-016 model SHA-256 unchanged;
- deterministic tracked regression: **294 / 294 PASS**;
- N6 fresh seed counts:
  - discovery **32768**
  - calibration **4096**
  - outcome **16384**
- N10 fresh seed counts:
  - discovery **32768**
  - calibration **4096**
  - outcome **16384**
- each regime's fresh spaces are mutually disjoint;
- preregistered exact audit found all six N6/N10 spaces mutually disjoint;
- preregistered exact audit against **37** checked EI-BASIN-004..018
  historical/development spaces found:
  - N6 collisions **0 / 0 / 0**
  - N10 collisions **0 / 0 / 0**

N6 execution note:

- eligibility completed and froze the 256-row population before the outer
  command limit interrupted the original wrapper;
- outcome generation resumed from that complete frozen eligibility file using
  the same frozen `e4c5b4e` functions and seed contract.

N10 execution note:

- eligibility completed and froze the 256-row population first;
- outcome generation then resumed from that complete frozen eligibility file;
- no population regeneration or refitting occurred.

## Raw results

- `runs/ei-basin019-poolsize-n6-heldout-v1/`
- `runs/ei-basin019-poolsize-n10-heldout-v1/`

## Next research direction

Do not tune EI-BASIN-019 after the N10 failure.

The highest-information next question is now **why larger-pool expansion breaks
fixed B8 calibration while preserving B8/B16 ordinal fidelity**.

Useful spent diagnostics include:

1. decompose N10 B8-B16 error by calibration-context variance and owner-boundary
   crowding;
2. compare decision-relevant canonical-basis rank / boundary density across
   N6, N8 and N10;
3. test whether B16 itself remains stable across pool size before changing any
   compressed context budget;
4. determine whether the failure is caused by needing more contexts or by
   frozen-model covariate shift.

Any fresh rescue experiment must be separately developed and preregistered.
