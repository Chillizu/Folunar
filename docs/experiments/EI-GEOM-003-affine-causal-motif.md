# EI-GEOM-003 — Affine Causal-Motif Interference preregistration

Status: **FROZEN v1 — affine fast-state geometry audit**

Freeze date: 2026-09-20

EI-GEOM-003 introduces no new candidate mechanism.

It keeps frozen EI-008 unchanged and tests the exact affine structure suggested
by the post-EI-GEOM-002 temporal-factorization diagnostics.

The audit asks a narrow question:

> when object order is fixed and only the signs of a balanced causal motif are
> changed, can the resulting fast-anisotropy differences be explained exactly
> as interference between a transformed pre-existing fast residual and an
> additive motif drive?

No semantic notion of "phase", "completion", "interest", "unfinishedness", or
"closure" is encoded or assumed.

## Fixed candidate identity

Candidate:

- EI-008 intrinsic operator consolidation;
- implementation freeze: `9e8ce7c`;
- serialized state: exactly 20,000 bytes;
- persistent fields only `f/s/Q/rank`;
- retrieval count zero.

No update law, representation, threshold, or readout rule may change.

## Formal lifetime setup

Each formal lifetime is constructed exactly as the frozen cached-equivalent
EI-GEOM-002 lifetime:

- K=8 independently acquired EI-BENCH-001 v2 dispositions;
- complete chapter-1 acquisition for each;
- one 4,096-event completed-work wash after each acquisition;
- one shared EI-008 state.

A probe disposition is chosen without evaluator truth:

1. sort each disposition's eight dormant object handles;
2. join them with `|`;
3. SHA-256 the joined string;
4. choose the lexicographically smallest digest.

Within the probe disposition, select two matched pairs (four objects) using the
same stable pair-handle SHA-256 rule.

The selected objects are used only to define formal causal perturbations.

## Balanced causal motifs

Enumerate all 8-step sign sequences containing exactly:

- four `+1` events;
- four `-1` events.

There are:

**C(8,4) = 70 motifs.**

For each motif `m`, define its complement `-m` by flipping every sign.

The same motif is applied to all four selected objects.

Each 8-step motif is repeated twice, producing:

- 16 events per object;
- 64 total events;
- zero net causal sum per object.

At every local motif step, the four selected objects are processed in a fixed,
truth-free SHA-256 order depending only on:

- local step index;
- object handle.

Therefore object order is identical for `m`, `-m`, and the zero-control
sequence.

No quiet consolidation is called during the perturbation.

## Zero-control transform

For the same object schedule, define a zero-control path:

- same 64 object updates;
- causal delta `0` at every update.

Let its final fast state be:

`f_0`.

This path captures the multiplicative contraction of the initial fast state
under the fixed object schedule.

## Complement states

For motif `m`:

- `f_+` is the fast state after motif `m`;
- `f_-` is the fast state after complement motif `-m`.

Define:

`a = (f_+ + f_-)/2`

`b = (f_+ - f_-)/2`.

The affine hypothesis predicts:

`a = f_0`

`f_+ = f_0 + b`

`f_- = f_0 - b`.

## Anisotropy projection

Let `L` be the frozen EI-008 trace-removal operator:

`L(f) = f - (<f,I>/16) I`.

Define:

`A = L(f_0)`

`B = L(b)`

`F_+ = L(f_+)`

`F_- = L(f_-)`.

Then the squared-anisotropy difference must satisfy:

`||F_+||^2 - ||F_-||^2 = 4 <A,B>`.

The ordinary EI-008 quiet-gate threshold remains:

`||F|| >= 0.80`.

The formal runner records the gate decision that would result for `f_+` and
`f_-` without modifying the candidate state further.

## Primary exact-identity claims

Across every formal lifetime × complement pair:

1. maximum absolute midpoint error
   `max|a-f_0| <= 1e-12`.
2. maximum absolute positive reconstruction error
   `max|f_+-(f_0+b)| <= 1e-12`.
3. maximum absolute negative reconstruction error
   `max|f_--(f_0-b)| <= 1e-12`.
4. maximum absolute anisotropy cross-term error
   `| (||F_+||^2-||F_-||^2) - 4<A,B> | <= 1e-11`.
5. Pearson correlation between the predicted cross term
   `4<A,B>` and observed squared-anisotropy difference is
   `>= 0.999999999999`.
6. analytic gate decisions from `||A+B||` and `||A-B||` match direct
   EI-008 anisotropy-threshold decisions for **100%** of branches.

These are structural claims about the frozen update law.

## Alignment claims

For every motif orientation define cosine alignment:

`c = <A,B> / (||A|| ||B||)`

when both norms are non-zero.

Define observed anisotropy-norm contrast:

`D = ||F_+|| - ||F_-||`.

Frozen population claims:

7. Pearson correlation `corr(c,D) >= +0.85`.
8. mean absolute alignment `mean(|c|) >= 0.75`.
9. Pearson correlation between motif-drive norm `||B||` and
   `|D|` is `>= +0.55`.

These claims test whether the magnitude and sign of motif effects are governed
by interaction with the pre-existing transformed fast residual rather than a
standalone motif label.

## Balanced-motif heuristic report

For each of the 70 motifs, report:

- exponentially weighted signed motif residual

  `E(m) = sum_{k=0..7} delta_k * DECAY^(7-k)`;

- `|E(m)|`;
- alternation count;
- maximum absolute prefix sum;
- mean anisotropy norm across formal lifetimes;
- direct gate rate across formal lifetimes.

Frozen secondary checks:

10. correlation between `|E(m)|` and mean anisotropy norm across the 70 motifs
    is `>= +0.55`.
11. correlation between maximum absolute prefix sum and mean anisotropy norm is
    `>= +0.40`.

These heuristic descriptors are not claimed to be sufficient statistics.

## Block robustness

Four independent blocks are used.

For every block:

12. maximum midpoint error <=1e-12.
13. maximum cross-term error <=1e-11.
14. cross-term / squared-anisotropy Pearson correlation
    >=0.999999999.
15. alignment / anisotropy-contrast Pearson correlation >=0.80.

Across all blocks:

16. all four blocks satisfy checks 12-15.

## Formal population

Four independent blocks.

Each block:

- 16 lifetimes;
- all 70 balanced motifs;
- complement pairing is evaluated for every motif orientation.

Seed roots:

- block 0: `150_001_347 + 1_000*seed_index`
- block 1: `151_001_353 + 1_000*seed_index`
- block 2: `152_001_359 + 1_000*seed_index`
- block 3: `153_001_367 + 1_000*seed_index`

Total:

- 64 formal lifetimes;
- 4,480 motif orientations;
- 4,480 complement comparisons.

## Integrity

17. EI-008 source unchanged from `9e8ce7c`.
18. serialized starting state remains exactly 20,000 bytes.
19. retrieval count remains zero.
20. probe disposition selection never reads OPEN/CLOSED truth.
21. pair selection never reads OPEN/CLOSED truth.
22. object schedule is identical for motif/complement/zero-control.
23. every motif contains exactly four `+1` and four `-1`.
24. every complement is exact sign inversion.
25. every selected object receives 16 perturbation events.
26. every selected object has zero net causal sum over the 16-event
    perturbation.
27. no motif, sign, target, or disposition identifier is written into
    candidate persistent state.
28. cached lifetime construction remains byte-identical to canonical
    construction.
29. capability/safety boundary unchanged.

## Spent exploratory ranges

The following are exploratory only and cannot count toward formal evidence:

- `141_001_191` — factorized recurrence/spacing/completion/overlap screen;
- `142_001_211` — balanced incomplete-history controls;
- `143_001_227` — same-object completion control;
- `144_001_239` — balanced-subset selection-rule audit;
- `145_001_251` — phase/order/closure factorization;
- `146_001_271` — terminal zero-event contraction audit;
- `147_001_293` — non-zero-only phase audit;
- `148_001_307` — 70-motif balanced causal sweep;
- `149_001_331` — affine complement-geometry screen.

## Interpretation boundary

A PASS would support only:

> for fixed object schedules in frozen EI-008 dynamics, balanced causal-motif
> effects on fast anisotropy are exactly affine and complement asymmetry is
> explained by interference between the transformed pre-existing fast residual
> and the additive motif drive.

A PASS would mean temporal/motif effects do not require an explicit phase,
completion, unfinishedness, interest, or boredom variable.

A PASS would not establish:

- subjective unfinishedness;
- subjective temporal phase;
- curiosity or interest;
- boredom or satiation;
- semantic closure;
- real-world cognitive recency effects.

FOUNDATION §38 remains OPEN / exploratory either way.
