# EI-BASIN-031 calibration fast-only wash equivalence result v1

Status: **EQUIVALENCE-PASS**

Design freeze:

`aa03e27 Design EI-BASIN-031 calibration fastpath audit`

Implementation freeze:

`2c41228 Implement EI-BASIN-031 calibration fastpath audit`

## Purpose

EI-BASIN-031 tested an implementation-only optimization for calibration-fast
proposal generation.

The historical cached wash performs the EI-008 fast-vector update and then
maintains anisotropy/Q-rank bookkeeping after every update. On the calibration
proposal path, only the final fast vector is observed; the branch is then
discarded without calling `quiet_tick()`.

The fast path therefore preserves the exact +1/-1 floating-point update order
for `f` while omitting Q/rank bookkeeping that cannot feed back into later
`f` updates on this restricted path.

The helper intentionally returns only a fast vector and does not claim full
EI-008 state equivalence.

## Full spent-population audit

Population:

- N6: **172** states
- N8: **216** states
- N10: **203** states
- total: **591** states

Each state compares all 16 historical calibration proposals.

Total vector comparisons:

`591 × 16 = 9456`

Observed:

- proposal-vector mismatches: **0 / 9456**
- maximum absolute element difference: **0.0**
- 16×49 calibration-matrix mismatches: **0 / 591**
- adaptive k8 subset mismatches: **0 / 591**
- unweighted selector residual mismatches: **0 / 591**
- convex-weight mismatches: **0 / 591**
- weighted residual mismatches: **0 / 591**

Therefore:

# **EI-BASIN-031 = EQUIVALENCE-PASS**

The calibration fast-only helper is bitwise equivalent to the historical
calibration path at the only observable boundary used by the adaptive
quadrature mechanism.

## Scope restriction

This result permits the fast-only helper only where:

- a calibration branch is created;
- the wash is applied;
- only the final `f` vector is consumed;
- Q/rank are discarded;
- no `quiet_tick()` or other state consumer observes that branch afterward.

It does **not** establish equivalence for:

- general EI-008 updates;
- chapter processing;
- any wash state later passed to `quiet_tick()`;
- any code that reads Q or rank;
- slow-state semantics.

The frozen scientific candidate `src/folunar/ei008.py` was not modified.

## Performance motivation

A pre-audit cross-regime timing probe on 9 real spent states observed:

- baseline median 16-proposal calibration time: **0.351 s**
- fast-only median: **0.117 s**
- median speedup: approximately **3.00×**
- all 9×16 proposal vectors bitwise equal

The exact speedup is hardware/runtime dependent and is not part of the
equivalence gate.

Historical EI-BASIN-024 timing metadata over 567 eligible fresh states showed
that within the candidate geometry path:

- proposal generation used approximately **96.4%** of mean time;
- support selection + convex weighting used approximately **3.2%**;
- eight candidate boundary evaluations used approximately **0.4%**.

Thus this optimization attacks the dominant geometry-path implementation cost
without changing proposal count, selector, boundary budget, seed schedule, or
model.

## Scientific interpretation

EI-BASIN-031 introduces no new scientific estimator.

It changes neither:

- the 16 proposal contexts;
- the full-16 fast target;
- the selected adaptive k8 support;
- the convex weights;
- the 8 boundary evaluations;
- B8w;
- the observational model;
- any future outcome.

For future formal runners, the helper may be used as a verified implementation
optimization if the restricted API boundary is preserved.

Raw audit artifacts:

`runs/ei-basin031-calibration-fastpath-equivalence-v1/`
