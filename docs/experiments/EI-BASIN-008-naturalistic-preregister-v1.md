# EI-BASIN-008 naturalistic prospective observability contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh prospective naturalistic validation after controlled mechanism
and transfer evidence from EI-BASIN-005/006/007.

Prior statuses remain:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**

EI-BASIN-008 does not extend or reopen EI-BASIN-004. It defines a new
naturalistic process, new root family, new seed namespaces, and new stopping
rules.

Development used only already-spent EI-BASIN-007 roots. Discovery-horizon and
future-window choices used occurrence yield and marginal outcome
floor/ceiling only. No q50-to-future-outcome association was computed during
development.

## Research question

When dormant latent-memory states arise from an untargeted natural branch
process — without controlled boundary induction and without exogenous owner
assignment — does the frozen canonical q50 observability coordinate
prospectively predict re-expression under subsequent shared natural context
dynamics?

## Frozen inherited components

EI-008 reuses unchanged:

- standard cached lifetime construction;
- exact owner decision rule including prominence and IDLE;
- ordinary cached wash context update;
- ordinary owner-specific chapter update with quiet=True;
- canonical observability geometry frozen at:
  `0324fa4 Freeze shared-context observability probes`;
- primary predictor:
  finite canonical first-exposure radius q50;
- block-stratified one-sided Spearman analysis.

EI-008 does **not** use:

- k45 matched initial slow pairs;
- d-norm eligibility gate;
- chart-boundary induction;
- controlled first split;
- exogenous owner-pair assignment.

## Fresh root allocation

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-008-naturalistic-prospective-v1:block:{i}

using the first 64 hash bits and:

    base_i = 700000000 + i*10000000 + 100000 + (hash mod 800000)

Frozen block bases:

- block 0: **700115105**
- block 1: **710496078**
- block 2: **720488194**
- block 3: **730572813**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total planned fresh worlds: **128**.

These literal root values had no repository matches before preregistration.

## Naturalistic discovery process

Each world contains exactly **4** independent branch pairs.

For each pair:

1. both branches are restored from the exact same serialized lifetime state;
2. verify branch payloads are byte-identical before discovery;
3. run exactly **16 discovery steps** maximum;
4. at each step, each branch receives its own independent non-targeted wash;
5. verify each wash leaves slow state unchanged;
6. each branch evaluates its exact owner decision;
7. if an owner is selected, that branch receives exactly one corresponding
   owner chapter with quiet=True;
8. no owner, boundary, or experience is chosen by the experimenter.

Discovery seed namespace is derived from:

    EI-BASIN-008-naturalistic-prospective-v1:discovery

and frozen as:

    DISCOVERY_NAMESPACE = 2623391035

Discovery seed for root r, pair p=0..3, branch b=0..1, step t=0..15:

    seed = r + DISCOVERY_NAMESPACE + p*100 + b*40 + t

All within-root discovery offsets are <1000, so neighboring fresh roots do not
share discovery seeds.

## Natural dormant candidate definition

Track whether a branch pair has ever naturally produced different exact owner
decisions.

A checkpoint may become a dormant candidate only **after** at least one such
natural owner divergence has occurred.

After each step's decision/chapter updates:

1. require slow separation > 1e-12;
2. define the observational shared fast midpoint:
       f_bar = (f_old + f_new) / 2
3. hold both slow states fixed;
4. evaluate exact endpoint owners under f_bar;
5. require those owners to agree.

Agreement may include both endpoints being IDLE/None.

No wash, chapter, or slow-state update is applied merely to create this
observational midpoint.

## One state maximum per world

For every pair, keep only its earliest dormant candidate.

Across the four pairs, choose exactly one world-level state:

1. smallest candidate discovery step;
2. tie-break by lowest pair index.

If no candidate exists within 16 discovery steps across all four pairs, exclude
the world with reason:

    no_natural_dormant_state

No extra pairs or discovery steps may be added after fresh data are opened.

## Primary observability predictor

For the selected naturally arising dormant state, compute the already-frozen
canonical shared-context observability profile at the selected shared midpoint.

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary eligibility requires:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with:

    insufficient_finite_probe_rays

No other observability coordinate may replace q50 after fresh data are opened.

## Prospective shared-natural futures

Each primary state receives exactly **16** independent prospective future
rollouts.

Each rollout begins from copies of the selected naturally generated pair:

1. restore the two selected branch states;
2. replace both fast states by the selected dormant shared midpoint;
3. verify exact baseline owner decisions agree;
4. run exactly **4 future steps** maximum.

Future namespace is derived from:

    EI-BASIN-008-naturalistic-prospective-v1:future

and frozen as:

    FUTURE_NAMESPACE = 2712311347

Future seed for root r, environment e=0..15, step t=0..3:

    seed = r + FUTURE_NAMESPACE + e*20 + t

All within-root future offsets are <1000.

At each future step:

1. generate one shared wash vector from the future seed;
2. apply exactly that same wash to both branches;
3. verify the wash itself leaves both slow states unchanged;
4. evaluate exact owner decisions;
5. if owners differ, mark this rollout as re-expressed and stop that rollout;
6. if owners agree and are non-None, both branches receive that same selected
   owner chapter with quiet=True;
7. if both owners are None, no chapter is applied;
8. continue until re-expression or the 4-step limit.

This is a recurrent shared natural future, not a targeted boundary probe and
not a one-shot isotropic intervention.

Primary outcome:

    Y = fraction of the 16 future rollouts with at least one owner divergence
        within 4 steps

## Development basis for frozen horizons

Development on spent EI-BASIN-007 roots compared discovery horizons
8/16/24/32 using occurrence yield only:

- H8: 86 states
- H16: 94 states
- H24: 97 states
- H32: 100 states

H16 was selected because it captured most of the eventual yield while remaining
block-balanced; later horizons gave sharply diminishing returns.

Development then compared prospective future windows 4/8/12 using only the
marginal distribution of 16-rollout re-expression rates.

H4 had the largest number of nondegenerate states:

- H4: 61 / 94 with 0 < Y < 1
- H8: 56 / 94
- H12: 54 / 94

Therefore discovery horizon 16, 16 future rollouts, and future horizon 4 are
frozen before fresh data.

Development source:

    docs/experiments/EI-BASIN-008-naturalistic-development-v1.md

Development commit:

    3be8836 Develop naturalistic dormant-memory validation

## Population gate

Run the primary analysis only if both pass:

- at least **80** primary-eligible naturally arising dormant states total;
- every block contributes at least **18** primary states.

Otherwise verdict is:

    INCONCLUSIVE

After observing the population gate:

- no extra roots;
- no extra branch pairs;
- no extra discovery steps;
- no extra future rollouts;
- no longer future horizon;
- no relaxed exclusions.

## Primary statistical analysis

Primary hypothesis:

    lower q50 -> higher prospective natural re-expression rate Y

Primary statistic:

    state-level Spearman rho(X, Y)

Expected direction:

    rho < 0

Ties use average ranks.

Use **100000** one-sided block-stratified permutations with RNG seed:

    1318291173

For each permutation:

- shuffle Y independently within each block;
- keep block membership and all X values fixed;
- recompute global Spearman rho.

One-sided p-value:

    (1 + count(rho_perm <= rho_observed)) / (1 + 100000)

Verdict:

- **SUPPORT** iff rho_observed < 0 and p <= 0.05;
- **NO-SUPPORT** otherwise;
- **INCONCLUSIVE** if the population gate fails.

No secondary analysis may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for the verdict:

- operational natural dormant-state occurrence rate under the frozen
  4-pair/16-step discovery process;
- discovery step;
- selected pair index;
- number of owner-divergent discovery steps before selection;
- slow separation at selection;
- selected shared owner;
- R_ctx when available;
- R_axis;
- R_axis / R_ctx when available;
- finite-ray q10, q25, q75, q90;
- finite-ray fraction;
- fixed-shell exposure fractions where R_ctx is available;
- future mean first-divergence step among positive rollouts;
- block-specific occurrence and outcome summaries.

Secondary association p-values, if reported, are nominal only.

## Integrity checks

Before and after fresh generation verify:

- EI-008 diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- this preregistration unchanged from its preregistration commit;
- fresh roots do not overlap prior EI-BASIN root families;
- discovery and future seed spaces are disjoint from one another and prior
  spent namespaces;
- branch payloads are byte-identical at the start of every discovery pair;
- each discovery wash changes fast/context state but not slow state directly;
- candidate history contains at least one natural owner divergence;
- candidate shared-midpoint baseline owners agree;
- each prospective future begins from the selected shared midpoint;
- future washes are identical across the two branches within each rollout;
- future wash operations do not directly change slow state;
- canonical rank is derived rather than hard-coded;
- serialization/retrieval guards remain valid where applicable.

## Interpretation boundary

SUPPORT would mean:

> under this fixed naturalistic paired-trajectory process, naturally arising
> dormant latent-memory states with smaller pre-future canonical q50 have a
> higher prospective probability of behavioral re-expression under subsequent
> shared natural context dynamics.

This would be the first held-out support for q50 in states whose differential
experience history, dormant occurrence, and later re-expression are all
generated without targeted boundary induction or exogenous owner assignment.

The operational occurrence rate would apply only to this frozen
4-pair/16-step process. It would not establish a universal natural frequency.

SUPPORT would not establish curiosity, boredom, desire, awareness,
consciousness, selfhood, or any anthropomorphic property.

NO-SUPPORT would mean the controlled observability relation did not validate
prospectively under this naturalistic process.

INCONCLUSIVE would mean the frozen naturalistic generator failed the population
gate.

## Relationship to EI-BASIN-004

EI-BASIN-008 is not a continuation of EI-BASIN-004.

EI-BASIN-004 required a different k45 paired construction and failed its own
frozen population gate.

EI-BASIN-008 uses:

- identical natural branch starting states;
- four independent non-targeted branch pairs;
- fixed 16-step discovery;
- one earliest naturally arising dormant state maximum per world;
- a separate prospective shared-natural future process.

EI-BASIN-004 remains closed and INCONCLUSIVE regardless of EI-BASIN-008 result.
