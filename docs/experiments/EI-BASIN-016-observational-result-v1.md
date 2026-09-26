# EI-BASIN-016 fresh observational validation result v1

Status: **SUPPORT**

Secondary incremental-q50 status: **NO-DETECTED-INCREMENT**

This is the fresh, non-interventional validation preregistered in:

- `docs/experiments/EI-BASIN-016-observational-preregister-v1.md`
- preregistration commit:
  `082e49e Preregister EI-BASIN-016 observational validation`

Population/scoring design:

- `docs/experiments/EI-BASIN-016-population-and-scoring-design-v1.md`
- commit:
  `a96d007 Design EI-BASIN-016 observational validation`

Frozen model artifact:

- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- source commit:
  `69be9c7 Develop natural boundary observational models`
- frozen SHA-256:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Validator:

- `experiments/ei_basin016_observational_validation.py`
- commit:
  `91a1b86 Implement EI-BASIN-016 fixed observational validator`

EI-BASIN-015 remains formally closed as **SUPPORT**.

## Questions

Primary:

> Does the frozen owner-boundary model achieve lower fresh proper-scoring loss
> than the frozen q50 model?

Secondary:

> After B_nat is already present, is there detectable fresh incremental
> predictive value from q50 under the frozen combo model?

No model was refit on fresh EI-BASIN-016 data.

## Fresh population

Exactly 256 fresh worlds were instantiated:

- 64 worlds/block
- new roots
- new discovery namespace
- new calibration namespace
- new outcome namespace

Natural dormant states found:

    **195 / 256**

All 195 natural states had:

- finite positive q50
- finite B_nat

Therefore the primary common subset is:

    **195 states**

Block counts:

- block 0: **51**
- block 1: **45**
- block 2: **45**
- block 3: **54**

The preregistered population gate required:

- >=144 primary states total
- >=30 primary states in every block

Both conditions passed.

Population exclusions:

- no natural dormant state: **61**
- q50 ineligible: **0**
- nonfinite B_nat: **0**

## Frozen model predictions

The four serialized models were applied exactly as frozen:

- baseline
- q50
- boundary
- combo

Feature means, scales, coefficients, intercepts, transforms and clipping rules
were not refit or altered.

## Fresh mean log loss

Primary common subset, N=195:

- baseline: **0.534489**
- q50: **0.512039**
- boundary: **0.438778**
- combo: **0.438723**

Thus the boundary model improves substantially over the q50 model.

The combo model is numerically almost identical to boundary-only.

## Fresh mean Brier score

- baseline: **0.182364**
- q50: **0.171152**
- boundary: **0.136470**
- combo: **0.136230**

Brier scoring agrees with the primary log-loss ordering.

## Primary boundary-over-q50 contrast

Per state:

    D_BQ = logloss(q50) - logloss(boundary)

Observed mean:

    **+0.0732610**

Positive means boundary is better.

Preregistered inference:

- 100,000 paired state-level bootstrap replicates
- resampling within block
- block sizes preserved
- frozen seed **3577143160**

One-sided 95% lower percentile bound:

    **+0.0269353**

Two-sided bootstrap 95% interval:

    **[+0.0169198, +0.118885]**

The formal SUPPORT rule required:

- population gate passes
- observed mean >0
- one-sided lower95 >0

All conditions pass.

Therefore:

# **EI-BASIN-016 = SUPPORT**

Specifically, the frozen local owner-boundary observational model is
prospectively superior to the frozen q50 observational model on the fresh
EI-BASIN-016 population under the preregistered proper-scoring test.

## Block-level stability

Fresh mean log loss by block:

### block 0, n=51

- baseline: 0.54198
- q50: 0.53349
- boundary: **0.46495**
- combo: 0.46753

### block 1, n=45

- baseline: 0.58629
- q50: 0.57394
- boundary: **0.42997**
- combo: 0.43135

### block 2, n=45

- baseline: 0.52890
- q50: 0.48336
- boundary: 0.41691
- combo: **0.41278**

### block 3, n=54

- baseline: 0.48891
- q50: 0.46409
- boundary: 0.43963
- combo: **0.43927**

Boundary beats q50 in all four fresh blocks.

## q50 incremental value after B_nat

Per state:

    D_CB = logloss(boundary) - logloss(combo)

Positive means combo is better.

Observed mean:

    **+0.0000546**

Block-stratified bootstrap:

- 100,000 replicates
- deterministic substream seed **3577143161**

One-sided 95% lower percentile bound:

    **-0.0026477**

Two-sided 95% interval:

    **[-0.0031786, +0.0031887]**

The preregistered incremental-support rule is not met.

Therefore:

# **q50-after-B_nat = NO-DETECTED-INCREMENT**

This means EI-BASIN-016 did not detect fresh incremental q50 predictive value
after B_nat under the frozen linear-logistic model family.

It does **not** establish mathematical or universal sufficiency of B_nat.

No equivalence or non-inferiority margin was preregistered.

## Secondary Brier contrasts

Boundary over q50:

- mean improvement: **+0.0346814**
- one-sided lower95: **+0.0231539**
- two-sided95: **[+0.0209336, +0.0483804]**

Combo over boundary:

- mean improvement: **+0.0002401**
- one-sided lower95: **-0.0006202**
- two-sided95: **[-0.0007808, +0.0013225]**

Brier therefore reproduces the same qualitative conclusion.

## Fresh rank associations

Against fresh untreated future re-expression rate:

- B_nat: Spearman rho = **-0.69728**
- q50: Spearman rho = **-0.46652**

Both associations are in the expected direction, but B_nat is substantially
stronger descriptively.

These rank associations are secondary and do not determine the formal verdict.

## Mechanistic interpretation

EI-BASIN-015 showed that a q50-independent owner-boundary calibration
coordinate can prospectively select slow geometries with very different future
re-expression risk.

EI-BASIN-016 now shows that the same local owner-boundary geometry is also
prospectively useful **without any intervention**:

- the original untreated dormant pair is observed;
- B_nat is computed from the frozen calibration context bank;
- frozen observational models are applied without refitting;
- future outcomes come from a disjoint fresh outcome bank.

The boundary model materially outperforms the q50 model.

The strongest current interpretation is:

> local placement of the untreated latent slow pair relative to different-owner
> decision-cell boundaries captures more fresh predictive information about
> re-expression than the broader q50 observability summary under this frozen
> architecture/process.

Furthermore, under the frozen model family, no additional q50 value was
detected once B_nat was included.

## Relationship between q50 and B_nat

These results do not make q50 obsolete.

q50 remains:

- a successful prospective observability coordinate;
- historically useful for discovering the slow-geometry mechanism;
- predictive on fresh untreated states.

EI-BASIN-016 instead localizes its predictive information more sharply:

- q50 summarizes broad shared-context susceptibility;
- B_nat directly measures local cross-owner boundary safety under the frozen
  calibration contexts.

The fresh result supports B_nat as the stronger local predictive coordinate
within the tested model family.

## What EI-BASIN-016 establishes

Within this architecture/process:

1. the frozen boundary observational model prospectively outperforms the frozen
   q50 observational model on fresh states;
2. this superiority is present under both log loss and Brier score;
3. all four blocks show the same boundary-over-q50 direction;
4. no fresh incremental q50 value after B_nat is detected under the frozen
   combo model.

## What EI-BASIN-016 does not establish

It does not establish:

- universal predictive sufficiency of B_nat;
- exact conditional independence of outcomes from q50 given B_nat;
- transfer to unrelated architectures or memory regimes;
- that 16 calibration contexts are necessary or minimal;
- consciousness, awareness, desire, curiosity, selfhood, or subjective
  salience.

## Integrity

Post-run checks are green:

- EI-008 frozen candidate diff from `9e8ce7c`: empty
- EI-BASIN-016 preregistration diff from `082e49e`: empty
- frozen model SHA-256 unchanged:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`
- tracked deterministic regression suite: **294 / 294 PASS**
- fresh discovery seeds: **32768**
- fresh calibration seeds: **4096**
- fresh outcome seeds: **16384**
- fresh discovery/calibration/outcome spaces mutually disjoint
- exact post-run audit against **28** checked spent/development spaces:
  - discovery collisions: **0**
  - calibration collisions: **0**
  - outcome collisions: **0**

Unrelated concurrent workspace files were deliberately left untouched.

## Next research direction

The highest-information next question is no longer whether B_nat beats q50 in
this fixed observational family; that now has fresh support.

Next directions should test **compression and scope**:

1. calibration-bank compression:
   can 16 contexts be reduced to 8, 4, or 1 while preserving fresh score?
2. regime transfer:
   does B_nat remain predictive under changed pool size or memory-generation
   regime?
3. nonlinear residual sufficiency:
   can richer pre-frozen models detect residual q50 information beyond B_nat?
4. mechanistic decomposition of B_nat itself:
   which owner-boundary/context statistics carry most of its predictive value?

Do not refit or reinterpret EI-BASIN-016 itself.

## Files

- population/scoring design:
  `docs/experiments/EI-BASIN-016-population-and-scoring-design-v1.md`
- frozen models:
  `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- preregistration:
  `docs/experiments/EI-BASIN-016-observational-preregister-v1.md`
- validator:
  `experiments/ei_basin016_observational_validation.py`
- raw result:
  `runs/ei-basin016-observational-heldout-v1/`
