# EI-BASIN-006 isotropic shared-fast transfer held-out contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh transfer experiment after EI-BASIN-005 SUPPORT.

EI-BASIN-003 remains 38 / 40 NO-GO.
EI-BASIN-004 remains INCONCLUSIVE.
EI-BASIN-005 remains SUPPORT only for the cached-wash shared-context outcome family.

Development of the new intervention family used only the already-spent
EI-BASIN-005 states and selected pulse scale using marginal floor/ceiling
behavior only. No q50-to-isotropic-outcome association was computed during
development.

## Research question

Does the state-only canonical q50 observability coordinate validated in
EI-BASIN-005 transfer to a genuinely different context intervention family:
direct isotropic shared fast-state pulses in the decision-relevant subspace?

## Frozen inherited mechanism

EI-008 remains frozen at:

    9e8ce7c

The experiment reuses unchanged:

- lifetime/replay construction;
- d-norm gate;
- first chart-boundary construction;
- k=45 broad local-landscape matching;
- 1% slow-norm half-separation;
- exact owner decision rule including prominence and IDLE;
- controlled first-split induction from EI-BASIN-005;
- owner-specific chapter write;
- dormant-context conditioning logic from EI-BASIN-005;
- canonical observability probe geometry frozen at commit 0324fa4.

No matching tolerance, EI-008 threshold, canonical basis definition, or q50
definition may change after preregistration.

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-006-isotropic-transfer-v1:block:{i}

using the first 64 hash bits and:

    base_i = 500000000 + i*10000000 + 100000 + (hash mod 800000)

Frozen block bases:

- block 0: 500355622
- block 1: 510335717
- block 2: 520407801
- block 3: 530228387

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total planned fresh worlds: 128.

These literal values had no repository matches before preregistration.

## Controlled dormant-state generator

State generation is the EI-BASIN-005 controlled generator, but all fresh
conditioning seeds use a new namespace.

### First-split induction

For each k=45-valid world:

1. reconstruct the exact k=45 matched slow-state pair;
2. replace branch fast states by their shared fast midpoint;
3. if exact endpoint owners already differ and both are non-None, use that
   shared context;
4. otherwise use the frozen local context-susceptibility construction to move
   the shared fast context across its nearest validated different-owner
   boundary;
5. require exact endpoint owners to differ and both be non-None.

Exclusion reasons:
- no_induction_boundary
- induction_nonowner_split
- induction_validation_failed

No isotropic outcome pulse participates in induction.

### Owner-specific write

At the induced split context:

1. each branch receives one chapter from its selected owner;
2. quiet=True;
3. retain the resulting slow states;
4. record pre/post slow separation and gain;
5. do not threshold on gain.

If post-write slow separation <= 1e-12, exclude with
slow_difference_collapsed.

### Dormant-context conditioning

Candidate -1 is the post-chapter shared fast midpoint.

If it is not dormant, test 16 independent conditioning washes, each starting
from that same midpoint. Conditioning is not cumulative.

Conditioning namespace is derived from label:

    EI-BASIN-006-isotropic-transfer-v1:conditioning

and frozen as:

    CONDITIONING_NAMESPACE = 2115996128

For j = 0..15:

    seed = root + CONDITIONING_NAMESPACE + j

Select the lowest j whose exact endpoint owners agree.

If no candidate is dormant, exclude with no_dormant_context.

A world contributes at most one dormant state.

## Primary predictor

For the selected dormant state, compute the already-frozen canonical
observability profile.

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary eligibility requires:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with insufficient_finite_probe_rays.

No other predictor may replace q50 after fresh data are opened.

## Transfer outcome family: isotropic shared-fast pulses

Outcome probing does **not** use cached wash.

Each primary state receives exactly 64 independent direct fast-state pulses.

Pulse namespace is derived from label:

    EI-BASIN-006-isotropic-transfer-v1:pulse

and frozen as:

    PULSE_NAMESPACE = 2236095949

For pulse j = 0..63:

    rng_seed = root + PULSE_NAMESPACE + j

For each pulse:

1. compute the canonical decision-relevant SVD basis using the frozen rule;
2. sample one coefficient vector c ~ N(0, I_r) using numpy default_rng(rng_seed);
3. require ||c|| > 0 and normalize c to unit norm;
4. map direction d = normalized(c) @ basis;
5. use fixed pulse norm exactly **1.0**;
6. define shared fast context:
       f_pulse = f_dormant + 1.0 * d
7. keep both slow states fixed;
8. apply no wash, no chapter, no quiet tick, and no eligibility update;
9. evaluate exact endpoint owner decisions;
10. exposure = 1 iff endpoint owners differ.

Primary outcome:

    Y = mean(exposure over 64 isotropic pulses)

This family is distinct from the cached-wash generator used for EI-BASIN-005.

## Development basis for pulse norm

The fixed norm 1.0 was selected before fresh data from the spent EI-BASIN-005
population using only marginal response floor/ceiling behavior across the
prelisted norms 0.25, 0.5, 1.0, 2.0.

No q50 association was inspected during that choice.

The development audit is:

    docs/experiments/EI-BASIN-006-isotropic-pulse-development-v1.md

and its commit is:

    a35b1d7 Develop isotropic context pulse family

## Population gate

Run the primary analysis only if both pass:

- at least 48 primary-eligible dormant states total;
- every block contributes at least 8 primary states.

Otherwise verdict is INCONCLUSIVE.

After observing the gate:
- no extra roots;
- no extra conditioning contexts;
- no extra pulses;
- no relaxed exclusions;
- pulse norm remains 1.0.

## Primary analysis

Hypothesis:

    lower q50 -> higher isotropic-pulse re-expression rate Y

Statistic:

    state-level Spearman rho(X, Y)

Expected direction:

    rho < 0

Ties use average ranks.

Use 100000 one-sided block-stratified permutations with RNG seed:

    662245329

For each permutation:
- shuffle Y independently within each block;
- keep block membership and all X values fixed;
- recompute global Spearman rho.

One-sided p-value:

    (1 + count(rho_perm <= rho_observed)) / (1 + 100000)

Verdict:
- SUPPORT iff rho_observed < 0 and p <= 0.05;
- NO-SUPPORT otherwise;
- INCONCLUSIVE if the population gate fails.

No secondary analysis may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for the verdict:

- R_ctx;
- R_axis;
- R_axis / R_ctx;
- finite-ray q10, q25, q75, q90;
- finite-ray fraction;
- shell exposure fractions and owner-pair diversity at 1x, 2x, 4x, 8x, 16x R_ctx;
- induction radius;
- pre/post slow separation and gain;
- dormant-context source;
- conditioning index;
- per-block pulse-rate summaries;
- distinct endpoint-owner-pair count across the 64 isotropic pulses.

Secondary p-values are optional and nominal only.

## Integrity checks

Before and after fresh generation verify:

- EI-008 diff from 9e8ce7c is empty;
- canonical probe contract is unchanged from 0324fa4;
- this preregistration file is unchanged from its preregistration commit;
- fresh roots do not overlap prior EI-BASIN root families;
- conditioning and pulse seed spaces are disjoint from each other and from
  prior spent namespaces;
- k=45 matching tolerances remain unchanged;
- induced endpoint decisions are recomputed exactly;
- conditioning washes do not change slow state;
- isotropic pulses modify fast context only;
- pulse direction norm is numerically 1 before multiplying by fixed radius;
- canonical rank is derived, never hard-coded;
- serialization/retrieval guards remain valid where applicable.

## Interpretation boundary

SUPPORT would mean:

> in a fresh controlled dormant-memory population, the q50 coordinate learned
> as an observability geometry transfers to a different direct isotropic
> shared-fast intervention family: smaller q50 is associated with higher
> probability of behavioral re-expression under fixed-norm isotropic context
> pulses.

This would strengthen mechanism-level generalization across context
interventions.

It would not establish natural state frequency, because first split and dormant
context remain controlled.

It would not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

NO-SUPPORT would mean the q50 relation validated for cached washes did not
transfer to this direct isotropic pulse family.

INCONCLUSIVE would mean the frozen generator failed the population gate.

## Relationship to EI-BASIN-005

EI-BASIN-006 is a new fresh-root transfer experiment.

It retains the controlled dormant-state generator and q50 predictor, but
changes the outcome intervention family from cached washes to direct isotropic
decision-subspace fast pulses.

No EI-BASIN-005 state or outcome is pooled into the primary test.
