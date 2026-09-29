# EI-BASIN-033 large-pool adaptive weighted k=8 transfer preregistration v1

Status: **PREREGISTERED / FRESH ROOTS UNOPENED**

Design:

`docs/experiments/EI-BASIN-033-large-pool-k8-transfer-design-v1.md`

Design commit:

`5a8561e Design EI-BASIN-033 large pool k8 transfer`

## Formal question

Does the already-supported adaptive weighted k=8 boundary compressor retain
predictive transfer at larger owner pools **N12** and **N16**, without any
retuning?

## Frozen scientific candidate

Exactly the EI-BASIN-024 mechanism:

1. 16 calibration-fast proposals;
2. full-16 fast barycenter target;
3. exhaustive 8-of-16 support search;
4. lexicographically first minimum;
5. nonnegative sum-to-one convex weights;
6. 8 owner-boundary evaluations;
7. weighted coordinate B8w;
8. unchanged EI-BASIN-016 boundary model.

No regime-specific fit, coefficient, threshold, or support rule.

Full B16 is evaluation-only.

## Frozen implementation-equivalence layer

Calibration proposal generation may use:

`src/folunar/calibration_fastpath.py`

Frozen SHA-256:

`06395d67f4f6e783933ac15ac76900af58269d6330c29ca102345ca4d5ae70f4`

EI-BASIN-031 equivalence result SHA-256:

`ef2d56d2a40664d0481310c20f39984e851528d5a075ee25b93610fc64d21006`

The helper is valid only for the calibration fast-vector return boundary.

It does not replace general EI-008 state dynamics.

## Frozen upstream hashes

EI-BASIN-016 model:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

EI-BASIN-022 selector:

`72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc`

EI-BASIN-023 weight rule:

`90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885`

## Population

Regimes:

- N12
- N16

Per regime:

- 4 blocks;
- 64 worlds/block;
- 256 worlds total.

Population PASS iff:

- primary eligible total >= **128**;
- every block primary eligible >= **24**.

If either regime fails the population gate:

- overall verdict = **INCONCLUSIVE**;
- do not add worlds;
- do not substitute roots;
- do not relax the gate;
- do not use secondary evidence to continue formal inference.

## Roots

### N12

- b0 = `40_100_173_421`
- b1 = `40_110_663_907`
- b2 = `40_120_381_559`
- b3 = `40_130_947_283`

### N16

- b0 = `40_200_271_637`
- b1 = `40_210_859_341`
- b2 = `40_220_493_721`
- b3 = `40_230_117_869`

World root:

`block_base + 1000*seed_index`

for `seed_index=0..63`.

## Namespaces

### N12

- discovery = `71_101_337_019`
- calibration = `71_201_889_071`
- future = `71_301_445_923`
- superiority bootstrap = `3_033_012_001`
- non-inferiority bootstrap = `3_033_012_002`

### N16

- discovery = `72_101_772_031`
- calibration = `72_201_296_883`
- future = `72_301_944_737`
- superiority bootstrap = `3_033_016_001`
- non-inferiority bootstrap = `3_033_016_002`

Seed formulas:

Discovery:

`root + discovery_namespace + pair*100 + branch*40 + step`

with:

- pair = 0..3
- branch = 0..1
- step = 0..15

Calibration:

`root + calibration_namespace + context_index*20`

with context index = 0..15.

Future:

`root + future_namespace + environment*20 + step`

with:

- environment = 0..15
- step = 0..3

Before execution, arithmetic audit must show:

- zero overlap between discovery/calibration/future spaces within regime;
- zero cross-regime overlap;
- all generated fresh seeds > **100_000_000_000**.

## Eligibility

Primary eligible iff:

- natural dormant state exists;
- frozen q50 is finite and > 1e-12;
- B8w is finite;
- B16 is finite;
- convex weights satisfy frozen constraints.

No future outcome is read during eligibility.

All 256 eligibility rows for a regime must be frozen before that regime's
outcome bank may be opened.

For maximal phase separation, formal execution should freeze **both regimes'
eligibility** before opening either outcome bank.

## Outcome contract

Untreated natural future:

- shared dormant fast midpoint;
- original old/new slow pair;
- shared wash within pair;
- ordinary same-owner chapters;
- 16 future environments;
- horizon 4;
- first exact owner divergence = re-expression.

No future-dependent routing or intervention.

## Primary A

`D_8Q = logloss(q50) - logloss(B8w)`

100000 paired state-level bootstrap replicates, resampled within block while
preserving observed block sizes.

Per-regime PASS iff:

- mean D_8Q > 0;
- one-sided lower95 > 0.

Use the frozen regime-specific superiority bootstrap seed.

## Primary B

`D_816 = logloss(B8w) - logloss(B16)`

Frozen non-inferiority margin:

`delta = 0.01`

100000 paired state-level bootstrap replicates, resampled within block while
preserving observed block sizes.

Per-regime PASS iff:

- one-sided upper95 < **0.01**.

The inequality is strict.

Use the frozen regime-specific non-inferiority bootstrap seed.

## Verdict

Per-regime SUPPORT iff:

- population PASS;
- Primary A PASS;
- Primary B PASS.

Overall:

- **SUPPORT** iff N12 and N16 both SUPPORT;
- **NO-SUPPORT** iff both population gates pass and at least one regime fails
  Primary A or Primary B;
- **INCONCLUSIVE** iff either population gate fails.

Secondary metrics cannot rescue the verdict.

## Integrity requirements before opening roots

Required:

1. design and preregistration committed;
2. EI-008 historical freeze unchanged;
3. upstream hash guards pass;
4. calibration fastpath hash guard passes;
5. EI-BASIN-031 equivalence-result hash guard passes;
6. seed arithmetic audit passes;
7. formal runner tests pass;
8. tracked deterministic regression passes.

If an integrity requirement fails, do not open formal roots until the
implementation issue is repaired without changing the frozen scientific
contract.

## Reporting

Report:

- eligibility counts by regime/block;
- canonical eligibility hash;
- outcome counts/hash;
- Primary A/B bootstrap statistics;
- per-regime and overall verdict;
- coordinate reconstruction diagnostics;
- probability reconstruction diagnostics;
- support/weight diagnostics;
- timing diagnostics;
- scientific-algorithm-changed flag.

No post-result threshold changes.
