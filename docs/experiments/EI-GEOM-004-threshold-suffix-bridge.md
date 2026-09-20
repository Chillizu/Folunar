# EI-GEOM-004 — Threshold-Suffix Eligibility Bridge preregistration

Status: **FROZEN v1 — fast-to-slow eligibility bridge audit**

Freeze date: 2026-09-20

EI-GEOM-004 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and tests the mechanistic bridge between the
formal fast-state affine geometry of EI-GEOM-003 and the slow replacement
geometry of EI-GEOM-002.

The proposed bridge is:

`fast trajectory -> anisotropy threshold clears -> suffix operator span Q -> slow replacement P_Q(d-s)`.

No semantic notion of interest, recency, unfinishedness, completion, or
attention is encoded.

## Fixed candidate identity

Candidate:

- EI-008 intrinsic operator consolidation;
- implementation freeze: `9e8ce7c`;
- serialized state: exactly 20,000 bytes;
- persistent fields only `f/s/Q/rank`;
- retrieval count zero.

No candidate update law, threshold, representation, or readout may change.

## Formal lifetime and perturbation setup

Each formal lifetime uses the same frozen K=8 cached-equivalent construction as
EI-GEOM-002 / EI-GEOM-003.

Probe disposition and two matched probe pairs are selected by the exact
truth-free SHA-256 rules frozen in EI-GEOM-003.

For each lifetime, enumerate all 70 balanced 8-step motifs containing exactly:

- four `+1`;
- four `-1`.

Each motif is repeated twice over the same four selected objects under the same
fixed truth-free object ordering used in EI-GEOM-003.

Every motif is paired with its exact sign complement.

No quiet tick occurs during the 64-event perturbation.

## Threshold-crossing trace

After every fast update, record the frozen EI-008 anisotropy norm.

Whenever:

`anisotropy_norm < ANISOTROPY_THRESHOLD`

EI-008 clears its eligibility basis.

Define `t_last` as the final event index at which this clear condition holds.
If no clear occurs during the perturbation, `t_last=-1`.

Define the eligibility suffix as all operator-coordinate writes strictly after
`t_last`.

## Suffix projector reconstruction

Starting from an empty basis, replay only the eligibility suffix operator
coordinates through the exact frozen EI-008 double-Gram-Schmidt rule:

- same coordinate order;
- same reorthogonalization;
- same residual threshold `1e-8`;
- same maximum manifold rank 49.

Let:

- `Q_actual` be EI-008's final eligibility basis;
- `P_actual=Q_actual Q_actual^T`;
- `Q_suffix` be the reconstructed suffix basis;
- `P_suffix=Q_suffix Q_suffix^T`.

### Exact suffix claims

1. actual and reconstructed eligibility ranks match for 100% of branches.
2. maximum projector error
   `max|P_actual-P_suffix| <=1e-12`.
3. maximum slow-correction reconstruction error
   `max|P_actual(d-s)-P_suffix(d-s)| <=1e-12`.

These claims test whether final eligibility is exactly the span accumulated
since the final sub-threshold clear.

## Full selected-operator span

For each lifetime, construct the deterministic full projector `P_full` from
the four selected object operator coordinates using the same frozen
Gram-Schmidt rule.

A branch is called **suffix-recovered** when:

`max|P_suffix-P_full| <=1e-10`.

This definition is geometric rather than rank-specific and remains valid if
the four selected coordinates are linearly dependent.

Frozen recovery claims:

4. among suffix-recovered branches,
   `max|P_actual-P_full| <=1e-10`.
5. at least 30% of complement pairs have both branches suffix-recovered.
6. at least 30% of complement pairs have one or both branches not
   suffix-recovered.

These population guards ensure that the formal sample contains both recovery
and truncation regimes.

## Slow-write complement decomposition

For motif/complement pair define:

- `P_+`, `d_+`, `c_+=P_+(d_+-s)`;
- `P_-`, `d_-`, `c_-=P_-(d_--s)`.

The pre-perturbation slow state `s` is shared.

Define:

`D = 0.5 (P_+ + P_-) (d_+ - d_-)`

and:

`E = 0.5 (P_+ - P_-) (d_+ + d_- - 2s)`.

Then algebraically:

`c_+ - c_- = D + E`.

Interpretation:

- `D` is the **fast-target term** under the mean projector;
- `E` is the **eligibility-projector term** under the mean residual target.

### Exact bridge claims

7. maximum decomposition error
   `max|(c_+-c_-)-(D+E)| <=1e-11`.
8. for pairs with identical projectors
   `max|P_+-P_-|<=1e-10`, maximum `||E|| <=1e-10`.
9. for identical-projector pairs, maximum
   `||(c_+-c_-)-D|| <=1e-10`.

## Eligibility-change population claims

Define projector distance:

`L_P = ||P_+-P_-||_F`.

10. at least 25% of complement pairs have identical projectors.
11. at least 35% have different projectors.
12. Pearson correlation
    `corr(L_P, ||E||) >= +0.85`.
13. among different-projector pairs, mean `||E|| >=0.70`.
14. among different-projector pairs, mean `||E||` exceeds
    mean `||D||`.

The last criterion tests whether eligibility changes can become at least as
important as fast-target changes in the truncation regime.

## Recovery versus projector identity

For each complement pair classify whether both branches are suffix-recovered.

15. if both branches are suffix-recovered, identical-projector rate >=0.99.
16. among pairs with one or both branches not suffix-recovered,
    different-projector rate >=0.95.

These are population claims, not exact algebraic identities.

## Threshold timing report

Report, without semantic interpretation:

- final clear index distribution;
- suffix length distribution;
- suffix unique-object count;
- eligibility rank distribution;
- number of sub-threshold clears;
- fraction of branches whose final clear occurs during the last four object
  updates.

Secondary frozen guards:

17. mean suffix length is between 4 and 16 events.
18. final-four-update clear rate is between 0.15 and 0.45.

These bounds ensure the formal population occupies the same mixed dynamical
regime rather than collapsing to always-clear or never-clear behavior.

## Independent block robustness

Four independent blocks are used.

Per block:

19. maximum suffix-projector error <=1e-12.
20. maximum slow-correction reconstruction error <=1e-12.
21. maximum complement decomposition error <=1e-11.
22. projector-distance / eligibility-term correlation >=0.80.

Across all blocks:

23. all four blocks satisfy checks 19-22.

## Formal population

Four independent blocks.

Each block:

- 16 lifetimes;
- all 70 balanced motifs and exact complements.

Seed roots:

- block 0: `156_001_409 + 1_000*seed_index`
- block 1: `157_001_417 + 1_000*seed_index`
- block 2: `158_001_421 + 1_000*seed_index`
- block 3: `159_001_429 + 1_000*seed_index`

Total:

- 64 formal lifetimes;
- 4,480 motif/complement pairs;
- 8,960 eligibility branches.

## Integrity

24. EI-008 source unchanged from `9e8ce7c`.
25. starting serialized state remains exactly 20,000 bytes.
26. retrieval count remains zero.
27. probe disposition selection never reads OPEN/CLOSED truth.
28. pair selection never reads OPEN/CLOSED truth.
29. motif/complement object schedules are identical.
30. every motif is balanced four-plus / four-minus.
31. every complement is exact sign inversion.
32. every selected object receives 16 perturbation events.
33. no motif, threshold-crossing index, suffix, target, or disposition identity
    is written into candidate persistent state.
34. cached lifetime construction remains byte-identical to canonical
    construction.
35. capability/safety boundary unchanged.

## Spent exploratory ranges

The following are exploratory only and cannot count toward formal evidence:

- `154_001_379` — exact suffix-projector / slow-decomposition bridge screen;
- `155_001_397` — suffix recovery and truncation-regime screen.

Earlier EI-GEOM-003 exploratory ranges remain spent as documented there.

## Interpretation boundary

A PASS would support only:

> in frozen EI-008 dynamics, the final eligibility projector is exactly the
> operator span accumulated after the final sub-threshold anisotropy clear, and
> motif-dependent slow-write differences decompose into a fast-target term and
> an eligibility-projector term.

A PASS would establish a precise mechanistic bridge from fast causal trajectory
to slow consolidation geometry.

A PASS would not establish:

- subjective salience;
- subjective recency;
- unfinishedness or completion;
- curiosity, boredom, or interest;
- semantic episode boundaries.

FOUNDATION §38 remains OPEN / exploratory either way.
