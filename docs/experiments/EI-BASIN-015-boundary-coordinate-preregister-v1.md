# EI-BASIN-015 boundary-coordinate confirmatory causal contract v1

Status: **PREREGISTERED / NOT RUN**

EI-BASIN-014 is permanently closed as **INCONCLUSIVE**.

EI-BASIN-015 is a new prospective confirmation using the same boundary-coordinate
mechanism as EI-BASIN-014, with only the fresh population accrual plan changed.

Sample size is designed from EI-BASIN-014 eligibility yield only.

No EI-BASIN-014 outcome effect size, discordance count, or blocked p-value is
used to design EI-BASIN-015.

## Research question

Can a calibration-bank owner-boundary coordinate prospectively select
invariant-preserving slow geometries with different future re-expression risk
on a completely seed-disjoint outcome bank?

Expected direction:

    boundary-risk -> higher future re-expression

## Mechanism frozen unchanged from EI-BASIN-014

Retain exactly:

- symmetric +/-15-degree invariant-preserving slow-pair rotation
- frozen canonical decision-basis axis family
- baseline shared-owner preservation
- slow midpoint preservation
- slow-pair separation preservation
- each branch slow norm preservation
- shared fast context unchanged at assignment
- non-s state fields unchanged
- cross-owner pair safety B(S,e)
- 16 calibration contexts
- axis selection by maximum calibration mean R_B
- risk = lower calibration mean B
- safe = higher calibration mean B
- calibration gate R_B >= 0.030
- calibration direction stability >=14/16 contexts
- q50 excluded from selection, labels, eligibility, and verdict
- 16 matched outcome environments
- 4-step outcome horizon
- state-level Delta = rate_risk - rate_safe
- 100000 one-sided state-level sign flips

Only fresh population accrual changes.

## Fresh roots

Frozen block bases:

- block 0: **1400255425**
- block 1: **1410441632**
- block 2: **1420524976**
- block 3: **1430204394**

Each block reserves indices 0..111:

    root = block_base + 1000 * seed_index

Maximum fresh population:

    **112 worlds/block = 448 worlds**

These literals had no repository matches before preregistration.

## Fresh namespaces

Discovery namespace:

    **3261127567**

Calibration namespace:

    **3354359790**

Outcome future namespace:

    **3455846618**

Permutation RNG seed:

    **3468942719**

## Exact seed formulas

Discovery:

    root + 3261127567 + pair*100 + branch*40 + step

with pair 0..3, branch 0..1, step 0..15.

Calibration:

    root + 3354359790 + context_index*20

with context_index 0..15.

Outcome future:

    root + 3455846618 + environment*20 + step

with environment 0..15 and step 0..3.

Pre-preregistration exact audit over the maximum 448-world population found:

- discovery seeds: **57344**
- calibration seeds: **7168**
- outcome seeds: **28672**
- discovery/calibration overlap: **0**
- discovery/outcome overlap: **0**
- calibration/outcome overlap: **0**
- collisions with 25 checked EI-BASIN-004..014/development seed spaces: **0**

## Natural dormant-state discovery

Reuse the established four-pair x sixteen-step natural discovery process.

A candidate requires genuine prior owner-decision divergence, slow separation
>1e-12, and exact owner agreement under the shared fast midpoint.

Each pair keeps its earliest candidate; each world keeps the earliest candidate
across pairs, tie-broken by lowest pair index.

## Calibration coordinate

For baseline owner o and branch state x under calibration context e:

    D_branch =
      (best_score_owner_o - best_score_other_owner)
      / ||z_owner - z_other||

For treated pair S:

    B(S,e) = min(D_old, D_new)

For a symmetric +/-15-degree candidate rotation:

    C_B(e) = B_safe(e) - B_risk(e)

and:

    R_B = mean_e C_B(e)

## Candidate selection

For each frozen canonical axis:

1. construct symmetric invariant-preserving +/-15-degree rotations
2. require both retain the original shared owner
3. require maximum invariant error <=1e-9
4. evaluate both rotations over all 16 calibration contexts
5. label lower-mean-B arm risk
6. label higher-mean-B arm safe
7. compute R_B and positive-context count

Select the axis with largest R_B, tie-broken by lowest axis index.

Eligibility requires:

    R_B >= **0.030**

and:

    positive C_B contexts >= **14 / 16**

No q50 value may be used before this selection and gate are complete.

## Two-stage eligibility-only accrual

### Stage 1

Open exactly seed indices:

    **0..63**

in every block.

Stage-1 population:

    **64 worlds/block = 256 worlds**

Run only:

- discovery
- calibration-axis selection
- calibration eligibility

Do not generate, instantiate, read, cache, summarize, or inspect any outcome
future seed or behavioral outcome.

After Stage 1, evaluate only the formal population gate:

- total eligible states >=48
- each block eligible states >=10

If both pass, freeze Stage 1 as the complete EI-BASIN-015 population.

### Stage 2

If and only if Stage 1 fails the formal population gate, open seed indices:

    **64..111**

in every block.

That adds 48 worlds/block, giving:

    **112 worlds/block = 448 worlds total**

Again run discovery + calibration eligibility only.

After Stage 2, freeze the population regardless of gate result.

No outcome bank may be opened before this final freeze.

## Basis for staged population size

EI-BASIN-014 eligibility counts were:

    9 / 9 / 16 / 15 out of 32 worlds/block

Worst observed block yield:

    **0.28125**

Exact one-sided 90% Clopper-Pearson lower bound from 9/32:

    **0.1774169229**

At 64 worlds/block:

- P(single block >=10) at observed worst yield: **0.993652**
- four-block joint approximation: **0.974849**

At 112 worlds/block under the conservative lower-bound yield:

- P(single block >=10): **0.997190**
- four-block joint approximation: **0.988808**

This calculation uses eligibility only.

## Outcome generation

Only after the accrued population is frozen may outcome generation begin.

For every eligible frozen state, run exactly 16 matched future environments.

For each environment and step:

- risk/safe use identical outcome seed
- within each arm both branches receive the same wash
- wash must not directly change slow state
- re-expression is first owner divergence
- same-owner non-None decisions receive the ordinary owner chapter
- horizon is exactly 4

## Primary causal estimand

For each state:

    rate_risk = fraction of 16 outcomes re-expressing
    rate_safe = fraction of 16 outcomes re-expressing

    Delta_i = rate_risk - rate_safe

Primary statistic:

    mean_Delta = mean_i Delta_i

Expected direction:

    mean_Delta > 0

## Primary inference

Use exactly **100000** one-sided state-level sign-flip permutations.

RNG seed:

    **3468942719**

Corrected p-value:

    (1 + count(mean_perm >= mean_observed)) / (1 + 100000)

## Formal population gate

After final accrual:

- at least **48** eligible states total
- at least **10** eligible states in every block

If the final accrued population fails:

    **INCONCLUSIVE**

and the primary sign-flip test is not run.

## Formal verdict

- SUPPORT iff population gate passes, mean_Delta > 0, and one-sided p <=0.05
- NO-SUPPORT otherwise if population gate passes
- INCONCLUSIVE if population gate fails

No secondary analysis may rescue the formal verdict.

## Secondary descriptive analyses

Report but do not use for verdict:

- final accrual stage used
- natural dormant-state occurrence
- eligibility counts by block
- calibration R_B distribution
- calibration direction stability
- chosen-axis distribution
- risk/safe re-expression rates
- state Delta signs
- matched environment discordance
- first divergence step
- q50 ordering after boundary-based selection
- q_safe - q_risk
- relationship between calibration R_B and outcome Delta

## Prohibited post-hoc changes

After Stage 1 begins, do not:

- change the 64/block Stage-1 size
- change the 112/block maximum
- expand only selected blocks
- add a third stage
- alter R_B >=0.030
- alter 14/16 direction stability
- alter rotation angle
- alter calibration contexts
- consult q50 to rescue eligibility
- change 16x4 outcome design
- use outcome information in the Stage-1/Stage-2 stopping decision

## Interpretation boundary

SUPPORT would mean:

> the owner-boundary calibration coordinate prospectively selects
> invariant-preserving slow geometries with different future re-expression
> risk on an independent fresh confirmation population and disjoint outcome
> bank.

This would strengthen the interpretation of R_B as a useful prospective
reaction-coordinate candidate for this architecture/process.

It would not establish a universal reaction coordinate, make q50 irrelevant,
or imply transfer to unrelated systems.

EI-BASIN-014 remains INCONCLUSIVE regardless of EI-BASIN-015.