# EI-BASIN-004 context-observability held-out contract v1

Status: **PREREGISTERED / NOT RUN**

This contract is written after the spent-root EI-BASIN-003 development audit
and before generating any EI-BASIN-004 fresh-root data.

It is a held-out validation contract. The prior EI-BASIN-003 formal result
remains **38 / 40 NO-GO** and is not reopened or rescued by this experiment.

## Research question

For a naturally produced, behaviorally silent but geometrically dormant latent
pair, does the pre-intervention canonical shared-context observability profile
predict how often independent shared wash contexts re-express the latent
difference as different owner decisions?

## Frozen model and mechanism

The EI-008 candidate remains frozen at:

    9e8ce7c

The fresh experiment reuses the already-defined:

- lifetime/replay construction;
- d-norm eligibility gate;
- first chart-boundary construction;
- k=45 cross-chart local-landscape matching;
- 1% slow-norm half-separation;
- exact decision rule;
- H=8 future rollout mechanics.

No EI-008 threshold or learned parameter may be changed.

The canonical probe geometry is frozen by:

    docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md

and was committed before the spent observability audit as:

    0324fa4 Freeze shared-context observability probes

## Fresh root allocation

Fresh block bases are derived deterministically from SHA-256 labels of the form

    EI-BASIN-004-context-observability-v1:block:{i}

using the first 64 hash bits and the rule

    base_i = 300,000,000 + i*10,000,000 + 100,000 + (hash mod 800,000).

The resulting frozen block bases are:

- block 0: **300890904**
- block 1: **310378930**
- block 2: **320366552**
- block 3: **330296683**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

These values were checked against the repository before the run and had no
existing matches.

## Natural future namespace

Natural H=8 trajectories use 16 environments per eligible world.

The namespace was derived before the run from SHA-256 label

    EI-BASIN-004-context-observability-v1:natural

and is frozen as:

    NATURAL_NAMESPACE = 1661754591

Natural future seeds are:

    root + NATURAL_NAMESPACE + environment*100000 + step

with:

- environment = 0..15
- step = 0..8

## Selecting one dormant silent state per world

For every k=45-feasible fresh world:

1. run the 16 natural H=8 future environments;
2. identify the first owner-divergence step in each environment, if any;
3. inspect only later decision steps with another future step remaining;
4. require the actual endpoint owners to have reconverged to the same owner;
5. replace the branch fast states by their shared fast midpoint while holding
   the two slow states fixed;
6. require those shared-midpoint endpoint owners also to be equal.

States satisfying step 6 are **geometrically dormant**. Actual-owner-equal
states failing step 6 are fast-masked and are reported but excluded from the
primary analysis.

A world contributes at most one primary state: choose the lexicographically
earliest eligible (environment, step) pair.

This rule is fixed before fresh outcomes and may not be changed to increase
sample size.

## Observability profile

For each selected dormant state, compute the frozen 96-ray canonical
observability profile.

Primary predictor:

    X = finite canonical first-exposure radius q50

where q50 is the median of the finite ray exposure radii defined by the frozen
probe contract.

A state must have finite-ray fraction >= 0.5 for the primary analysis.
Otherwise it is reported but excluded with reason
"insufficient_finite_probe_rays".

The primary predictor was selected from the spent EI-BASIN-003 development set
because it summarized broad radial compression rather than a single extreme
ray. This selection is explicitly development-informed; EI-BASIN-004 is the
held-out validation.

## Independent shared-wash intervention

Each selected dormant state receives 32 independent shared-context probes.

The probe namespace was derived before the run from SHA-256 label

    EI-BASIN-004-context-observability-v1:probe

and is frozen as:

    PROBE_NAMESPACE = 1641504695

For selected natural environment e and silent step t, probe seed j is:

    root + PROBE_NAMESPACE + e*1000000 + t*10000 + j

with j = 0..31.

For each probe:

1. keep s_old and s_new fixed;
2. set the context carrier fast state to the exact shared midpoint
   f_bar = (f_old + f_new)/2;
3. apply exactly one existing cached wash with the probe seed;
4. use the resulting shared fast vector f_probe for both endpoints;
5. evaluate the exact owner decisions for
   f_probe + s_old and f_probe + s_new;
6. record exposure = 1 iff the endpoint owners differ.

No chapter and no quiet tick are applied during the intervention.

The existing cached wash changes fast state and eligibility bookkeeping but
does not update slow state. Its fast update depends on f and the wash vectors,
not on s, so this intervention is a shared-context manipulation rather than a
new differential memory write.

For each state:

    Y = mean(exposure over 32 probes)

is the held-out re-expression rate.

## Primary analysis

The primary test is a one-sided state-level Spearman association:

    H1: lower q50 -> higher shared-wash re-expression rate Y

equivalently, the expected Spearman correlation between X=q50 and Y is
negative.

Only one state per fresh world enters the primary analysis.

A deterministic permutation test is used:

- statistic: Spearman rho(X, Y);
- alternative: rho < 0;
- permutations: 100,000;
- RNG seed: **3422841946**;
- one-sided p-value:
  (1 + count(rho_perm <= rho_observed)) / (1 + 100000).

Ties use the standard average-rank Spearman definition.

## Population gate

The held-out result is **INCONCLUSIVE** without interpretation if either:

- fewer than **12** primary dormant states are available; or
- fewer than **3 of 4 blocks** contribute at least one primary state.

No additional roots, environments, or probes may be added after seeing this
gate result.

## Primary support rule

If the population gate passes, the held-out primary result is:

- **SUPPORT** iff observed Spearman rho < 0 and one-sided permutation
  p <= 0.05;
- **NO-SUPPORT** otherwise.

No secondary metric may rescue a primary NO-SUPPORT result.

This contract does not define a probability calibration or causal effect size.

## Secondary analyses

The following frozen observability components are descriptive secondary
analyses only:

- R_ctx;
- R_axis;
- R_axis / R_ctx;
- q10, q25, q75, q90;
- finite-ray fraction;
- shell exposure fractions at 1x, 2x, 4x, 8x, 16x R_ctx;
- shell owner-pair diversity;
- fast-masked state frequency.

Their associations with Y are reported with effect sizes and nominal
uncertainty, but they do not alter the primary SUPPORT / NO-SUPPORT outcome.

## Integrity checks

The run must verify:

- EI-008 diff from 9e8ce7c remains empty;
- all k=45 construction residual tolerances remain unchanged;
- no fresh root or probe seed overlaps the spent EI-BASIN-003 namespaces;
- state serialization and retrieval-count guards remain intact where
  applicable;
- exact decision recomputation agrees with stored rollout decisions;
- the canonical decision-relevant rank is derived, not hard-coded;
- the probe contract file is unchanged from commit 0324fa4.

## Interpretation boundary

A SUPPORT result would mean only:

> within this fresh controlled population, a smaller pre-intervention median
> canonical context-exposure radius is associated with a larger probability
> that an independently sampled shared wash context exposes different owners.

It would not establish curiosity, desire, awareness, consciousness, a
self-model, or a general theory of memory observability.

A NO-SUPPORT result would mean the spent-root radial compression pattern did
not validate under this held-out shared-context intervention.

An INCONCLUSIVE result would mean the natural silent-state generator did not
produce enough fresh primary states under the frozen sampling plan.
