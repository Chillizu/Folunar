# EI-BASIN-018 eight-context fresh compression result v1

Status: **SUPPORT**

EI-BASIN-017 remains formally closed as **NO-SUPPORT**.

EI-BASIN-018 prospectively tested the already-fixed eight-context boundary
predictor against both:

- the frozen EI-BASIN-016 q50 predictor; and
- the full sixteen-context boundary predictor B16.

No EI-BASIN-017 outcome was used to alter the B8 subset, frozen model,
non-inferiority margin, roots, namespaces, or verdict rule.

## Frozen design

Population/scoring design:

- `docs/experiments/EI-BASIN-018-population-and-scoring-design-v1.md`
- commit `b2b5b30 Design EI-BASIN-018 eight-context validation`

Preregistration:

- `docs/experiments/EI-BASIN-018-eight-context-preregister-v1.md`
- commit `01ec5b3 Preregister EI-BASIN-018 eight-context validation`

Validator:

- `experiments/ei_basin018_eight_context_validation.py`
- commit `70d78f1 Implement EI-BASIN-018 eight-context validator`

Frozen model artifact:

- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- SHA-256:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Frozen B8 context indices:

    [15, 10, 2, 0, 13, 1, 4, 12]

B8 reads only those eight contexts.

B16 uses all sixteen contexts only as the full-coordinate reference.

## Fresh population

Exactly:

- **72 worlds/block**
- **288 worlds total**

Natural dormant / primary states:

- **216 / 288**

Block counts:

- block 0: **57**
- block 1: **53**
- block 2: **53**
- block 3: **53**

The frozen population gate required:

- at least **144** primary states total;
- at least **30** primary states per block.

The gate passed.

Exclusions:

- no natural dormant state: **72**
- other primary exclusions: **0**

## Fresh mean log loss

N=216:

- q50: **0.604269**
- B8: **0.503995**
- B16: **0.502089**

Thus B8 is very close to B16 while materially outperforming q50.

## Primary A: B8 superiority over q50

Contrast:

    D_8Q = logloss(q50) - logloss(B8)

Observed mean:

    **+0.100273**

Preregistered block-stratified paired bootstrap:

- **100000** replicates
- frozen superiority seed **1724675623**

One-sided 95% lower bound:

    **+0.049236**

Two-sided 95% interval:

    **[+0.039257, +0.163517]**

The preregistered superiority condition passes.

## Primary B: B8 non-inferiority to B16

Contrast:

    D_8_16 = logloss(B8) - logloss(B16)

Smaller is better for B8.

Observed mean degradation:

    **+0.001906**

Frozen non-inferiority margin:

    **0.010000**

Preregistered block-stratified paired bootstrap:

- **100000** replicates
- frozen non-inferiority seed **1724675624**

One-sided 95% upper bound:

    **+0.009151**

Two-sided 95% interval:

    **[-0.006878, +0.010498]**

The preregistered non-inferiority condition required:

    upper95(D_8_16) < 0.01

and therefore passes.

## Formal verdict

The EI-BASIN-018 SUPPORT rule required:

1. population gate passes;
2. B8 superiority over q50 passes;
3. B8 non-inferiority to B16 passes.

All three conditions pass.

Therefore:

# **EI-BASIN-018 = SUPPORT**

Within this frozen architecture/process and the preregistered 0.01 log-loss
non-inferiority margin, an eight-context boundary coordinate preserves the
predictive utility of the full sixteen-context coordinate while using **50%
fewer calibration contexts**.

## Block-level log loss

### block 0, n=57

- q50: 0.65416
- B8: 0.54594
- B16: 0.53891

### block 1, n=53

- q50: 0.62269
- B8: 0.51074
- B16: 0.51070

### block 2, n=53

- q50: 0.57343
- B8: 0.45022
- B16: 0.44661

### block 3, n=53

- q50: 0.56303
- B8: 0.50591
- B16: 0.50936

B8 beats q50 in all four blocks.

B8 is not uniformly numerically better than B16; the formal claim is
non-inferiority under the frozen aggregate margin, not superiority.

## Coordinate fidelity

Fresh B8 vs B16 coordinate fidelity:

- Spearman rho: **0.982266**
- prediction MAE between B8 and B16 models: **0.0257303**

Fresh rank association with untreated future re-expression:

- B8: **rho = -0.662414**
- B16: **rho = -0.669731**
- q50: **rho = -0.394737**

The eight-context coordinate therefore retains almost all of the observed
rank geometry of the sixteen-context coordinate on this fresh population.

These are secondary descriptive results and do not determine the formal
verdict.

## Secondary Brier score

Mean Brier:

- q50: **0.201818**
- B8: **0.161269**
- B16: **0.160226**

B8 over q50 improvement:

- mean **+0.0405493**
- one-sided lower95 **+0.0251977**
- two-sided95 **[+0.0221854, +0.0588117]**

B8 minus B16 degradation:

- mean **+0.0010424**
- one-sided upper95 **+0.0036802**
- two-sided95 **[-0.0022209, +0.0041811]**

Brier is consistent with the primary log-loss result.

## Relationship to EI-BASIN-017

EI-BASIN-017 tested a fixed four-context predictor and formally returned
**NO-SUPPORT**.

EI-BASIN-018 does not repair, reinterpret, or erase that result.

The combined evidence is:

- 16 contexts: fresh predictive SUPPORT in EI-BASIN-016;
- 8 contexts: fresh non-inferior SUPPORT in EI-BASIN-018;
- 4 contexts: fresh NO-SUPPORT in EI-BASIN-017.

Therefore the current evidence supports **50% compression**, but not the tested
75% compression.

It does **not** establish that eight contexts are minimal.

The supported minimal budget is only bounded by the tested points:

    4 contexts: unsupported
    8 contexts: supported

A minimum, if desired, requires a separately frozen intermediate-budget test.

## Interpretation

The owner-boundary reaction coordinate does not require all sixteen calibration
contexts used in EI-BASIN-015/016 to retain its fresh predictive value.

At least for the fixed B8 subset and frozen model family, half of that
calibration bank is enough to preserve prediction within the preregistered
0.01 log-loss tolerance.

This strengthens the interpretation that the signal is not merely an
idiosyncratic average over a large calibration ensemble.

However, it does not establish:

- context-independence;
- that any arbitrary eight contexts would work;
- that eight is the minimal budget;
- transfer to different pool sizes or memory-generation regimes;
- universal sufficiency of B8/B16;
- consciousness, awareness, desire, curiosity, selfhood, or subjective
  salience.

## Integrity

Post-run checks:

- EI-008 frozen candidate diff from `9e8ce7c`: empty;
- EI-BASIN-018 preregistration diff from `01ec5b3`: empty;
- frozen EI-BASIN-016 model artifact hash unchanged;
- tracked deterministic regression: **294 / 294 PASS**;
- fresh discovery / calibration / outcome seed counts:
  **36864 / 4608 / 18432**;
- fresh seed spaces mutually disjoint;
- preregistered exact audit against **34** checked prior/development spaces:
  **0 discovery / 0 calibration / 0 outcome collisions**;
- EI-BASIN-018 root/namespace literals do not occur in other EI-BASIN runners.

Unrelated concurrent workspace files were left untouched.

## Raw result

`runs/ei-basin018-eight-context-heldout-v1/`

The detached run wrapper also exited **0**.

## Next research direction

Do not retune EI-BASIN-017 or EI-BASIN-018.

The next compression question, if pursued, should be a separately frozen
intermediate budget such as six contexts, selected without using fresh
outcomes.

Alternatively, higher-information scope work can now test transfer of the
eight-context coordinate across pool size or memory-generation regime.

Any intermediate-budget experiment must avoid interpreting 4-fail / 8-pass as
proof that the true minimum is eight.
