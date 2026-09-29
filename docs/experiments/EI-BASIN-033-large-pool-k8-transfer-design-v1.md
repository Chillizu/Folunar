# EI-BASIN-033 large-pool adaptive weighted k=8 transfer design v1

Status: **FORMAL TRANSFER DESIGN / FRESH N12 + N16**

## Motivation

EI-BASIN-024 formally established that the frozen adaptive weighted k=8
boundary compressor transfers across fresh N6/N8/N10 populations.

The supported scientific mechanism is:

1. generate 16 calibration-fast proposals;
2. select the lexicographically first 8-of-16 support whose unweighted fast
   barycenter best approximates the full-16 fast barycenter;
3. solve nonnegative sum-to-one convex weights minimizing weighted-fast
   barycenter error to the same full-16 target;
4. evaluate owner-boundary distance on exactly those 8 selected contexts;
5. form `B8w`;
6. map `B8w` through the unchanged EI-BASIN-016 boundary model.

EI-BASIN-029/030 did not justify reducing the proposal count or replacing the
exhaustive support search. EI-BASIN-031 verified an implementation-only
calibration fastpath that preserves all proposal vectors bitwise.

The next scientific question is therefore **regime extrapolation**, not another
compression retune.

## Question

Does the unchanged adaptive weighted k=8 mechanism retain predictive transfer
when the owner pool is increased beyond the formally tested N6/N8/N10 range?

Fresh regimes:

- **N12** owners;
- **N16** owners.

## Frozen candidate

No scientific parameter is changed from EI-BASIN-024.

Candidate runtime contract:

- 16 calibration-fast proposals;
- exact full-16 fast barycenter target;
- exhaustive `C(16,8)=12870` support search;
- lexicographic tie break;
- nonnegative sum-to-one convex weighting;
- exactly 8 owner-boundary evaluations;
- unchanged EI-BASIN-016 boundary model;
- no refit, recalibration, or regime-specific coefficient.

Full B16 is evaluation-only and may not affect support selection, weights, or
candidate prediction.

## EI-BASIN-031 implementation layer

Fresh execution may use:

`src/folunar/calibration_fastpath.py`

only for calibration proposal generation.

This does not define a new scientific estimator.

EI-BASIN-031 audited:

- 591 spent states;
- 9456 calibration proposal vectors;
- 0 proposal mismatches;
- max absolute element difference 0.0;
- 0 fast-matrix mismatches;
- 0 support mismatches;
- 0 convex-weight mismatches;
- 0 selector/weight residual mismatches.

The helper returns only the final calibration fast vector and does not claim
Q/rank state equivalence.

Frozen fastpath SHA-256:

`06395d67f4f6e783933ac15ac76900af58269d6330c29ca102345ca4d5ae70f4`

Frozen equivalence-result SHA-256:

`ef2d56d2a40664d0481310c20f39984e851528d5a075ee25b93610fc64d21006`

## Frozen upstream guards

EI-BASIN-016 observational model SHA-256:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

EI-BASIN-022 selector SHA-256:

`72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc`

EI-BASIN-023 weight-rule SHA-256:

`90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885`

## Fresh population

Per regime:

- 4 independent blocks;
- 64 worlds/block;
- 256 worlds total;
- no staged accrual;
- no replacement roots;
- no post-gate extra worlds.

Population gate:

- at least **128** primary states total;
- at least **24** primary states in each block.

Primary eligibility requires:

- a natural dormant state;
- finite positive frozen q50;
- finite B8w;
- finite B16;
- valid convex weights.

No future outcome may enter eligibility.

If either regime fails its population gate:

- EI-BASIN-033 overall status is **INCONCLUSIVE**;
- do not add roots;
- do not relax the gate;
- do not open extra regimes to rescue the experiment.

## Fresh root blocks

### N12

- block 0: `40_100_173_421`
- block 1: `40_110_663_907`
- block 2: `40_120_381_559`
- block 3: `40_130_947_283`

### N16

- block 0: `40_200_271_637`
- block 1: `40_210_859_341`
- block 2: `40_220_493_721`
- block 3: `40_230_117_869`

Per world:

`root = block_base + 1000 * seed_index`

with `seed_index = 0..63`.

## Fresh namespaces

### N12

- discovery: `71_101_337_019`
- calibration: `71_201_889_071`
- future: `71_301_445_923`
- superiority bootstrap: `3_033_012_001`
- non-inferiority bootstrap: `3_033_012_002`

### N16

- discovery: `72_101_772_031`
- calibration: `72_201_296_883`
- future: `72_301_944_737`
- superiority bootstrap: `3_033_016_001`
- non-inferiority bootstrap: `3_033_016_002`

Seed formulas remain structurally unchanged:

Discovery:

`root + discovery_namespace + pair*100 + branch*40 + step`

Calibration:

`root + calibration_namespace + context_index*20`

Future:

`root + future_namespace + environment*20 + step`

The fresh generated-seed band must be arithmetically disjoint from all prior
formal seed spaces before any world is opened.

Conservative prior numeric upper band for this audit:

`100_000_000_000`

All EI-BASIN-033 generated discovery/calibration/future seeds must lie above
that value.

## Future outcome

Use the same established untreated natural future contract:

- shared dormant fast midpoint;
- original old/new slow pair;
- shared wash within pair;
- ordinary same-owner chapters;
- 16 future environments;
- horizon 4;
- first exact owner divergence defines re-expression.

No intervention or outcome-dependent routing is added.

## Primary A — B8w superiority over q50

Per eligible state:

`D_8Q = logloss(q50) - logloss(B8w)`

Inference:

- paired state-level bootstrap;
- 100000 replicates;
- resample within block preserving observed block sizes;
- frozen regime-specific superiority seed.

Per-regime PASS iff:

- mean `D_8Q > 0`;
- one-sided lower95 `> 0`.

## Primary B — B8w non-inferiority to B16

Per eligible state:

`D_816 = logloss(B8w) - logloss(B16)`

Frozen non-inferiority margin:

`delta = 0.01`

Inference:

- paired state-level bootstrap;
- 100000 replicates;
- resample within block preserving observed block sizes;
- frozen regime-specific non-inferiority seed.

Per-regime PASS iff:

- one-sided upper95 `< 0.01`.

The inequality is strict.

No rounding may rescue a boundary miss.

## Verdict

Per-regime SUPPORT requires:

- population gate PASS;
- Primary A PASS;
- Primary B PASS.

Overall:

- **SUPPORT** iff both N12 and N16 are SUPPORT;
- **NO-SUPPORT** iff both population gates pass and at least one regime fails
  Primary A or B;
- **INCONCLUSIVE** iff either population gate fails.

No secondary metric may rescue the verdict.

## Secondary diagnostics

Report but do not use to alter the verdict:

- B8w/B16 coordinate RMSE, MAE, bias, normalized RMSE;
- Spearman(B8w,B16);
- probability reconstruction RMSE;
- weight ESS and max weight;
- support diversity;
- support inclusion frequencies;
- calibration / support-search / boundary timing;
- fastpath provenance.

## What EI-BASIN-033 can establish

A SUPPORT result would extend the tested transfer range of the frozen adaptive
weighted k8 mechanism from N6/N8/N10 to N12/N16.

It would not prove:

- universal owner-count transfer;
- global minimality of 8 boundary evaluations;
- semantic interest or curiosity;
- prospective utility;
- transfer to different world generators;
- that the 16-proposal budget is globally minimal.

A NO-SUPPORT result must be preserved and may not be repaired on the same fresh
outcomes.
