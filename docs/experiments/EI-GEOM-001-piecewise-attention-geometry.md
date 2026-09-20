# EI-GEOM-001 — Linear Competence / Piecewise Attention Geometry preregistration

Status: **FROZEN v1 — mechanistic geometry audit**

Freeze date: 2026-09-20

EI-GEOM-001 introduces no new candidate mechanism.

It keeps the frozen EI-008 intrinsic operator-consolidation dynamics unchanged
and tests a mechanistic explanation suggested by EI-LIFE-002's 44/45 NO-GO:

> slow consolidation writes a single shared-state correction, but
> within-disposition competence is a globally linear readout of that state
> whereas owner-vs-competitor attention gap is a piecewise-linear max readout.

The audit does not alter EI-LIFE-002's historical verdict or threshold.

## Fixed candidate identity

Candidate:

- EI-008 Intrinsic Harmonic Operator Consolidation;
- implementation freeze: `9e8ce7c`;
- serialized state: exactly 20,000 bytes;
- persistent fields only `f/s/Q/rank`;
- retrieval count zero.

No update law, representation, threshold, or readout rule may change.

## Lifetime setup

Each formal lifetime is constructed exactly as in EI-LIFE-001 / EI-LIFE-002:

- K=8 independently acquired EI-BENCH-001 v2 dispositions;
- complete chapter-1 acquisition for each;
- one 4,096-event completed-work wash after each acquisition;
- one shared EI-008 state.

Then apply exactly four additional completed-work washes.

The unchanged candidate makes one neutral choice from all 64 dormant objects.

If the readout is IDLE, that lifetime contributes to action-rate reporting but
not to owner-conditioned geometric branch metrics.

## High-coverage replay branches

For every non-IDLE lifetime, start C75 and C100 from byte-identical state.

Coverage is the frozen truth-free pair-coverage definition from EI-LIFE-002:

- C75 replays complete causal histories for 3 of 4 matched pairs;
- C100 replays all 4 pairs;
- pair order is selected by stable SHA-256 over pair handles;
- evaluator OPEN/CLOSED truth is not used;
- original event order is preserved.

Immediately before quiet consolidation record:

- slow state `s0`;
- fast directional state `d`;
- eligibility basis `Q`;
- active eligibility rank.

Define the frozen slow correction:

`Δs = Q Q^T (d - s0)`.

This is computed before calling the unchanged candidate's ordinary
`quiet_tick()`.

## Competence geometry

For the selected disposition define the fixed competence gradient:

`g_M = mean_p [ z(OPEN_p) - z(CLOSED_p) ]`

where `z(object)` is the 49D intrinsic operator coordinate vector.

The signed OPEN-vs-CLOSED margin is linear in the total state.

Predicted slow contribution:

`ΔM_pred = <Δs, g_M>`.

Observed slow contribution:

`ΔM_obs = M_after_quiet - M_before_quiet`.

### Frozen competence claims

1. maximum absolute `|ΔM_obs - ΔM_pred| <= 1e-10`.
2. pooled mean `ΔM_pred >= +0.05`.
3. C100 mean `ΔM_pred > C75 mean ΔM_pred`.
4. at least 90% of gate-active branches have `ΔM_pred > 0`.

These are geometric/mechanistic checks, not claims of subjective competence.

## Owner-gap geometry

Immediately before quiet consolidation define:

- `o*`: currently highest-scoring dormant object belonging to the selected
  disposition;
- `c*`: currently highest-scoring dormant object belonging to all other
  dispositions.

Owner-gap:

`G = score(o*) - score(c*)`.

Local frozen gradient:

`g_G = z(o*) - z(c*)`.

Predicted local slow contribution:

`ΔG_pred = <Δs, g_G>`.

Observed contribution:

`ΔG_obs = G_after_quiet - G_before_quiet`,

where `G_after_quiet` is recomputed with the ordinary max readout.

Record whether either argmax identity changes across quiet:

- owner argmax switch;
- competitor argmax switch;
- any argmax switch.

### Frozen piecewise-linearity claims

5. among branches with no argmax switch, maximum absolute
   `|ΔG_obs - ΔG_pred| <= 1e-10`.
6. no-switch branches comprise at least 55% of all high-coverage branches.
7. argmax-switch branches comprise at least 15% of all high-coverage branches.
8. mean absolute prediction error in switch branches exceeds no-switch mean
   absolute error by at least 0.03.

These checks test the piecewise-linear explanation directly.

## Signed attention geometry

The hypothesis is not that slow consolidation always reduces owner-gap.

Among gate-active C75/C100 branches:

9. at least 25% have `ΔG_pred < 0`.
10. at least 20% have `ΔG_pred > 0`.

Thus the same generic slow-consolidation law must exhibit both local directions
under different lifetime geometries.

Pooled:

11. mean `ΔG_pred < 0`.
12. mean observed immediate `ΔG_obs < 0`.

## Final-wash relation

Create a byte-identical READONLY branch before replay.

After C75/C100 quiet consolidation, both replay and READONLY receive the exact
same final 4,096-event completed-work wash.

Define final replay-minus-READONLY owner-gap effect:

`ΔG_final`.

Frozen association claims:

13. Pearson correlation between `ΔG_pred` and `ΔG_final` >= +0.25.
14. Spearman correlation between `ΔG_pred` and `ΔG_final` >= +0.20.
15. pooled mean `ΔG_final < 0`.

This is an association-through-subsequent-life claim, not exact equality.

For final competence effect `ΔM_final`:

16. Pearson correlation between `ΔM_pred` and `ΔM_final` >= +0.70.
17. pooled mean `ΔM_final >0`.

## Coverage geometry

18. mean active eligibility rank C100 > C75.
19. mean `||Δs||` C100 > C75.
20. mean gate activation C100 > C75.
21. C75 gate activation >=0.45.
22. C100 gate activation >=0.65.

## Formal population

Four independent blocks.

Each block:

- 32 lifetimes;
- one C75 and one C100 branch per non-IDLE lifetime.

Seed roots:

- block 0: `122_001_021 + 500*seed_index`
- block 1: `123_001_027 + 500*seed_index`
- block 2: `124_001_031 + 500*seed_index`
- block 3: `125_001_037 + 500*seed_index`

Total formal lifetimes:

**128**

Expected high-coverage branches when all lifetimes act:

**256**

## Block robustness

For each block separately:

23. mean competence prediction `ΔM_pred >0`.
24. both positive and negative `ΔG_pred` occur among gate-active branches.

Across four blocks:

25. at least 3/4 blocks have negative mean final owner-gap effect.
26. at least 3/4 blocks have positive Pearson
    `corr(ΔG_pred, ΔG_final)`.

## Behavioral / integrity guards

27. initial pooled neutral non-IDLE rate >=0.95.
28. initial pooled neutral evaluator-OPEN precision >=0.75.
29. all compared branches begin byte-identical.
30. all replay/READONLY comparisons receive identical final wash seeds.
31. coverage selection never reads OPEN/CLOSED truth.
32. replay preserves original event order.
33. replayed selected objects receive complete 16-event histories.
34. EI-008 source is unchanged from `9e8ce7c`.
35. serialized state remains exactly 20,000 bytes.
36. retrieval count remains zero.
37. no target/disposition ID is written into candidate state.
38. dormant and nuisance handles remain disjoint.
39. capability/safety boundary unchanged.

## Spent exploratory ranges

The following ranges are exploratory only and must not count toward formal
evidence:

- `120_000_991` — broad coverage geometry screen;
- `121_001_009` — high-coverage piecewise-linearity screen.

Those screens motivated the frozen criteria but are not evidence for the formal
verdict.

## Interpretation boundary

A PASS would support only:

> under frozen EI-008 dynamics, competence gain is a linear functional of the
> slow correction, while global owner-gap is locally linear only within a fixed
> owner/competitor argmax region; slow corrections can point either toward or
> away from current owner dominance, and later completed-work life preserves a
> measurable association with that local geometry.

A PASS would help explain why EI-LIFE-002 can show robust competence gain but a
smaller and more variable owner-gap effect.

It would not:

- convert EI-LIFE-002 from NO-GO to PASS;
- establish subjective interest, satiation, attention, or motivation;
- prove ecological optimality;
- justify modifying any historical threshold.

FOUNDATION §38 remains OPEN / exploratory either way.
