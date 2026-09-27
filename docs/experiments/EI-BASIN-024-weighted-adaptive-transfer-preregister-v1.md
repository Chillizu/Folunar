# EI-BASIN-024 weighted adaptive B8 transfer preregistration v1

Status: **PREREGISTERED / NOT RUN**

No EI-BASIN-024 formal world or outcome has been instantiated before this
preregistration.

## Frozen upstream artifacts

Candidate lineage:

- EI-BASIN-022 adaptive support freeze:
  `7744203 Develop adaptive B8 fast quadrature`
- EI-BASIN-023 weighted rule freeze:
  `d835efc Develop weighted adaptive B8 quadrature`
- EI-BASIN-023 spent sanity:
  `de22f72 Record weighted adaptive B8 spent sanity`
- spent N10 oracle diagnostic:
  `ea0aca2 Diagnose spent N10 B16 oracle power`

The spent sanity and oracle diagnostic may justify opening a fresh test but may
not alter the frozen candidate.

Frozen observational model:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

SHA-256 must remain:

`eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`

## Fresh population

For each of N6, N8 and N10:

    64 worlds/block x 4 blocks = 256 worlds

No staged accrual.
No extra roots.

### N6 roots

Block bases:

- 20100173421
- 20110663907
- 20120381559
- 20130947283

### N8 roots

Block bases:

- 20200271637
- 20210859341
- 20220493721
- 20230117869

### N10 roots

Block bases:

- 20300761291
- 20310349817
- 20320925463
- 20330538109

For every regime:

    root = block_base + 1000 * seed_index

with seed_index 0..63.

## Fresh namespaces

N6:

- discovery: 40101337019
- calibration: 40201889071
- future: 40301445923
- superiority bootstrap: 3024006001
- non-inferiority bootstrap: 3024006002

N8:

- discovery: 41101772031
- calibration: 41201296883
- future: 41301944737
- superiority bootstrap: 3024008001
- non-inferiority bootstrap: 3024008002

N10:

- discovery: 42101158349
- calibration: 42201733103
- future: 42301380657
- superiority bootstrap: 3024010001
- non-inferiority bootstrap: 3024010002

## Seed formulas

Discovery:

    root + discovery_namespace + pair*100 + branch*40 + step

where pair 0..3, branch 0..1, step 0..15.

Calibration:

    root + calibration_namespace + context_index*20

where context_index 0..15.

Outcome:

    root + future_namespace + environment*20 + step

where environment 0..15, step 0..3.

## Pre-preregistration arithmetic seed audit

Audit runner:

`experiments/ei_basin024_seed_audit.py`

It instantiates no world.

Per regime:

- roots: 256
- discovery seeds: 32768
- calibration seeds: 4096
- outcome seeds: 16384
- discovery/calibration overlap: 0
- discovery/outcome overlap: 0
- calibration/outcome overlap: 0

Across N6/N8/N10:

- all root/discovery/calibration/outcome cross-space overlaps: 0.

Fresh generated seed ranges:

- N6: 60201510440 .. 60432456509
- N8: 61302043668 .. 61532125909
- N10: 62401919640 .. 62631982069

The current tracked historical EI-BASIN scripts use root + one namespace +
bounded small offsets. Before this preregistration the largest historical
integer literal in those tracked scripts was 5928849798; twice that plus
1,000,000 is 11858699596, still far below the smallest EI-BASIN-024 generated
seed 60201510440.

Therefore the new formal seed band is numerically separated from all prior
tracked EI-BASIN seed formulas as well as internally disjoint.

## Candidate algorithm — frozen

For each eligible state:

1. generate exactly 16 frozen calibration-fast proposals;
2. enumerate all 12870 eight-context subsets;
3. select the lexicographically first subset minimizing Euclidean distance
   between its unweighted fast mean and the full 16-fast mean;
4. on the selected eight fasts solve nonnegative sum-to-one weights minimizing
   distance between their weighted fast barycenter and the full 16-fast mean;
5. evaluate owner-boundary distance on exactly those eight contexts;
6. set B8w to their convex weighted boundary mean.

Frozen weight solve:

- SLSQP;
- uniform 1/8 initialization;
- bounds [0,1];
- exact equality constraint sum(w)=1;
- ftol = 1e-14;
- maxiter = 300;
- no regularizer;
- no learned correction.

Failure of the deterministic optimizer is an implementation failure for that
state; it must not be silently replaced by a different optimizer or weighting
rule after outcomes are opened.

## Full B16 oracle

The validator separately evaluates all 16 boundary contexts to obtain B16 for
the common formal comparison subset.

B16 may not influence:

- selected subset;
- convex weights;
- B8w value;
- B8w prediction.

## Primary eligibility

A state enters the common primary subset iff:

- natural dormant state exists;
- canonical q50 is finite and >1e-12;
- B8w is finite;
- B16 is finite;
- the weight solver satisfies its frozen constraints.

No outcome property enters eligibility.

## Population gate

Per regime:

- >=128 primary states total;
- >=24 primary states in each of four blocks.

All 256 eligibility rows for a regime must be frozen before that regime's
outcome bank may be opened.

If any regime fails the population gate:

    EI-BASIN-024 = INCONCLUSIVE

No extra roots and no gate relaxation.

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

q50 prediction:

- frozen EI-BASIN-016 q50 model.

B8w prediction:

- frozen EI-BASIN-016 boundary model;
- unchanged baseline features;
- B8w substituted into the boundary coordinate slot.

B16 prediction:

- same frozen boundary model;
- full B16 in the boundary coordinate slot.

No refitting or recalibration.

## Primary A — weighted B8 over q50

Per state:

    D_8Q = logloss(q50) - logloss(B8w)

Inference per regime:

- 100000 paired state-level bootstrap replicates;
- resample within block;
- preserve observed block sizes;
- use the frozen regime-specific superiority seed above.

Pass iff:

- mean D_8Q > 0;
- one-sided 95% lower bootstrap bound > 0.

## Primary B — weighted B8 non-inferior to B16

Per state:

    D_816 = logloss(B8w) - logloss(B16)

Frozen margin:

    delta = 0.01

Inference per regime:

- 100000 paired state-level bootstrap replicates;
- same block-stratified scheme;
- use the frozen regime-specific non-inferiority seed above.

Pass iff:

    one-sided 95% upper bootstrap bound < 0.01

## Verdict

Per regime:

    WEIGHTED-B8-TRANSFER-SUPPORT

iff population gate + primary A + primary B all pass.

If population gate passes but A or B fails:

    WEIGHTED-B8-TRANSFER-NO-SUPPORT

Overall:

- SUPPORT iff N6, N8 and N10 all SUPPORT;
- NO-SUPPORT iff all population gates pass and at least one regime is
  NO-SUPPORT;
- INCONCLUSIVE iff any population gate fails.

No secondary result may rescue the frozen verdict.

## Integrity requirements before opening formal roots

Must pass:

- EI-008 diff against historical freeze is empty;
- EI-BASIN-016 model hash guard;
- EI-BASIN-022/023 algorithmic unit tests;
- tracked deterministic regression suite;
- this preregistration has no diff from its freeze commit;
- arithmetic seed audit.

Implementation must be committed separately after preregistration and before
the first formal world is instantiated.
