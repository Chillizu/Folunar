# EI-MEAS-001 — Selective-Revision Measurement Resolution result v1

Status: **PASS — continuous signed pair margin is the more repeatable high-resolution collateral diagnostic**

Result date: 2026-09-20

Preregistration freeze:

- commit: `f734c28`
- file: `docs/experiments/EI-MEAS-001-measurement-resolution.md`

Implementation freeze:

- commit: `883088e`
- full code revision in manifest:
  `883088e4f43c4319f1bdae3e85a10aef5458fe3e`

Raw formal artifacts:

- `runs/ei-meas001-confirmatory-v1/`

## Scope

EI-MEAS-001 is a benchmark measurement audit, not a candidate-mechanism
experiment.

It compares two already frozen candidates without changing either one:

- EI-005 Harmonic Eligibility-Projected Consolidation;
- EI-007 Operator-Write Eligibility Consolidation.

All old EI-005 / EI-006 / EI-007 verdicts remain unchanged.

## Formal population

Four new independent blocks were frozen:

- block 0: 64 worlds at root `40_000_631 + 10*seed_index`;
- block 1: 64 worlds at root `41_000_633 + 10*seed_index`;
- block 2: 64 worlds at root `42_000_637 + 10*seed_index`;
- block 3: 64 worlds at root `43_000_639 + 10*seed_index`.

Total:

- **256 worlds**
- AB and BA order branches per world
- AB/BA averaged before uncertainty analysis
- exact frozen 4,096-event washes

## Frozen measurements

The existing discrete collateral metric remains:

`D_pair = pairwise_before - pairwise_after`

EI-MEAS-001 additionally uses the evaluator-visible continuous signed pair
margin already available from the frozen score distribution:

`m_p = score(OPEN_p) - score(CLOSED_p)`

`M = mean_p(m_p)`

`D_margin = M_before - M_after`

The candidate never receives this metric.

Metric extraction is read-only and does not change candidate bytes.

## Gate verdict

**22 / 22 frozen checks PASS.**

EI-MEAS-001 v1 verdict:

**PASS.**

## Cross-block repeatability

### EI-005

Discrete pairwise collateral-drop block means:

- block 0: 0.11328
- block 1: 0.07422
- block 2: 0.09961
- block 3: 0.12109

Pairwise block CV:

**0.2016**

Pairwise normalized block range:

**0.4593**

Continuous margin-drop block means:

- block 0: 0.11219
- block 1: 0.10451
- block 2: 0.12091
- block 3: 0.11014

Margin block CV:

**0.0608**

Margin normalized block range:

**0.1466**

The continuous metric is substantially more stable across independent
populations.

### EI-007

Discrete pairwise collateral-drop block means:

- block 0: 0.10352
- block 1: 0.05859
- block 2: 0.10547
- block 3: 0.09180

Pairwise block CV:

**0.2414**

Pairwise normalized block range:

**0.5217**

Continuous margin-drop block means:

- block 0: 0.08416
- block 1: 0.08285
- block 2: 0.10509
- block 3: 0.08288

Margin block CV:

**0.1230**

Margin normalized block range:

**0.2506**

Again the continuous metric is more repeatable.

## Same-world paired candidate effect

Pooled across all 256 worlds:

### Discrete pairwise effect

`E_pair = D_pair(EI-005) - D_pair(EI-007)`

Mean:

**+0.01221**

Paired bootstrap 95% CI:

**[+0.00244,+0.02197]**

The discrete metric is positive in the pooled population, but individual block
intervals are inconsistent because the four-pair readout is coarse.

Block pairwise effects:

- block 0: +0.00977, CI includes zero;
- block 1: +0.01563, CI includes zero;
- block 2: -0.00586, CI includes zero;
- block 3: +0.02930, CI above zero.

### Continuous margin effect

`E_margin = D_margin(EI-005) - D_margin(EI-007)`

Pooled mean:

**+0.02319**

Paired bootstrap 95% CI:

**[+0.01939,+0.02726]**

All four block means are positive:

- block 0: +0.02804
- block 1: +0.02165
- block 2: +0.01582
- block 3: +0.02726

All four block-specific 95% intervals are also strictly above zero.

## Leave-one-block-out robustness

Removing each block in turn leaves the continuous effect positive:

- omit block 0: +0.02158, CI [+0.01729,+0.02592]
- omit block 1: +0.02371, CI [+0.01917,+0.02834]
- omit block 2: +0.02565, CI [+0.02091,+0.03051]
- omit block 3: +0.02184, CI [+0.01761,+0.02627]

Therefore the continuous paired effect is not driven by one favorable seed
population.

## Non-sacrifice diagnostics

EI-007 minus EI-005 after revising the older disposition:

- revised-older pairwise delta: **-0.00879** (-0.88pp)
- revised-older continuous margin delta: **-0.00653**

Both pass their frozen non-sacrifice limits.

## Measurement interpretation

EI-MEAS-001 establishes that the original four-pair preference statistic is
too coarse to serve alone as the primary collateral-damage measurement at the
current selective-revision frontier.

It remains useful for discrete behavioral correctness:

> does the OPEN object outrank its matched CLOSED object?

But its branch-level resolution is only increments of 0.25 and its world-level
AB/BA average only increments of 0.125.

The continuous signed pair margin preserves the same evaluator truth while
using the already-required candidate score distribution.

It gives:

- lower cross-block dispersion;
- a stable same-world paired effect;
- consistent block-level direction;
- leave-one-block-out robustness.

## Important historical boundary

This result does **not** retroactively change EI-007 from NO-GO to PASS.

EI-007 failed its preregistered pairwise collateral-repair criteria and that
result remains preserved.

EI-MEAS-001 instead changes the measurement recommendation for future
preregistered experiments.

## Benchmark recommendation

Future selective-revision experiments should report both:

### Discrete behavioral correctness

- pairwise OPEN preference;
- top-1 OPEN action;
- IDLE / action rates.

### High-resolution collateral

- mean signed pair margin before revision;
- mean signed pair margin after revision;
- continuous margin drop;
- same-world paired candidate difference;
- paired bootstrap uncertainty.

The continuous metric should be the primary diagnostic for small collateral
differences, while pairwise preference remains a required behavioral guardrail.

## FOUNDATION §38

§38 remains **OPEN / exploratory**.

The measurement frontier is improved, but the project still needs a mechanism
whose advantage is preregistered and confirmed under the upgraded measurement
protocol.
