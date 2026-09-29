# EI-BASIN-026 weighted adaptive k=6 transfer preregistration v1

Status: **PREREGISTERED / NOT RUN**

No EI-BASIN-026 formal world or outcome has been instantiated before this
preregistration.

## Frozen upstream artifacts

EI-BASIN-025 candidate file:

`experiments/ei_basin025_adaptive_weighted_k6_dev.py`

SHA-256:

`46e254020bdff60feafb17e84c6471384130b283c7996576b20fcd67fa4b9adb`

Frozen observational model:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

Candidate lineage:

- `b53e1c7 Design EI-BASIN-025 k6 budget frontier`
- `059b3d0 Implement EI-BASIN-025 k6 geometry development`
- `efca902 Fix EI-BASIN-025 k8 reference lookup` — reporting-only
- `da4a05c Record EI-BASIN-025 k6 development go`
- `fb5a173 Design EI-BASIN-026 k6 transfer`

EI-BASIN-024 outcomes and any future EI-BASIN-026 outcome are forbidden from
candidate tuning.

## Fresh population

For each N6, N8 and N10:

`64 worlds/block x 4 blocks = 256 worlds`

No staged accrual.
No extra roots.

### N6 roots

- 30100173421
- 30110663907
- 30120381559
- 30130947283

### N8 roots

- 30200271637
- 30210859341
- 30220493721
- 30230117869

### N10 roots

- 30300761291
- 30310349817
- 30320925463
- 30330538109

`root = block_base + 1000 * seed_index`, seed_index 0..63.

## Fresh namespaces

N6:

- discovery 60101337019
- calibration 60201889071
- future 60301445923
- superiority bootstrap 3026006001
- non-inferiority bootstrap 3026006002

N8:

- discovery 61101772031
- calibration 61201296883
- future 61301944737
- superiority bootstrap 3026008001
- non-inferiority bootstrap 3026008002

N10:

- discovery 62101158349
- calibration 62201733103
- future 62301380657
- superiority bootstrap 3026010001
- non-inferiority bootstrap 3026010002

## Seed formulas

Discovery:

`root + discovery_namespace + pair*100 + branch*40 + step`

pair 0..3, branch 0..1, step 0..15.

Calibration:

`root + calibration_namespace + context_index*20`

context 0..15.

Outcome:

`root + future_namespace + environment*20 + step`

environment 0..15, step 0..3.

## Pre-preregistration seed audit

`experiments/ei_basin026_seed_audit.py`

Per regime:

- roots 256
- discovery 32768
- calibration 4096
- outcome 16384
- all internal overlaps 0

Across N6/N8/N10:

- all cross-space overlaps 0

Fresh generated seed ranges:

- N6: 90201510440 .. 90432456509
- N8: 91302043668 .. 91532125909
- N10: 92401919640 .. 92631982069

All are above the conservative prior upper band of 63000000000.

## Candidate algorithm — frozen

For each natural dormant state:

1. generate exactly 16 frozen calibration-fast proposals;
2. enumerate all 8008 six-context subsets;
3. choose the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast barycenter and the full-16 fast barycenter;
4. solve nonnegative sum-to-one convex weights minimizing selected-fast
   weighted barycenter error to the full-16 fast barycenter;
5. evaluate owner-boundary distance on exactly those six selected contexts;
6. define B6w as the convex weighted boundary mean.

Frozen weight solve:

- SLSQP
- uniform 1/6 initialization
- bounds [0,1]
- equality sum(w)=1
- ftol 1e-14
- maxiter 300
- no regularizer
- no learned correction
- no regime-specific parameter

Failure of the deterministic optimizer is an implementation failure for that
state and may not be silently replaced after outcome opening.

## Full B16 oracle

The validator separately evaluates all 16 boundary contexts to obtain B16 for
the common comparison subset.

B16 may not influence:

- k=6 subset selection
- convex weights
- B6w
- B6w prediction

## Primary eligibility

A state enters the common primary subset iff:

- a natural dormant state exists;
- canonical q50 is finite and >1e-12;
- B6w is finite;
- B16 is finite;
- the convex solver satisfies the frozen constraints.

No outcome property enters eligibility.

## Population gate

Per regime:

- >=128 primary states total
- >=24 primary states in every block

All 256 eligibility rows for a regime must be frozen before that regime's
outcome bank is opened.

If any regime fails the gate:

`EI-BASIN-026 = INCONCLUSIVE`

No extra roots and no gate relaxation.

## Outcome

Exactly the established untreated natural future:

- shared fast midpoint
- original dormant slow pair
- shared wash within pair
- ordinary same-owner chapters
- 16 environments
- horizon 4
- first exact owner divergence = re-expression

## Frozen predictions

q50:

- frozen EI-BASIN-016 q50 model

B6w:

- frozen EI-BASIN-016 boundary model
- unchanged baseline features
- B6w in the boundary-coordinate slot

B16:

- same frozen boundary model
- full B16 in the boundary-coordinate slot

No coefficient, intercept, feature transform, feature scale, calibration or
threshold may be refit.

## Primary A — B6w over q50

Per state:

`D_6Q = logloss(q50) - logloss(B6w)`

Inference per regime:

- 100000 paired state-level bootstrap replicates
- resample within block
- preserve observed block sizes
- use the frozen regime-specific superiority seed

Pass iff:

- mean D_6Q > 0
- one-sided 95% lower bootstrap bound > 0

## Primary B — B6w non-inferior to B16

Per state:

`D_616 = logloss(B6w) - logloss(B16)`

Frozen margin:

`delta = 0.01`

Inference:

- same 100000 block-stratified paired bootstrap scheme
- frozen regime-specific non-inferiority seed

Pass iff:

- one-sided 95% upper bootstrap bound < 0.01

## Verdict

Per regime:

`WEIGHTED-B6-TRANSFER-SUPPORT`

iff population gate + Primary A + Primary B all pass.

If population gate passes but A or B fails:

`WEIGHTED-B6-TRANSFER-NO-SUPPORT`

Overall:

- SUPPORT iff N6, N8 and N10 all SUPPORT
- NO-SUPPORT iff all gates pass and at least one regime is NO-SUPPORT
- INCONCLUSIVE iff any population gate fails

No secondary result may rescue the verdict.

## Integrity before opening formal roots

Must pass:

- EI-008 diff against historical freeze is empty
- EI-BASIN-016 model hash guard
- EI-BASIN-025 candidate hash guard
- EI-BASIN-025 algorithm tests
- tracked deterministic regression
- this preregistration has no diff from its freeze commit
- arithmetic seed audit

Implementation must be committed separately after this preregistration and
before the first formal EI-BASIN-026 world is instantiated.
