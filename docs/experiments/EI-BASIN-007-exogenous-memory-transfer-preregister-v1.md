# EI-BASIN-007 exogenous paired-chapter memory-generation transfer contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh memory-generation transfer experiment after:

- EI-BASIN-005 SUPPORT for cached-wash shared-context outcomes;
- EI-BASIN-006 SUPPORT for direct isotropic shared-fast outcomes.

EI-BASIN-003 remains 38 / 40 NO-GO.
EI-BASIN-004 remains INCONCLUSIVE.

The purpose of EI-BASIN-007 is to keep the validated observability measurement
and isotropic outcome intervention fixed while changing how the latent
slow-state difference itself is created.

Development used only already-spent EI-BASIN-006 roots and inspected generator
yield / canonical-profile eligibility only. No q50-to-isotropic-outcome
association was computed during development.

## Research question

Does the canonical q50 observability coordinate remain predictive of direct
isotropic shared-fast re-expression when the latent slow-state difference is
created by **exogenously assigned different owner chapters from identical base
states**, rather than by a k45 matched pair and induced decision split?

## Frozen inherited components

EI-008 remains frozen at:

    9e8ce7c

The following remain unchanged:

- lifetime construction;
- exact owner decision rule including prominence and IDLE;
- exact chapter mechanism with quiet=True;
- dormant-context selection structure:
  post-chapter shared midpoint first, then a fixed bank of independent
  conditioning washes;
- canonical shared-context observability geometry frozen at:
  0324fa4 Freeze shared-context observability probes
- primary predictor:
  finite canonical first-exposure radius q50;
- primary outcome family:
  64 direct isotropic shared-fast pulses in the derived decision-relevant
  subspace, fixed norm 1.0;
- block-stratified one-sided Spearman analysis.

The following EI-BASIN-005/006 memory-generation components are **not** used:

- k45 initial slow-state pair;
- d-norm gate;
- first chart-boundary construction;
- controlled decision-boundary induction.

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-007-exogenous-memory-transfer-v1:block:{i}

using the first 64 hash bits and:

    base_i = 600000000 + i*10000000 + 100000 + (hash mod 800000)

Frozen block bases:

- block 0: 600818098
- block 1: 610681012
- block 2: 620582967
- block 3: 630897552

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literal values had no repository matches before preregistration.

## Common base state

For every fresh root:

1. build the standard cached lifetime;
2. serialize the exact common lifetime state;
3. restore two byte-identical branch states from that payload.

Before any new chapter:

    f_old == f_new
    s_old == s_new

and therefore:

    ||s_new - s_old|| = 0

No pre-existing latent difference is introduced.

## Exogenous owner-pair assignment

Available owners are the lifetime owner indices 0..owner_count-1.

Owner pair selection is frozen by SHA-256 label:

    EI-BASIN-007-exogenous-memory-transfer-v1:owner-pair

For each root:

1. owner A index =
   first64(SHA256(label + ":" + root + ":a")) mod owner_count;
2. remove owner A from the owner list;
3. owner B index in the remaining list =
   first64(SHA256(label + ":" + root + ":b")) mod (owner_count - 1).

Thus owner A != owner B by construction.

Owner-pair assignment does not inspect:

- current decision;
- slow geometry;
- q50;
- dormant-context availability;
- any isotropic pulse outcome.

## Exogenous memory write

Starting from the two identical branch states:

- branch A receives exactly one owner A chapter;
- branch B receives exactly one owner B chapter;
- quiet=True for both.

No direct slow-state edit is made.

Record post-write slow separation.

If:

    ||s_new - s_old|| <= 1e-12

exclude the world with reason:

    slow_difference_collapsed

No other slow-separation threshold is used.

This owner-specific chapter pair is the **only differential experience/write**
in memory generation.

## Dormant-context conditioning

After the two chapters define:

    f_post_bar = (f_old + f_new) / 2

while holding the two post-chapter slow states fixed.

Candidate order is frozen.

### Candidate -1

Evaluate exact endpoint owners under f_post_bar.

If owners agree, select this context immediately.

### Candidates 0..15

If candidate -1 is not dormant, evaluate 16 independent conditioning washes.
Each starts independently from f_post_bar; conditioning is not cumulative.

Conditioning namespace is derived from label:

    EI-BASIN-007-exogenous-memory-transfer-v1:conditioning

and frozen as:

    CONDITIONING_NAMESPACE = 2443683523

For j = 0..15:

    seed = root + CONDITIONING_NAMESPACE + j

For each candidate:

1. create a context carrier from the common base payload;
2. set carrier fast state exactly to f_post_bar;
3. apply one cached wash using the conditioning seed;
4. verify slow state is unchanged;
5. use the resulting shared fast vector for both fixed slow endpoints;
6. evaluate exact endpoint owners.

Select the lowest j whose owners agree.

If no candidate -1 or 0..15 is dormant, exclude with:

    no_dormant_context

A world contributes at most one selected dormant state.

No isotropic outcome pulse is used during state selection.

## Primary observability predictor

For every selected dormant state compute the frozen canonical observability
profile.

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary eligibility requires:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with:

    insufficient_finite_probe_rays

No alternative observability component may replace q50 after fresh data open.

## Primary outcome: direct isotropic shared-fast pulses

The EI-BASIN-006 transfer outcome family is retained.

Each primary state receives exactly **64** direct isotropic shared-fast pulses.

Pulse namespace is derived from label:

    EI-BASIN-007-exogenous-memory-transfer-v1:pulse

and frozen as:

    PULSE_NAMESPACE = 2518328270

For j = 0..63:

    rng_seed = root + PULSE_NAMESPACE + j

For each pulse:

1. derive the canonical decision-relevant SVD basis using the frozen rule;
2. sample c ~ N(0, I_r) with numpy default_rng(rng_seed);
3. require ||c|| > 0 and normalize c;
4. map direction d = normalized(c) @ basis;
5. verify ||d|| = 1 numerically;
6. use fixed pulse norm exactly 1.0:
       f_pulse = f_dormant + d
7. hold both slow states fixed;
8. apply no wash, chapter, quiet tick, eligibility update, or slow write;
9. evaluate exact endpoint owners;
10. exposure = 1 iff endpoint owners differ.

Primary outcome:

    Y = mean(exposure over 64 pulses)

## Population gate

Run the primary analysis only if both conditions pass:

- at least **64** primary-eligible dormant states total;
- every block contributes at least **12** primary states.

Otherwise the verdict is **INCONCLUSIVE**.

After the gate is observed:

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

Use **100000** one-sided block-stratified permutations with RNG seed:

    2402814496

For each permutation:

- shuffle Y independently within each block;
- keep block membership and all X fixed;
- recompute global Spearman rho.

One-sided p-value:

    (1 + count(rho_perm <= rho_observed)) / (1 + 100000)

Verdict:

- SUPPORT iff rho_observed < 0 and p <= 0.05;
- NO-SUPPORT otherwise;
- INCONCLUSIVE if the population gate fails.

No secondary analysis may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for verdict:

- post-write slow separation;
- owner-pair frequencies;
- dormant-context source;
- conditioning index;
- R_ctx when available;
- R_axis;
- R_axis / R_ctx when available;
- finite-ray q10, q25, q75, q90;
- finite-ray fraction;
- fixed-shell exposure fractions where R_ctx is available;
- isotropic pulse endpoint-owner-pair diversity;
- block-specific outcome summaries.

Secondary p-values, if reported, are nominal only.

## Integrity checks

Before and after fresh generation verify:

- EI-008 diff from 9e8ce7c is empty;
- canonical probe contract unchanged from 0324fa4;
- this preregistration file unchanged from its preregistration commit;
- fresh roots do not overlap any prior EI-BASIN root family;
- conditioning and pulse seed spaces are disjoint from one another and prior
  spent namespaces;
- both branch payloads are byte-identical before exogenous chapters;
- pre-write slow separation is exactly zero within numerical precision;
- owner A != owner B;
- conditioning washes do not modify slow state;
- isotropic outcome pulses modify fast context only;
- pulse direction norm is numerically one;
- canonical rank is derived, never hard-coded;
- serialization/retrieval guards remain valid where applicable.

## Interpretation boundary

SUPPORT would mean:

> in a fresh population whose latent slow-state difference is generated by
> exogenously assigned different owner experiences from identical base states,
> smaller pre-intervention canonical q50 remains associated with higher
> re-expression probability under direct isotropic shared-fast pulses.

That would establish **memory-generation transfer** of the observability
geometry beyond the boundary-induced k45 mechanism used by EI-BASIN-005/006.

It would not estimate the natural frequency of these memories because owner
experiences and dormant context are experimentally controlled.

It would not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

NO-SUPPORT would mean the q50 relationship does not transfer to this exogenous
paired-chapter memory-generation family.

INCONCLUSIVE would mean the frozen generator fails the population gate.

## Relationship to EI-BASIN-006

EI-BASIN-007 is a new fresh-root experiment.

It retains:

- canonical q50 measurement;
- direct isotropic fast-pulse outcome intervention.

It changes:

- the latent-memory generation mechanism.

No EI-BASIN-006 state or outcome is pooled into the primary test.
