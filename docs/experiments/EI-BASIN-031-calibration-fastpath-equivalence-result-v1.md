# EI-BASIN-031 calibration fast-only wash equivalence result v1

Status: **EQUIVALENCE-PASS**

Design freeze:

`aa03e27 Design EI-BASIN-031 calibration fastpath audit`

Implementation freeze:

`2c41228 Implement EI-BASIN-031 calibration fastpath audit`

## Purpose

EI-BASIN-031 tested whether calibration-fast proposal generation can skip
anisotropy/Q-rank bookkeeping while preserving the exact fast vector observed
by the adaptive weighted k=8 pipeline.

This is an implementation-equivalence audit, not a new scientific estimator.

## Fastpath scope

The fastpath preserves exactly:

- PRNG initialization;
- all 2048 sampled vector indices;
- +1 then -1 update ordering;
- dot-product expression;
- factor expression;
- in-place `f += factor * coords` update ordering.

It skips only calibration-branch work that cannot feed back into `f`:

- fast anisotropy calculation;
- Q basis projection/reorthogonalization;
- Q/rank mutation.

The helper returns only a final fast vector and does not claim full state
equivalence.

## Full spent-population equivalence audit

Population:

- N6: **172 states**
- N8: **216 states**
- N10: **203 states**
- total: **591 states**

Proposal vectors compared:

`591 * 16 = 9456`

Result:

- mismatched proposal vectors: **0**
- fast-matrix mismatches: **0**
- maximum absolute element difference: **0.0**
- exhaustive selected-subset mismatches: **0**
- uniform fast-residual mismatches: **0**
- convex-weight mismatches: **0**
- weighted fast-residual mismatches: **0**

Therefore:

# **EI-BASIN-031 = EQUIVALENCE-PASS**

The calibration fastpath reproduces the historical calibration-fast outputs
bitwise over the complete 591-state spent development population.

## Why the optimization is exact at this API boundary

The EI-008 fast update is:

`f <- f + (delta - (1-DECAY)*(f·coords)) * coords`

The value of the next fast update depends on:

- current `f`;
- current `coords`;
- causal delta;
- DECAY.

It does not read Q, rank, or s.

The skipped bookkeeping mutates Q/rank only.

Calibration proposal generation then observes only the final `f.copy()` and
discards the branch without a subsequent `quiet_tick()`.

Thus Q/rank differences are unobservable at the restricted calibration-fast
API boundary.

## Reporting-only performance benchmark

A fixed 9-state cross-regime benchmark compared complete 16-proposal
calibration generation on the same restored states.

States:

- 3 N6
- 3 N8
- 3 N10
- total proposal vectors: **144**

All outputs were again bitwise equal.

Baseline calibration generation:

- mean: **0.563846 s**
- median: **0.568234 s**

Fastpath calibration generation:

- mean: **0.184006 s**
- median: **0.181640 s**

Speedup:

- mean: **3.0747×**
- median: **3.0928×**
- minimum: **2.6985×**
- maximum: **3.3245×**

The benchmark is descriptive and hardware/load dependent; correctness does not
depend on the measured speedup.

## Relation to EI-BASIN-024 timing

EI-BASIN-024 fresh eligible-state timing showed proposal generation accounted
for approximately **96.4%** of the candidate geometry path on average.

Therefore a ~3× proposal-generation speedup targets the dominant measured
hotspot without changing:

- proposal count;
- proposal seeds;
- proposal fast vectors;
- support selector;
- convex weights;
- boundary budget;
- observational model;
- outcomes.

## Usage rule

Future formal runners may use:

`folunar.calibration_fastpath.calibration_wash_fast_vector`

only for calibration branches where:

1. the caller needs only the final fast vector;
2. the branch is discarded afterward;
3. Q/rank are never observed;
4. no `quiet_tick()` or later stateful operation consumes that branch.

Do not substitute this helper for general EI-008 updates or any wash path whose
full state remains live.

The historical baseline functions remain unchanged for reproducibility.

## Scientific interpretation

EI-BASIN-031 changes no scientific result.

It is a pure implementation optimization with full spent-population bitwise
equivalence evidence.

The supported adaptive weighted k=8 scientific contract remains:

- 16 calibration-fast proposals;
- 8 boundary evaluations;
- exhaustive 8-of-16 support search;
- convex weighting;
- frozen EI-BASIN-016 model.

What changes is only how the calibration fast vectors are computed internally.

## Artifacts

Equivalence audit:

`runs/ei-basin031-calibration-fastpath-equivalence-v1/`

Implementation:

`src/folunar/calibration_fastpath.py`

Audit runner:

`experiments/ei_basin031_calibration_fastpath_equivalence.py`

Timing benchmark:

`experiments/ei_basin031_fastpath_benchmark.py`
