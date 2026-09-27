# EI-BASIN-021 full-B16 pool-size transfer result v1

Status: **SUPPORT**

Per-regime statuses:

- N6 / 6 owners / 48 handles: **FULL-TRANSFER-SUPPORT**
- N10 / 10 owners / 80 handles: **FULL-TRANSFER-SUPPORT**

EI-BASIN-019 remains formally closed as NO-SUPPORT.

EI-BASIN-020 remains development-only.

## Purpose

EI-BASIN-021 prospectively tested whether the already-frozen **full sixteen-
context owner-boundary predictor** transfers away from the historical
8-owner / 64-handle regime.

Compression is excluded from the formal question.

The frozen full B16 predictor is compared against the frozen q50 predictor on
new fresh N6 and N10 populations.

No model parameter is refit.

## Frozen artifacts

Design:

- `docs/experiments/EI-BASIN-021-full-b16-transfer-design-v1.md`
- commit:
  `db7afeb Design EI-BASIN-021 full-B16 transfer`

Preregistration:

- `docs/experiments/EI-BASIN-021-full-b16-transfer-preregister-v1.md`
- commit:
  `1484553 Preregister EI-BASIN-021 full-B16 transfer`

Validator:

- `experiments/ei_basin021_full_b16_transfer.py`
- commit:
  `e0fdf34 Implement EI-BASIN-021 full-B16 transfer validator`

Frozen observational model artifact:

- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- SHA-256:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

## Fresh population

Each regime used exactly:

- 64 worlds/block
- 4 blocks
- 256 worlds total

Per-regime gate:

- >=128 primary states total
- >=24 primary states in every block

No staged accrual.
No extra roots.

### N6 population

Natural dormant / primary states:

    **184 / 256**

Block counts:

- block 0: **49**
- block 1: **46**
- block 2: **44**
- block 3: **45**

Population gate: **PASS**

Exclusions:

- no natural dormant state: **72**
- other primary exclusions: **0**

### N10 population

Natural dormant / primary states:

    **213 / 256**

Block counts:

- block 0: **53**
- block 1: **51**
- block 2: **55**
- block 3: **54**

Population gate: **PASS**

Exclusions:

- no natural dormant state: **43**
- other primary exclusions: **0**

## Primary scoring rule

Per state:

    D_16Q = logloss(q50) - logloss(B16)

Positive means frozen B16 is better.

Inference:

- 100000 paired state-level bootstrap replicates
- resampling within block
- observed block sizes preserved

Per-regime SUPPORT requires:

- population gate passes
- mean D_16Q > 0
- one-sided 95% lower bootstrap bound > 0

## N6 result

Fresh mean log loss:

- q50: **0.577828**
- B16: **0.512789**

Observed mean advantage:

    **+0.065040**

Bootstrap:

- frozen seed: **782793188**
- one-sided lower95: **+0.011508**
- two-sided95: **[-0.000235, +0.120871]**
- one-sided upper95: **+0.112625**

The preregistered one-sided superiority condition passes.

Therefore:

# **N6 = FULL-TRANSFER-SUPPORT**

Secondary Brier:

- q50: **0.198221**
- B16: **0.163762**
- mean B16 improvement: **+0.034460**
- one-sided lower95: **+0.019132**

Fresh B16 outcome rank association:

- Spearman rho: **-0.65210**

Mean observed re-expression rate:

- **0.46467**

Mean frozen predicted probability:

- q50: **0.42773**
- B16: **0.47333**

Block-level mean log loss:

- block 0: q50 0.57825, B16 **0.50120**
- block 1: q50 0.63329, B16 **0.52568**
- block 2: q50 **0.50109**, B16 0.56233
- block 3: q50 0.59571, B16 **0.46379**

Three of four blocks favor B16 numerically; the formal inference is the
preregistered block-stratified aggregate.

## N10 result

Fresh mean log loss:

- q50: **0.572629**
- B16: **0.496614**

Observed mean advantage:

    **+0.076015**

Bootstrap:

- frozen seed: **1688640528**
- one-sided lower95: **+0.030159**
- two-sided95: **[+0.020555, +0.127028]**
- one-sided upper95: **+0.119271**

The preregistered superiority condition passes clearly.

Therefore:

# **N10 = FULL-TRANSFER-SUPPORT**

Secondary Brier:

- q50: **0.194363**
- B16: **0.155151**
- mean B16 improvement: **+0.039212**
- one-sided lower95: **+0.025813**

Fresh B16 outcome rank association:

- Spearman rho: **-0.59672**

Mean observed re-expression rate:

- **0.52465**

Mean frozen predicted probability:

- q50: **0.54306**
- B16: **0.52548**

Block-level mean log loss:

- block 0: q50 0.61152, B16 **0.51447**
- block 1: q50 0.44787, B16 **0.35473**
- block 2: q50 0.64383, B16 **0.53587**
- block 3: q50 0.57977, B16 **0.57312**

All four N10 blocks favor B16 numerically.

## Overall formal verdict

Preregistered rule:

- SUPPORT iff N6 and N10 are both FULL-TRANSFER-SUPPORT
- NO-SUPPORT iff both gates pass and at least one regime is
  FULL-TRANSFER-NO-SUPPORT
- INCONCLUSIVE iff either population gate fails

Both population gates pass.

Both regimes are FULL-TRANSFER-SUPPORT.

Therefore:

# **EI-BASIN-021 = SUPPORT**

## Mechanistic interpretation

This result cleanly separates **full-coordinate transfer** from **compressed
coordinate transfer**.

The frozen full sixteen-context owner-boundary predictor transfers from the
historical N8 / 64-handle regime to both:

- N6 / 48 handles
- N10 / 80 handles

without refitting.

Therefore the EI-BASIN-019 N10 failure cannot be attributed to disappearance
of the full owner-boundary predictive mechanism.

The strongest current interpretation is:

> the local owner-boundary reaction coordinate itself transfers across the
> tested pool-size range, while the fixed eight-context compression is
> regime-sensitive.

In other words:

    full B16 geometry/model
        -> transfers N6 / N8 / N10

    fixed B8 compression
        -> transfers N6 / N8
        -> fails N10

This localizes the N10 problem primarily to **compression / representation
budget**, not to the existence of the full owner-boundary signal.

## Relationship to EI-BASIN-019

EI-BASIN-019 remains NO-SUPPORT.

Nothing in EI-BASIN-021 repairs or reinterprets its formal verdict.

Instead, EI-BASIN-021 explains the failure boundary more precisely.

EI-BASIN-019 asked whether a fixed B8 compression transfers.

Answer:

- N6 yes
- N10 no

EI-BASIN-021 asks whether the full B16 predictor transfers.

Answer:

- N6 yes
- N10 yes

Thus:

> the larger-pool failure is **compression-specific under the tested
> contracts**, not a failure of the full reaction-coordinate predictor.

## Relationship to EI-BASIN-020

EI-BASIN-020 developed two outcome-independent candidate eight-context
selectors:

- B8G: geometry reconstruction
- B8P: frozen-probability reconstruction

Both were frozen before spent-outcome inspection.

Neither produced a compelling spent N10 rescue under the old transfer
contract.

EI-BASIN-021 therefore justifies keeping the next research focus on
**regime-robust compression**, rather than changing the full coordinate.

Do not refit B16 after this result.

## Execution chronology

The committed frozen runner completed and froze all 512 eligibility rows before
the outer MioDesk wrapper reached its 600-second execution limit.

Frozen population:

- N6 184 primary states
- N10 213 primary states

Both gates had already passed.

Outcome phases were then completed from that exact frozen eligibility file
using the same committed `e0fdf34` functions, roots, namespaces, predictions,
thresholds and bootstrap seeds.

No discovery population, eligibility criterion, model coefficient, threshold,
or seed contract was regenerated or changed.

## Integrity

Post-run checks:

- EI-008 frozen candidate diff from `9e8ce7c`: empty
- EI-BASIN-021 preregistration diff from `1484553`: empty
- frozen EI-BASIN-016 model SHA-256 unchanged:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`
- tracked deterministic regression: **294 / 294 PASS**

Fresh per-regime seed spaces:

- roots: **256**
- discovery: **32768**
- calibration: **4096**
- outcome: **16384**
- internal overlap: **0**

N6/N10 fresh spaces are mutually disjoint.

Pre-preregistration exact audit against **40** checked prior
historical/development spaces found:

- N6 collisions: **0 / 0 / 0**
- N10 collisions: **0 / 0 / 0**

No compressed coordinate enters the formal primary score.

## Raw result

`runs/ei-basin021-full-b16-transfer-heldout-v1/`

## Next research direction

Do not reopen or refit EI-BASIN-021.

The full coordinate now has fresh transfer evidence across N6/N8/N10.

The unresolved question is therefore:

> how can the full B16 geometry be compressed with a fixed or adaptive
> measurement budget without losing transfer across regime complexity?

Potential directions must remain outcome-independent during selector design.

High-information options include:

1. regime-robust context sampling/aggregation rules rather than one fixed
   eight-context subset;
2. randomized or stratified context designs with a fixed expected budget;
3. geometry-derived adaptive context acquisition where selection criteria do
   not inspect future outcomes;
4. low-rank / quadrature approximations to the sixteen-context mean;
5. explicit compression-error guarantees relative to B16 before any outcome
   bank is opened.

Do not select contexts from spent N10 outcome performance.
