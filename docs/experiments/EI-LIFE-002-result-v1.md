# EI-LIFE-002 — Sparse Return and Recurrence Separation result v1

Status: **NO-GO — 44/45 frozen checks pass; high-coverage owner-gap effect is real but smaller than the preregistered minimum effect size**

Result date: 2026-09-20

Preregistration freeze:

- commit: `da9926c`
- file: `docs/experiments/EI-LIFE-002-sparse-return-recurrence.md`

Implementation freeze:

- commit: `d8253e1`

Raw formal artifacts:

- `runs/ei-life002-confirmatory-v1/`

## Scope

EI-LIFE-002 changes no candidate mechanism.

It keeps the frozen EI-008 20,000-byte intrinsic operator-consolidation state
unchanged and tests two ecological lifetime properties:

1. partial pair-coverage reexperience after long completed-work gaps;
2. heterogeneous recurrence frequency and competence/salience separation.

The formal run uses:

- Track A: 4 blocks x32 = **128 lifetimes**;
- Track B: 4 blocks x32 = **128 lifetimes**.

All formal blocks were complete before the first aggregate was computed.

## Gate verdict

Frozen checks:

**44 / 45 PASS**

Failed check:

`05_high_owner_gap`

Frozen requirement:

> pooled high-coverage owner-gap delta <= -0.035.

Observed:

> **-0.02550**

Therefore EI-LIFE-002 v1 is formally:

**NO-GO.**

The threshold must not be repaired post hoc.

Importantly, the paired-bootstrap 95% interval for the same effect is:

**[-0.04246, -0.01034]**

which is entirely below zero.

Thus the NO-GO means:

> the attention-dominance reduction is smaller than the preregistered minimum
> effect size,

not:

> there is no attention-dominance reduction.

## Track A — partial coverage dose

Coverage replays complete 16-event histories for a subset of matched object
pairs, selected by a truth-free stable-hash order.

Pooled branch-minus-READONLY results across gaps 0 / 4 / 16:

### 25% coverage

- Δmargin: **+0.02075**
- Δowner-gap: **+0.00285**
- Δsame-owner: **-6.25pp**
- quiet-gate activation: **12.50%**

### 50% coverage

- Δmargin: **+0.05581**
- Δowner-gap: **-0.02289**
- Δsame-owner: **-16.93pp**
- quiet-gate activation: **38.80%**

### 75% coverage

- Δmargin: **+0.09249**
- Δowner-gap: **-0.02437**
- Δsame-owner: **-24.74pp**
- quiet-gate activation: **58.59%**

### 100% coverage

- Δmargin: **+0.11822**
- Δowner-gap: **-0.02663**
- Δsame-owner: **-27.34pp**
- quiet-gate activation: **78.39%**

Both competence margin and gate activation are strictly ordered by coverage.

This supports a coverage-dose relationship.

## High-coverage pooled effect

Average of C75 and C100:

### Competence margin

- mean Δmargin: **+0.10535**
- paired-bootstrap 95% CI:
  **[+0.08134, +0.13091]**

Frozen minimum +0.06:

**PASS**

### Same-owner turnover

- mean Δsame-owner: **-26.04pp**
- 95% CI:
  **[-32.16, -20.31]pp**

Frozen maximum -18pp:

**PASS**

### Owner-gap reduction

- mean Δowner-gap: **-0.02550**
- 95% CI:
  **[-0.04246, -0.01034]**

The sign and CI criterion pass, but the frozen minimum magnitude was -0.035.

Observed magnitude is approximately 27% smaller than the preregistered minimum.

This is the sole frozen failure.

## High coverage versus low coverage

High coverage C75/C100 minus low coverage C25/C50:

- competence-margin difference: **+0.06707**
- paired-bootstrap 95% CI:
  **[+0.04786, +0.08829]**

Both preregistered requirements pass.

## Long-gap persistence

High-coverage effects remain directionally present at every frozen gap.

### Gap 0

- Δmargin: **+0.09867**
- Δowner-gap: **-0.02658**

### Gap 4

- Δmargin: **+0.11240**
- Δowner-gap: **-0.02702**

### Gap 16

- Δmargin: **+0.10500**
- Δowner-gap: **-0.02291**

Thus sixteen additional completed-work washes do not erase the observed
competence/attention separation.

No exact gap invariance was preregistered or inferred.

## Track A block robustness

High-coverage Δmargin is positive in all four independent blocks:

- block 0: +0.12428
- block 1: +0.07297
- block 2: +0.11604
- block 3: +0.10813

High-coverage Δowner-gap is negative in all four blocks:

- block 0: -0.00604
- block 1: -0.02551
- block 2: -0.04884
- block 3: -0.02161

The pooled owner-gap effect is therefore not driven by one favorable block,
although its magnitude is smaller than preregistered.

## Track B — mild heterogeneous recurrence

Frozen count multiset:

[4, 3, 3, 2, 2, 1, 1, 0]

Final recurrence-count correlations:

- mean rho(count, margin): **+0.19804**
- mean rho(count, pairwise): **+0.18693**
- mean rho(count, best centered salience): **+0.10731**
- mean rho(count, mean centered salience): **+0.01563**

Highest-count minus zero-count competence margin:

- mean: **+0.17312**
- 95% CI:
  **[+0.12587, +0.21927]**

Highest-count minus zero-count best centered salience:

- mean: **+0.05565**
- 95% CI:
  **[+0.02137, +0.09097]**

Highest-count minus zero-count mean centered salience:

- mean: **+0.01933**
- 95% CI:
  **[-0.00225, +0.04106]**

The best-salience effect is detectably positive, but remains wholly inside the
preregistered [-0.10,+0.10] non-domination band.

Behavior:

- action rate: **100%**
- neutral OPEN precision: **82.03%**
- highest-count pairwise OPEN: **77.15%**
- zero-count pairwise OPEN: **56.05%**

All mild-profile frozen checks pass.

## Track B — heavy heterogeneous recurrence

Frozen count multiset:

[8, 4, 2, 1, 1, 0, 0, 0]

Final correlations:

- mean rho(count, margin): **+0.33001**
- mean rho(count, pairwise): **+0.37111**
- mean rho(count, best centered salience): **+0.02503**
- mean rho(count, mean centered salience): **-0.14002**

Highest-count minus zero-count competence margin:

- mean: **+0.19860**
- 95% CI:
  **[+0.15859, +0.23880]**

Highest-count minus zero-count best centered salience:

- mean: **+0.00888**
- 95% CI:
  **[-0.01760, +0.03481]**

Highest-count minus zero-count mean centered salience:

- mean: **-0.04569**
- 95% CI:
  **[-0.06829, -0.02362]**

Thus very frequent recurrence produces a large competence difference without a
corresponding large positive global-salience hierarchy.

Behavior:

- action rate: **100%**
- neutral OPEN precision: **80.47%**
- recurrence-8 pairwise OPEN: **80.08%**
- recurrence-0 pairwise OPEN: **56.12%**

All heavy-profile frozen checks pass.

## Independent block recurrence replication

Mean rho(count, margin) is positive in every block.

Mild:

- block 0: +0.14283
- block 1: +0.25269
- block 2: +0.17238
- block 3: +0.22428

Heavy:

- block 0: +0.37019
- block 1: +0.37403
- block 2: +0.25664
- block 3: +0.31917

The competence-frequency relationship therefore replicates across all formal
seed populations.

## What the formal evidence supports

Despite the overall NO-GO, 44 frozen checks support several narrow findings:

1. complete pair-coverage produces a monotonic competence-dose relationship;
2. high coverage produces robust same-owner turnover;
3. the competence/attention separation remains directionally present after up
   to 16 completed-work washes;
4. recurrence frequency robustly predicts within-disposition competence;
5. recurrence frequency does not require a comparably large positive global
   salience hierarchy under the preregistered equivalence band.

## What failed

The preregistered high-coverage owner-gap minimum effect was:

-0.035.

Observed:

-0.02550.

The effect is statistically directionally stable but too small for the frozen
minimum magnitude.

Therefore the correct overall verdict remains NO-GO.

## Interpretation boundary

EI-LIFE-002 does not establish:

- subjective memory strength;
- emotional attachment;
- boredom or satiation;
- optimal review scheduling;
- semantic importance;
- human forgetting curves;
- autobiographical memory.

FOUNDATION §38 remains **OPEN / exploratory**.
