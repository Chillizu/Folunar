# EI-BASIN-026 weighted adaptive k=6 transfer design v1

Status: **DESIGN / NOT RUN**

EI-BASIN-025 outcome-independent development passed all four predeclared
reconstruction gates and froze a credible six-boundary-evaluation candidate.

EI-BASIN-026 is the fresh confirmatory transfer test.

## Frozen candidate lineage

- EI-BASIN-025 design:
  `b53e1c7 Design EI-BASIN-025 k6 budget frontier`
- EI-BASIN-025 implementation:
  `059b3d0 Implement EI-BASIN-025 k6 geometry development`
- reporting-only comparator-key fix:
  `efca902 Fix EI-BASIN-025 k8 reference lookup`
- EI-BASIN-025 development verdict:
  `da4a05c Record EI-BASIN-025 k6 development go`

No EI-BASIN-024 outcome and no future EI-BASIN-026 outcome may alter the
candidate.

## Frozen k=6 algorithm

For each state:

1. generate 16 calibration-fast proposals;
2. enumerate all C(16,6)=8008 six-context subsets;
3. select the lexicographically first subset minimizing distance between its
   unweighted fast barycenter and the full-16 fast barycenter;
4. solve nonnegative sum-to-one weights on those six selected fasts minimizing
   weighted-fast barycenter distance to the full-16 barycenter;
5. evaluate owner-boundary distance on exactly those six selected contexts;
6. define B6w as the convex weighted boundary mean.

Weight solve remains:

- SLSQP;
- uniform 1/6 initialization;
- bounds [0,1];
- exact sum(w)=1;
- ftol 1e-14;
- maxiter 300;
- no regularizer;
- no learned correction;
- no regime-specific parameter.

## Fresh population

For each N6, N8 and N10:

- 64 worlds/block;
- 4 blocks;
- 256 worlds total;
- no staged accrual;
- no extra roots.

Population gate per regime:

- >=128 primary states total;
- >=24 primary states in each block.

## Proposed fresh roots

N6 block bases:

- 30100173421
- 30110663907
- 30120381559
- 30130947283

N8 block bases:

- 30200271637
- 30210859341
- 30220493721
- 30230117869

N10 block bases:

- 30300761291
- 30310349817
- 30320925463
- 30330538109

For every regime:

`root = block_base + 1000 * seed_index`, seed_index 0..63.

## Proposed fresh namespaces

N6:

- discovery: 60101337019
- calibration: 60201889071
- future: 60301445923
- superiority bootstrap: 3026006001
- non-inferiority bootstrap: 3026006002

N8:

- discovery: 61101772031
- calibration: 61201296883
- future: 61301944737
- superiority bootstrap: 3026008001
- non-inferiority bootstrap: 3026008002

N10:

- discovery: 62101158349
- calibration: 62201733103
- future: 62301380657
- superiority bootstrap: 3026010001
- non-inferiority bootstrap: 3026010002

Seed formulas inherit EI-BASIN-024:

- discovery:
  root + discovery_namespace + pair*100 + branch*40 + step
- calibration:
  root + calibration_namespace + context*20
- outcome:
  root + future_namespace + environment*20 + step

The arithmetic-only seed audit must pass before preregistration.

## Eligibility

Common primary subset iff:

- natural dormant state exists;
- canonical q50 finite and >1e-12;
- B6w finite;
- B16 finite;
- convex solver satisfies the frozen constraints.

B16 is evaluated separately as an oracle comparator and may not influence the
selected subset, weights, B6w or B6w prediction.

## Outcome

Exactly the established untreated natural future:

- shared fast midpoint;
- original dormant slow pair;
- shared wash within pair;
- normal same-owner chapters;
- 16 environments;
- horizon 4;
- first exact owner divergence = re-expression.

## Frozen predictions

- q50: frozen EI-BASIN-016 q50 model;
- B6w: frozen EI-BASIN-016 boundary model with B6w in the boundary slot;
- B16: same frozen boundary model with full B16.

No refit or recalibration.

## Primary A — B6w superiority over q50

Per state:

`D_6Q = logloss(q50) - logloss(B6w)`

Per regime, 100000 paired state-level bootstrap replicates, resampling within
block with frozen seed.

Pass iff:

- mean D_6Q > 0;
- one-sided lower95 > 0.

## Primary B — B6w non-inferiority to B16

Per state:

`D_616 = logloss(B6w) - logloss(B16)`

Frozen margin:

`delta = 0.01`

Same block-stratified bootstrap.

Pass iff:

- one-sided upper95 < 0.01.

## Verdict

Per regime SUPPORT iff population gate + Primary A + Primary B all pass.

Overall:

- SUPPORT iff N6/N8/N10 all SUPPORT;
- NO-SUPPORT iff all population gates pass and at least one regime fails A/B;
- INCONCLUSIVE iff any population gate fails.

No secondary metric may rescue the verdict.

## Integrity before formal roots

Must pass:

- EI-008 historical freeze unchanged;
- EI-BASIN-016 model hash guard;
- frozen EI-BASIN-025 candidate-file hash guard;
- EI-BASIN-025 algorithm tests;
- tracked deterministic regression;
- preregistration diff empty after freeze;
- arithmetic seed audit.

Implementation must be committed after preregistration and before any formal
EI-BASIN-026 world is instantiated.
