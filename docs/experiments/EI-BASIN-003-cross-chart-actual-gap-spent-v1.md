# EI-BASIN-003 cross-chart actual-G probe — spent-root result v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This probe follows the exact chart-radius audit and the negative
boundary-discontinuity result. It asks a different question:

> If two states lie in different max-identity charts but have the same
> **actual max-defined owner gap G(s)**, do they still have similar H=8 future
> trajectories?

It does **not** alter the frozen EI-BASIN-003 verdict:

> **38 / 40 NO-GO**

No fresh formal namespace was opened. No formal success threshold was defined.
EI-008 was not modified.

## 1. Geometry construction

The actual owner gap is

\[
G(s)
=
\max_{h \in \mathrm{selected}} \langle s,z_h\rangle
-
\max_{h \notin \mathrm{selected}} \langle s,z_h\rangle .
\]

For each of the 114 d-norm-eligible spent formal worlds, the first exact
max-identity boundary from the same deterministic branch family used in the
chart-radius audit was reused.

Let:

- \(b\) be the displacement from the post-replay state to the boundary point;
- \(g_{old}\) be the affine gradient in the old chart;
- \(g_{new}\) be the affine gradient in the adjacent new chart;
- \(q\) be the crossing normal from incumbent to challenger.

A deterministic direction \(u\) is obtained by projecting \(q\) into the
orthogonal complement of both \(b\) and \(g_{old}+g_{new}\).

The sign is chosen so \(\langle q,u\rangle>0\). The two candidate
perturbations are

\[
\Delta s_{old}=b-\lambda u
\]

and

\[
\Delta s_{new}=b+\lambda u.
\]

Because \(\langle b,u\rangle=0\),

\[
\|\Delta s_{old}\|=\|\Delta s_{new}\|.
\]

Because \(\langle g_{old}+g_{new},u\rangle=0\),

\[
G_{old}(s_b-\lambda u)=G_{new}(s_b+\lambda u)
\]

under the two local affine charts.

However, **the affine construction is not accepted by itself**. Every pair is
finally checked using:

- the actual max-defined \(G(s)\);
- the actual selected-owner max identity;
- the actual strongest-other max identity;
- exact perturbation norms;
- only-s state mutation;
- candidate-state byte count;
- retrieval count.

The first attempted half-separation was \(\lambda = 1\%\) of post-replay slow
norm. All feasible worlds passed at that first scale, so the resulting pair
separation is exactly 2% of slow norm.

## 2. Feasibility result

Population:

- total spent worlds: **128**;
- d-norm gated out: **14**;
- d-norm eligible: **114**;
- valid cross-chart equal-actual-G pairs: **114 / 114**.

Limiting crossing group:

- other_owner_pool: **105 / 114**;
- selected_owner: **9 / 114**.

Numerical precision:

- maximum actual equal-G residual: **5.27e-16**;
- maximum perturbation-norm residual: **2.22e-16**.

Integrity:

- only s changes: **114 / 114**;
- candidate state remains **20,000 bytes**;
- retrieval count remains **0**.

Maximum point perturbation / post-replay slow norm:

| locality cap | worlds |
| ---: | ---: |
| <= 10% | 72 |
| <= 15% | 94 |
| <= 20% | 107 |
| <= 25% | 112 |
| all | 114 |

Distribution:

- mean max perturbation / slow norm: **8.47%**;
- median: **7.61%**;
- q90: **16.79%**;
- q95: **21.02%**;
- maximum: **29.35%**.

Therefore cross-chart exact-G, norm-matched construction is not a rare
geometric corner case on these spent roots.

Raw feasibility output:

- runs/ei-basin003-cross-chart-equalgap-feasibility-spent-v1/.

## 3. H=8 matched-trajectory probe

The 114 feasible pairs were then evaluated under the same four matched spent
future environments used by the previous exploratory EI-BASIN-003 line.

Each world/environment compares an old-chart state with a new-chart state
while holding fixed:

- actual initial \(G(s)\) to numerical precision;
- perturbation norm;
- post-replay candidate bytes;
- selected owner;
- future environment / washes.

This produces **456 matched environment pairs**.

### Overall divergence

Capture duration:

- mean absolute difference: **0.34211 / 8**;
- lifetime-bootstrap 95%: **[0.21272, 0.48684]**;
- nonzero difference fraction: **10.53%**.

Selected-owner occupancy:

- mean absolute difference: **0.43860 / 8**;
- lifetime-bootstrap 95%: **[0.29825, 0.59649]**;
- nonzero difference fraction: **19.74%**.

First future owner:

- different in **15.35%** of matched environment pairs.

Next-same:

- different in **3.51%**.

Full H=8 owner sequence:

- mean owner-sequence Hamming fraction: **14.88%**.

Thus equal actual \(G\) and equal perturbation norm do **not** restore the very
tight trajectory equivalence previously observed inside a single stable chart.

## 4. Locality stratification

The result does not disappear when restricting to the most local pairs.

| max perturbation / slow | n | capture abs diff | capture 95% | occupancy abs diff | first-owner diff | owner Hamming |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| <= 10% | 72 | 0.43403 | [0.25000, 0.63542] | 0.50000 | 17.01% | 16.45% |
| <= 15% | 94 | 0.39362 | [0.23936, 0.55851] | 0.46809 | 16.76% | 16.29% |
| <= 20% | 107 | 0.36449 | [0.22664, 0.51869] | 0.43925 | 15.89% | 15.27% |
| <= 25% | 112 | 0.34821 | [0.21869, 0.49554] | 0.44643 | 15.63% | 15.15% |
| all | 114 | 0.34211 | [0.21272, 0.48684] | 0.43860 | 15.35% | 14.88% |

The most local <=10% subgroup is not more equivalent. Therefore the observed
cross-chart divergence is not explained by a few distant pairs.

These locality cuts are post-hoc diagnostics only, not confirmatory subgroups.

## 5. Crossing-group stratification

The two kinds of chart transition are strongly asymmetric in this sample.

### Competing-owner max changes

other_owner_pool, **105 worlds**:

- mean capture abs diff: **0.37143 / 8**;
- capture 95%: **[0.22857, 0.52143]**;
- mean occupancy abs diff: **0.47143 / 8**;
- first-owner diff: **16.67%**;
- next-same diff: **3.81%**;
- owner Hamming: **15.98%**.

### Selected-owner max changes

selected_owner, **9 worlds**:

- mean capture abs diff: **0.00000 / 8**;
- capture 95%: **[0.00000, 0.00000]**;
- mean occupancy abs diff: **0.05556 / 8**;
- first-owner diff: **0.00%**;
- next-same diff: **0.00%**;
- owner Hamming: **2.08%**.

The selected-owner subgroup is only nine worlds and should not be turned into
a positive equivalence claim. The asymmetry is instead a useful mechanistic
lead: most of the global-G insufficiency on these roots appears when the
identity of the strongest competing owner changes.

## 6. Interpretation

The previous boundary probe established no reliable extra discontinuous jump
at the exact max-identity boundary.

This new probe establishes a different negative result:

> **The scalar actual owner gap \(G(s)\), even when matched exactly across
> charts and paired with matched perturbation norm, is not sufficient to make
> H=8 trajectories equivalent.**

Therefore the strongest current interpretation is no longer a globally
sufficient one-dimensional reaction coordinate.

Instead:

    slow state s
    -> continuous piecewise-affine owner gap G(s)
    -> max-identity / gradient chart
    -> additional slow-state geometry
    -> future capture / turnover trajectory

Inside a stable chart, \(G\) remains a very strong local reaction coordinate.
Across charts, the same scalar value can correspond to meaningfully different
future trajectories.

This does **not** prove that max-identity label by itself is the missing causal
variable. The two matched states necessarily differ in tangent slow-state
geometry and in the surrounding score landscape. The safe conclusion is:

> **G alone is globally insufficient; chart identity, local gradient, or other
> slow-state geometry retains predictive information.**

That conclusion is compatible with \(G(s)\) remaining continuous across the
boundary. There is no contradiction between:

- no discrete boundary jump, and
- failure of a one-dimensional global reaction coordinate.

## 7. Relation to the formal EI-BASIN-003 result

Nothing here rescues the formal contract.

The formal result remains:

> **38 / 40 NO-GO**

The failed population-coverage checks remain failed. The current work uses
spent roots only and is a post-result mechanism audit.

It also does not justify opening a fresh global-G-equivalence contract.
The exploratory evidence points against that claim.

## 8. Next high-information question

The next useful spent-root question is to identify **which additional state
information beyond G** accounts for the cross-chart divergence.

A particularly clean follow-up is stronger cross-chart matching:

- keep the two states in different max-identity charts;
- match actual \(G(s)\);
- match perturbation norm;
- additionally match the selected-owner maximum score and strongest-other
  maximum score separately, rather than only their difference;
- then repeat the H=8 comparison.

For the dominant other_owner_pool crossings, the selected max identity is
already unchanged, so this asks whether controlling the common-mode top-score
level removes the divergence caused by changing competitor identity.

If divergence remains after that stronger match, the evidence for
chart/gradient or broader score-landscape information becomes substantially
stronger.

Do this on spent roots before any new preregistration.
