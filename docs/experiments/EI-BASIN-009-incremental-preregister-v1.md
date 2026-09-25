# EI-BASIN-009 incremental q50 validity contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh prospective incremental-validity experiment after
EI-BASIN-008 established naturalistic q50 support.

Prior statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**

Development of the incremental test used only the now-spent EI-BASIN-008
states to verify numerical viability. The reduced baseline was fixed from
mechanism-level considerations before inspecting the spent incremental result.

## Research question

Does canonical q50 add prospective predictive information beyond a simple
pre-future baseline consisting of:

- slow-separation magnitude;
- discovery step;
- owner-divergent discovery-step count;
- block fixed effects?

The primary target is **incremental validity**, not another raw q50 association.

## Frozen naturalistic process

EI-BASIN-009 reuses the EI-BASIN-008 process unchanged except for fresh roots
and fresh discovery/future namespaces.

Each world contains exactly **4** independent discovery branch pairs.

Each pair:

1. begins from byte-identical copies of the standard cached lifetime state;
2. runs at most **16** discovery steps;
3. at each step, each branch receives its own independent untargeted wash;
4. each branch evaluates its exact owner decision;
5. if an owner is selected, that branch receives one corresponding owner
   chapter with quiet=True;
6. no owner or boundary is selected by the experimenter.

A dormant candidate is allowed only after at least one natural owner-decision
divergence has occurred in that pair.

After each decision/chapter step, a candidate requires:

- slow separation > 1e-12;
- exact endpoint-owner agreement under the pair's shared fast midpoint.

Each pair keeps only its earliest candidate.

Each world contributes at most one selected state, chosen by:

1. lowest discovery step;
2. then lowest pair index.

If no candidate exists within the frozen 4-pair x 16-step discovery plan,
exclude with:

    no_natural_dormant_state

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-009-incremental-validity-v1:block:{i}

using:

    base_i = 800000000 + i*10000000 + 100000 + (first64(hash) mod 800000)

Frozen block bases:

- block 0: **800250851**
- block 1: **810805894**
- block 2: **820731622**
- block 3: **830836757**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literal values had no repository matches before preregistration.

## Discovery namespace

Discovery namespace is derived from:

    EI-BASIN-009-incremental-validity-v1:discovery

and frozen as:

    DISCOVERY_NAMESPACE = 2825788589

Discovery seed for root r, pair p=0..3, branch b=0..1, step t=0..15:

    seed = r + DISCOVERY_NAMESPACE + p*100 + b*40 + t

All within-root offsets are <1000.

## Frozen primary predictor

At the selected dormant state compute the frozen canonical observability
geometry from commit:

    0324fa4 Freeze shared-context observability probes

Primary q50 variable:

    Q = finite canonical first-exposure radius q50

Primary eligibility requires:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with:

    insufficient_finite_probe_rays

No alternative observability coordinate may replace q50 after fresh data open.

## Prospective shared-natural future

Each primary state receives exactly **16** independent prospective shared
natural future rollouts.

Each rollout:

1. begins from copies of the selected naturally generated branch states;
2. sets both fast states to the selected dormant shared midpoint;
3. verifies exact baseline owner agreement;
4. runs at most **4** future steps.

Future namespace is derived from:

    EI-BASIN-009-incremental-validity-v1:future

and frozen as:

    FUTURE_NAMESPACE = 2913635368

Future seed for root r, environment e=0..15, step t=0..3:

    seed = r + FUTURE_NAMESPACE + e*20 + t

At each future step:

1. generate one shared wash from the frozen future seed;
2. apply exactly the same wash to both branches;
3. verify the wash itself does not change slow state;
4. evaluate exact owners;
5. if owners differ, mark the rollout re-expressed and stop;
6. if owners agree and are non-None, both branches receive that same selected
   owner chapter with quiet=True;
7. if both are None, no chapter is applied;
8. continue until first divergence or the 4-step limit.

Primary future outcome:

    Y = fraction of 16 rollouts with at least one owner divergence within 4 steps

## Frozen reduced baseline

For every primary state define three baseline covariates measured before the
prospective futures:

1. S = slow separation at dormant-state selection;
2. D = discovery step;
3. H = number of owner-divergent discovery steps before selection.

Transform each of S, D, H by average ranks across the primary population.

Center and scale each ranked column to mean zero and unit population standard
deviation for numerical stability. This scaling does not change the reduced
model column space.

Add:

- intercept;
- block-1 indicator;
- block-2 indicator;
- block-3 indicator.

Block 0 is the reference block.

Thus the reduced design has exactly 7 columns:

    Z = [1, rank(S), rank(D), rank(H), block1, block2, block3]

No other state, geometry, owner, pair, or future variable may enter the primary
baseline.

## Frozen incremental q50 variable

Average-rank Q across the primary population and center/scale that rank column.

Residualize ranked q50 on Z:

    q_resid = residual(rank(Q) ~ Z)

No q50-derived alternative may replace this residualized predictor.

## Primary incremental statistic

Average-rank Y across the primary population and center/scale it.

Fit the reduced model:

    rank(Y) ~ Z

Let:

    y_resid = reduced-model residual

Primary statistic:

    r_incremental = corr(q_resid, y_resid)

This is the frozen block-adjusted partial-Spearman-style incremental
association.

Expected direction:

    r_incremental < 0

## Freedman-Lane permutation test

Use exactly **100000** one-sided permutations with RNG seed:

    3205542601

Procedure:

1. fit reduced rank(Y) ~ Z;
2. keep reduced fitted values and residuals;
3. independently permute the reduced Y residuals **within each block**;
4. reconstruct:
       y_star = fitted_reduced + permuted_residual
5. residualize y_star on the same Z;
6. correlate that residual with the frozen q_resid;
7. count permuted statistics <= observed r_incremental.

One-sided p-value:

    (1 + extreme_count) / (1 + 100000)

## Statistical viability guards

The primary analysis is executable only if:

- reduced design matrix rank = **7**;
- residual q50 norm > **1e-10**;
- residual Y norm > **1e-10**.

If any viability guard fails, verdict is:

    INCONCLUSIVE

No variable substitution or baseline relaxation is allowed.

## Population gate

Primary analysis also requires:

- at least **80** primary-eligible naturally arising dormant states total;
- every block contributes at least **18** primary states.

Otherwise verdict is:

    INCONCLUSIVE

After observing the gate:

- no extra roots;
- no extra branch pairs;
- no extra discovery steps;
- no extra future rollouts;
- no longer future horizon;
- no baseline change;
- no replacement covariates;
- no relaxed exclusions.

## Primary verdict

- **SUPPORT** iff:
  - population and viability gates pass;
  - r_incremental < 0;
  - one-sided Freedman-Lane p <= 0.05.
- **NO-SUPPORT** otherwise if all gates pass.
- **INCONCLUSIVE** if any gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for verdict:

- raw Spearman q50 vs Y;
- raw Spearman slow separation vs Y;
- reduced-model R-squared on ranked Y;
- full-model R-squared after adding ranked q50;
- incremental R-squared;
- q50 residual-variation fraction;
- discovery step;
- owner-divergent discovery-step count;
- slow separation;
- R_ctx when available;
- R_axis;
- finite-ray q10, q25, q75, q90;
- finite-ray fraction;
- fixed-shell exposure fractions where R_ctx is available;
- block-specific occurrence and outcome summaries.

Any secondary p-values are nominal only.

## Development basis

Development source:

    docs/experiments/EI-BASIN-009-incremental-development-v1.md

Development commit:

    a166b07 Develop EI-BASIN-009 incremental validity test

The fixed spent-data development diagnostic produced a full-rank 7-column
reduced design and retained 98.55% of q50 rank variation after residualization.

The spent incremental statistic itself is not confirmatory evidence and was not
used to change the baseline, direction, statistic, gate, or population plan.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from all prior EI-BASIN root families;
- discovery and future seed spaces disjoint from one another and prior spent
  namespaces;
- branch payloads byte-identical at discovery start;
- each selected candidate contains at least one natural owner-divergence in
  its discovery history;
- candidate baseline owners agree at the shared midpoint;
- prospective futures use identical within-rollout washes across branches;
- discovery/future washes do not directly change slow state;
- canonical rank is derived, not hard-coded;
- reduced baseline columns and rank transforms match this contract exactly.

## Interpretation boundary

SUPPORT would mean:

> under a fresh prospective naturalistic process, q50 contributes predictive
> information about later shared-natural behavioral re-expression beyond
> slow-separation magnitude and simple discovery-history covariates.

This would strengthen the interpretation of q50 as an observability coordinate
rather than merely a proxy for latent-difference magnitude or candidate age.

SUPPORT would not establish a universal natural occurrence rate, and would not
establish curiosity, boredom, desire, awareness, consciousness, selfhood, or
any anthropomorphic property.

NO-SUPPORT would mean q50's raw prospective association does not establish
incremental predictive value beyond this frozen baseline.

INCONCLUSIVE would mean the fresh process or statistical design failed a frozen
gate.

EI-BASIN-008 remains closed regardless of EI-BASIN-009 result.
