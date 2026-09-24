# EI-BASIN-003 boundary-discontinuity probe — spent-root result v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This probe follows the piecewise reaction-chart audit. It tests whether crossing
an exact max-identity cell boundary produces an additional H=8 trajectory
change beyond ordinary local movement.

It does **not** alter the frozen EI-BASIN-003 verdict:

> **38 / 40 NO-GO**

No fresh formal seed namespace was opened and EI-008 was not modified.

## 1. Design

For each of the 114 d-norm-eligible spent formal worlds, the exact first
positive max-identity crossing radius `r` was computed along the locally
limiting branch.

The same branch was then evaluated at four points:

```text
A = 0.85 r
B = 0.95 r
    | first max-identity boundary |
C = 1.05 r
D = 1.15 r
```

The three adjacent intervals are all exactly `0.10 r` wide:

```text
A -> B       old chart
B -> C       crosses the first boundary
C -> D       new chart
```

This controls direction and local step size. All four conditions use identical
post-replay bytes and matched future environments.

Endpoint identity guard:

- A and B must share the old max-identity pair;
- C and D must share the new max-identity pair;
- old and new pairs must differ.

All 114 d-norm-eligible worlds satisfy the guard.

## 2. Integrity

- candidate state bytes: **20,000** throughout;
- retrieval count: **0**;
- point state bytes: **20,000**;
- point retrieval count: **0**;
- limiting boundary group:
  - competing-owner pool: **105 / 114**;
  - selected-owner pool: **9 / 114**.

Boundary radius:

- mean: **0.0379967**;
- median: **0.0304819**.

The four-point probe has mean perturbation/slow ratio **8.33%** and maximum
**33.73%**.

## 3. Primary exploratory contrasts

For each world and environment, define the absolute H=8 change across each
adjacent interval:

```text
D_pre   = |Y(B) - Y(A)|
D_cross = |Y(C) - Y(B)|
D_post  = |Y(D) - Y(C)|
```

Then:

```text
J = D_cross - 0.5 * (D_pre + D_post)
```

A positive `J` would indicate an extra trajectory jump specifically at the
max-identity boundary.

### Capture duration

- pre: **0.04386**
- cross: **0.10307**
- post: **0.11842**
- cross minus side mean: **+0.02193**
- lifetime-bootstrap 95%: **[-0.05702, +0.10307]**

### Selected occupancy

- pre: **0.06360**
- cross: **0.09868**
- post: **0.06579**
- cross minus side mean: **+0.03399**
- lifetime-bootstrap 95%: **[-0.01645, +0.09430]**

### First-owner identity

- pre: **0.02193**
- cross: **0.03947**
- post: **0.03070**
- cross minus side mean: **+0.01316**
- lifetime-bootstrap 95%: **[-0.00658, +0.03509]**

### Next-same

- pre: **0.00439**
- cross: **0.00877**
- post: **0.01316**
- cross minus side mean: **0.00000**
- lifetime-bootstrap 95%: **[-0.01096, +0.01096]**

None of the four exploratory boundary-jump contrasts excludes zero.

## 4. Locality stratification

Because the largest four-point perturbation reaches 33.7% of post-replay slow
norm in a small number of worlds, the result was inspected under post-hoc
locality caps. These are diagnostics only and are not confirmatory subgroups.

| max point perturbation / slow norm | n | capture jump | capture 95% | occupancy jump | occupancy 95% |
| ---: | ---: | ---: | --- | ---: | --- |
| <= 10% | 63 | +0.01587 | [-0.04167, +0.06746] | +0.00397 | [-0.01984, +0.02976] |
| <= 15% | 88 | -0.00568 | [-0.07106, +0.05256] | +0.02557 | [-0.02131, +0.08523] |
| <= 20% | 104 | +0.03365 | [-0.03606, +0.10697] | +0.02764 | [-0.01563, +0.07933] |
| <= 25% | 111 | +0.02027 | [-0.04730, +0.09009] | +0.02252 | [-0.01802, +0.07545] |
| all | 114 | +0.02193 | [-0.05702, +0.10307] | +0.03399 | [-0.01425, +0.09649] |

There is no hidden stable positive discontinuity in the most local subsets.

The same is true when stratifying by which owner pool supplies the limiting
boundary: both groups remain highly uncertain and cross zero.

## 5. Negative-result interpretation

This probe does **not** support:

> crossing a max-identity chart boundary causes an additional discrete H=8
> trajectory jump.

The cell boundary is real and exactly explains the geometry-coverage failure,
but it is not itself established as a dynamical discontinuity.

This changes the mechanistic interpretation in an important way.

The owner-gap score is:

```text
G(s)
=
max_{h in selected owner} <s, z_h>
-
max_{h outside selected owner} <s, z_h>
```

Each max of affine scores is continuous and piecewise affine. Therefore
`G(s)` is also continuous and piecewise affine. Max-identity boundaries are
**kinks where the local gradient changes**, not discontinuities in `G`.

That matches the empirical pattern:

- inside one cell, a fixed local gradient gives an excellent reaction chart;
- crossing a cell invalidates that local linearization;
- but crossing does not necessarily make the future trajectory jump.

## 6. Updated mechanism

The strongest current picture is therefore:

```text
slow state s
-> continuous piecewise-affine global owner gap G(s)
-> local gradient / max-identity chart
-> local equal-gap geometry
-> capture basin
```

The EI-BASIN-003 failure is best read as a **local-linearization coverage
failure**, not evidence that `G` itself becomes discontinuous or useless
outside one chart.

## 7. Next high-information probe

Do not preregister a fresh "boundary discontinuity" experiment from this line.

A better next question is:

> Can states from different max-identity charts be matched on the **actual
> nonlinear/piecewise owner gap G(s)** and still show trajectory equivalence?

That would directly test whether `G` is a useful global reaction coordinate
whose gradient changes across charts, rather than merely a local coordinate
valid only before the first max-identity switch.

Use spent roots first. A future confirmatory contract should only be opened if
cross-chart actual-G matching is feasible without introducing a new hidden
state, scheduler, semantic score, or post-result threshold relaxation.
