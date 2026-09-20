# EI-GEOM-004 v2 — Resettable Eligibility-Span Bridge preregistration

Status: **FROZEN v2 — corrected fast-to-slow eligibility bridge audit**

Freeze date: 2026-09-20

EI-GEOM-004 v2 supersedes the withdrawn v1 contract.

v1 was withdrawn before confirmatory execution because:

1. it omitted inherited pre-perturbation eligibility when no threshold clear
   occurred;
2. implementation testing opened a reserved v1 formal seed before
   implementation freeze.

See:

`docs/experiments/EI-GEOM-004-feasibility-audit-v1.md`.

EI-GEOM-004 v2 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and tests the corrected bridge:

`fast trajectory -> threshold-conditioned reset/continuation of Q -> P_Q(d-s)`.

## Fixed candidate identity

Candidate:

- EI-008 intrinsic operator consolidation;
- implementation freeze: `9e8ce7c`;
- serialized state: exactly 20,000 bytes;
- persistent fields only `f/s/Q/rank`;
- retrieval count zero.

No candidate update law, threshold, representation, or readout may change.

## Formal lifetime and perturbation setup

Use the same K=8 cached-equivalent lifetime construction and truth-free probe
selection frozen in EI-GEOM-003.

For each lifetime:

- choose one probe disposition by handle SHA-256 only;
- choose two matched probe pairs by pair-handle SHA-256 only;
- enumerate all 70 balanced 8-step motifs containing four `+1` and four
  `-1`;
- repeat each motif twice over the same four selected objects;
- pair every motif with its exact sign complement;
- use the identical truth-free object schedule from EI-GEOM-003;
- do not call quiet during the 64-event perturbation.

Before perturbation record inherited eligibility:

- `Q0`;
- `rank0`;
- slow state `s0`.

## Threshold trace

After every EI-008 fast update record anisotropy norm.

Whenever:

`anisotropy_norm < ANISOTROPY_THRESHOLD`

the frozen candidate clears eligibility.

Let `t_last` be the final clear event index, or `-1` if no clear occurs.

## Correct resettable reconstruction

### Reset branch

If `t_last >= 0`:

- initialize an empty eligibility basis;
- replay only operator-coordinate writes strictly after `t_last`;
- use the exact EI-008 double-Gram-Schmidt / residual-threshold rule.

### Continuation branch

If `t_last = -1`:

- initialize reconstruction from inherited `Q0/rank0`;
- replay all perturbation operator-coordinate writes;
- use the same frozen Gram-Schmidt rule.

Let reconstructed projector be `P_recon` and actual EI-008 projector be
`P_actual`.

### Exact reconstruction claims

1. actual and reconstructed eligibility ranks match on 100% of branches.
2. maximum `max|P_actual-P_recon| <=1e-12`.
3. maximum slow-correction reconstruction error
   `max|P_actual(d-s0)-P_recon(d-s0)| <=1e-12`.

These claims apply to both reset and continuation branches.

## Selected-span recovery after reset

Construct `P_full`, the operator-span projector of the four selected probe
objects under the frozen Gram-Schmidt rule.

Only branches with at least one threshold clear are classified for recovery.

A reset branch is **recovered** when:

`max|P_recon-P_full| <=1e-10`.

Otherwise it is **truncated**.

This classification is geometric and does not assume rank 4.

## Complement slow-write decomposition

For motif/complement pair define:

- `P_+`, `d_+`, `c_+=P_+(d_+-s0)`;
- `P_-`, `d_-`, `c_-=P_-(d_--s0)`.

Define:

`D = 0.5(P_+ + P_-)(d_+ - d_-)`

`E = 0.5(P_+ - P_-)(d_+ + d_- - 2s0)`.

Then:

`c_+-c_- = D+E`.

Frozen exact claims:

4. maximum decomposition error <=1e-11.
5. among identical-projector pairs, maximum `||E|| <=1e-10`.
6. among identical-projector pairs, maximum
   `||(c_+-c_-)-D|| <=1e-10`.

## Eligibility-change population claims

Define projector distance:

`L_P=||P_+-P_-||_F`.

7. identical-projector pair fraction >=0.25.
8. different-projector pair fraction >=0.35.
9. Pearson `corr(L_P,||E||) >=+0.85`.
10. among different-projector pairs, mean `||E|| >=0.70`.
11. among different-projector pairs, mean `||E|| > mean ||D||`.

## Reset / recovery population guards

12. at least 90% of individual branches experience at least one threshold
    clear during the perturbation.
13. among complement pairs where **both** branches reset, at least 25% have
    both branches recovered.
14. among complement pairs where both branches reset, at least 30% have one or
    both branches truncated.
15. among both-reset + both-recovered pairs, identical-projector rate >=0.99.
16. among both-reset pairs with one or both branches truncated,
    different-projector rate >=0.90.

## Threshold timing report

For reset branches report:

- final clear index;
- suffix length;
- suffix unique-object count;
- eligibility rank;
- clear count;
- whether final clear occurs in the final four object updates.

Frozen guards:

17. mean reset-branch suffix length is between 4 and 16 events.
18. reset-branch final-four-update clear rate is between 0.15 and 0.45.

Continuation branches are reported separately and are not forced into suffix
timing statistics.

## Independent block robustness

Four independent blocks are used.

Per block:

19. max projector reconstruction error <=1e-12.
20. max correction reconstruction error <=1e-12.
21. max complement decomposition error <=1e-11.
22. projector-distance / eligibility-term correlation >=0.80.

Across all blocks:

23. all four blocks satisfy checks 19-22.

## Formal population

Fresh seed roots, disjoint from withdrawn v1:

- block 0: `166_001_461 + 1_000*seed_index`
- block 1: `167_001_467 + 1_000*seed_index`
- block 2: `168_001_471 + 1_000*seed_index`
- block 3: `169_001_479 + 1_000*seed_index`

Each block:

- 16 lifetimes;
- all 70 motifs and exact complements.

Total:

- 64 formal lifetimes;
- 4,480 complement pairs;
- 8,960 branches.

## Integrity

24. EI-008 source unchanged from `9e8ce7c`.
25. starting serialized state remains exactly 20,000 bytes.
26. retrieval count remains zero.
27. probe disposition selection never reads OPEN/CLOSED truth.
28. pair selection never reads OPEN/CLOSED truth.
29. motif/complement object schedules are identical.
30. every motif is balanced four-plus / four-minus.
31. every complement is exact sign inversion.
32. every selected object receives 16 perturbation events with zero net causal
    sum.
33. no motif, threshold index, inherited Q, suffix, target, or disposition
    identity is written into candidate persistent state.
34. cached lifetime construction remains byte-identical to canonical
    construction.
35. capability/safety boundary unchanged.

## Spent ranges

Exploratory / contaminated and forbidden as v2 formal evidence:

- 154M — initial suffix / bridge screen;
- 155M — suffix recovery screen;
- 156M–159M — withdrawn v1 reserved formal range, contaminated by
  implementation testing;
- 164M — corrected resettable-reconstruction exploration.

## Interpretation boundary

A PASS would support only:

> EI-008 eligibility is a resettable operator-span accumulator: it continues
> inherited eligibility while no threshold clear occurs, restarts from empty
> after a clear, and its resulting projector causally gates the geometry of the
> subsequent slow replacement.

A PASS would formally connect the EI-GEOM-003 fast trajectory to the
EI-GEOM-002 slow replacement through threshold-conditioned eligibility.

A PASS would not establish subjective recency, unfinishedness, interest,
curiosity, boredom, satiation, or semantic episode boundaries.

FOUNDATION §38 remains OPEN / exploratory either way.
