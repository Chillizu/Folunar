# EI-BASIN-003 piecewise reaction-chart audit — spent-root result v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This document records post-result mechanism work on the already-spent
EI-BASIN-003 formal roots 240M–243M. It does **not** alter the frozen
EI-BASIN-003 verdict:

> **38 / 40 NO-GO**

The purpose is to explain why the fixed-scale local-equivalence contract failed
its population coverage checks, and to determine whether the scalar owner-gap
coordinate `G` remains useful inside piecewise max-identity cells.

## 1. Frozen boundary

No EI-008 candidate state was modified.

The exploratory audit reuses:

- formal roots 240M–243M;
- orthogonal scale 5;
- held-out basis directions 3..8;
- four matched future environments;
- H=8 for trajectory sweeps;
- the historical d-norm eligibility gate.

No fresh formal seed namespace is opened here.

## 2. Geometry-only chart coverage

On the spent roots, reducing target-gap shift increases same-chart coverage
monotonically:

| target-gap shift | ok worlds | coverage / 128 | coverage after d-norm gate | ALONG cell cross | orth cell cross |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.005 | 106 | 82.81% | 92.98% | 4 | 4 |
| 0.010 | 94 | 73.44% | 82.46% | 6 | 14 |
| 0.015 | 88 | 68.75% | 77.19% | 13 | 13 |
| 0.020 | 75 | 58.59% | 65.79% | 18 | 21 |
| 0.025 | 66 | 51.56% | 57.89% | 22 | 26 |
| 0.030 | 57 | 44.53% | 50.00% | 27 | 30 |

The 14 d-norm-ineligible worlds are unchanged across shifts.

Thus the failed formal 0.030 coverage threshold is not an unexplained random
loss of eligible states. The loss decomposes into exact max-identity cell
crossings along the owner-gap direction and the held-out orthogonal branches.

## 3. Corrected H=8 trajectory sweep

The first exploratory 0.010 / 0.020 trajectory run changed
`folunar.ei_basin003.TARGET_G_SHIFT` but did not synchronize the
reporting-only `folunar.ei_basin003_equalgap.TARGET_G_SHIFT`. This caused
`07_orthogonal_exact` to fail in those old summaries even though the H=8
trajectory outcomes themselves were unchanged.

The corrected exploratory script synchronizes both module-level parameters
before forking workers. Corrected reruns at 0.010 and 0.020 reproduce the same
trajectory values and now pass the full 40-check shape-only diagnostic gate.

The comparable trajectory points are:

| shift | eligible | coverage | mean matched +/- capture abs diff / 8 | lifetime bootstrap 95% |
| ---: | ---: | ---: | ---: | --- |
| 0.005 | 106 | 82.81% | 0.014151 | [0.003538, 0.029088] |
| 0.010 | 94 | 73.44% | 0.017730 | [0.003103, 0.039450] |
| 0.015 | 88 | 68.75% | 0.053504 | [0.019401, 0.101326] |
| 0.020 | 75 | 58.59% | 0.035556 | [0.015556, 0.060556] |
| 0.030 | 57 | 44.53% | 0.049710 | [0.011700, 0.100880] |

Important: **within-chart trajectory difference is small at every tested
radius, but it is not strictly monotonic in radius.** In particular, 0.015 is
looser than 0.020. Therefore the spent evidence supports a local-chart
interpretation, not a simple one-dimensional law saying "smaller radius always
means tighter trajectory equivalence."

## 4. Exact affine chart-radius audit

For a fixed slow-state direction `p` and object coordinate `z_h`, the score
is affine in perturbation size:

```text
score_h(t) = <s + t p, z_h>
           = score_h(0) + t <p, z_h>
```

The first positive pairwise crossing therefore gives an exact boundary for the
current max identity. The exploratory chart-radius audit computes the minimum
positive crossing over the ALONG branch and every held-out orthogonal +/- branch.

Results on the 114 d-norm-eligible spent worlds:

- finite chart radius: **114 / 114**;
- mean chart radius: **0.0379967**;
- q05: **0.0023554**;
- q10: **0.0061162**;
- q25: **0.0164521**;
- median: **0.0304819**;
- q75: **0.0557415**;
- q90: **0.0735369**;
- q95: **0.0849801**.

The limiting crossing is usually in the competing-owner pool:

- `other_owner_pool`: **105 / 114**;
- `selected_owner`: **9 / 114**.

Most importantly, the analytic radius predicts the observed geometry-sweep
reason exactly:

> **768 / 768 world x shift classifications correct; accuracy = 1.000; zero
> mismatch examples.**

This covers six shifts x 128 worlds and exactly reproduces
`ok / along_cell_cross / orth_cell_cross / d_norm_gate`.

## 5. Mechanistic interpretation

The current strongest spent-root mechanism is:

```text
slow state
-> current max-identity cell
-> local owner-gap coordinate G
-> local capture geometry
-> cell boundary crossing
-> a different local chart
```

The formal EI-BASIN-003 38/40 NO-GO remains binding because its fixed 0.030
chart did not satisfy the preregistered population coverage requirements.

However, the post-result audit now explains that coverage failure without
adding a hidden scheduler, semantic interest state, retrieval mechanism, or
new persistent candidate state.

The evidence supports:

> `G` is a strong local reaction coordinate **conditional on max-identity
> chart membership**.

It does **not** support:

- global sufficiency of one scalar `G`;
- prospective replay value;
- semantic interest;
- curiosity, desire, awareness, or subjective salience.

## 6. Next falsifiable question

Do **not** open a new formal namespace merely to repeat the fixed-radius claim
with a smaller threshold.

A higher-information next contract would test a different claim:

> If perturbations are chosen *inside the exact local max-identity chart*, does
> `G` remain trajectory-equivalent across a fresh population, and do
> deliberately boundary-crossing controls produce materially more divergence?

That design can distinguish "small perturbations happen to be harmless" from
"max-identity chart membership is the relevant local coordinate condition."

Before preregistration, use only spent roots to choose non-degenerate
within-chart perturbation fractions and a boundary-crossing control that keeps
norms comparable enough for a fair causal test.
