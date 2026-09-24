# EI-BASIN-005 controlled context-observability held-out contract v1

Status: **PREREGISTERED / NOT RUN**

This is a new held-out experiment. EI-BASIN-004 v1 remains closed and INCONCLUSIVE. Its eight primary states are spent and are not pooled here. No EI-BASIN-004 q50-to-outcome association was computed or used in this redesign. EI-BASIN-003 remains 38 / 40 NO-GO.

## Research question

Among controlled dormant latent-memory states produced by the frozen k=45 mechanism, does a smaller pre-intervention canonical finite-ray q50 predict a larger probability that an independent shared wash context re-expresses the latent slow-state difference as different endpoint owners?

## Frozen inherited mechanism

EI-008 remains frozen at 9e8ce7c.

The experiment reuses unchanged:

- lifetime and replay construction;
- d-norm gate;
- first chart-boundary construction;
- k=45 broad local-landscape matching;
- 1% slow-norm half-separation;
- exact owner decision rule including prominence and IDLE;
- the state-only local context-susceptibility construction;
- the canonical shared-context probe contract frozen at commit 0324fa4.

No matching tolerance, EI-008 threshold, or canonical probe direction may change after this preregistration.

## Fresh roots

Block bases are deterministically derived from SHA-256 labels EI-BASIN-005-controlled-observability-v1:block:{i} using the first 64 hash bits and:

    base_i = 400000000 + i*10000000 + 100000 + (hash mod 800000)

Frozen block bases:

- block 0: 400297733
- block 1: 410124045
- block 2: 420116796
- block 3: 430720382

Each block has 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: 128.

These literals had no repository matches before preregistration.

## Controlled first-split induction

For each k=45-valid world:

1. reconstruct the exact k=45 matched slow-state pair;
2. set both branch fast states to their exact shared fast midpoint;
3. evaluate exact endpoint owner decisions;
4. if owners already differ and both are non-None, use that context;
5. otherwise compute the frozen local context-susceptibility construction and use its nearest validated shared-fast boundary-crossing shift;
6. require exact endpoint owners at the induced context to differ and both be non-None.

If no finite validated induction boundary exists, exclude with reason no_induction_boundary.

If either induced endpoint is IDLE or None, exclude with reason induction_nonowner_split.

No outcome probe participates in induction.

## Owner-specific slow write

At the induced split context:

1. each branch receives exactly one chapter from its own selected owner;
2. quiet=True is used exactly as in the existing mechanism;
3. retain the resulting slow states;
4. record pre/post slow-separation norm and gain;
5. do not threshold on gain.

If post-write slow separation is <= 1e-12, exclude with reason slow_difference_collapsed.

This is the only differential experience/write step in state generation.

## Dormant-context conditioning

After the two owner-specific chapters, define:

    f_post_bar = (f_old + f_new) / 2

with the two post-chapter slow states held fixed.

Candidate contexts are tested in frozen order.

Candidate -1:
- evaluate exact endpoint owners under f_post_bar;
- if owners agree, select it immediately.

Candidates 0..15:
- used only if candidate -1 is not dormant;
- each candidate starts independently from f_post_bar;
- conditioning is not cumulative.

Conditioning namespace is derived from SHA-256 label EI-BASIN-005-controlled-observability-v1:conditioning and frozen as:

    CONDITIONING_NAMESPACE = 1915253483

For j = 0..15:

    seed = root + CONDITIONING_NAMESPACE + j

For each candidate:
1. initialize a context carrier fast state to f_post_bar;
2. apply exactly one cached wash with the seed;
3. verify slow state is unchanged;
4. use the resulting shared fast vector for both fixed slow endpoints;
5. evaluate exact endpoint owners.

Select the lowest j whose owners agree.

If none of candidate -1 or 0..15 is dormant, exclude with reason no_dormant_context.

A world contributes at most one selected dormant state. No outcome probe is used during state selection.

## Primary predictor

For each selected dormant state, compute the already-frozen canonical shared-context observability profile.

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary eligibility requires:
- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with reason insufficient_finite_probe_rays.

No other observability component may replace q50 after fresh data are opened.

## Independent outcome probes

Each primary state receives exactly 32 independent shared-wash probes.

Probe namespace is derived from SHA-256 label EI-BASIN-005-controlled-observability-v1:probe and frozen as:

    PROBE_NAMESPACE = 2017076622

For j = 0..31:

    seed = root + PROBE_NAMESPACE + j

Each probe starts independently from the selected dormant fast context:

1. keep the two selected slow states fixed;
2. initialize a context carrier fast state to the selected dormant fast vector;
3. apply exactly one cached wash with the probe seed;
4. verify no slow-state change;
5. use the resulting shared fast vector for both endpoints;
6. evaluate exact endpoint owners;
7. exposure = 1 iff endpoint owners differ.

No chapter and no quiet tick are applied during outcome probing.

Primary outcome:

    Y = mean(exposure over 32 probes)

## Population gate

Run the primary analysis only if both pass:

- at least 48 primary-eligible dormant states total;
- every one of the four blocks contributes at least 8 primary states.

Otherwise verdict is INCONCLUSIVE.

After observing the gate:
- no extra roots;
- no extra conditioning contexts;
- no extra probes;
- no relaxed exclusions.

The 48-state floor is frozen before fresh data and is intentionally much stricter than the failed 12-state EI-BASIN-004 gate.

## Primary analysis

Hypothesis:

    lower q50 -> higher independent shared-wash re-expression rate Y

Statistic:

    state-level Spearman rho(X, Y)

Expected direction:

    rho < 0

Ties use average ranks.

Use 100000 one-sided permutations with RNG seed:

    2584564008

Permutation is block-stratified:
- shuffle Y independently within each block;
- keep block membership and all X fixed;
- recompute global Spearman rho.

One-sided p-value:

    (1 + count(rho_perm <= rho_observed)) / (1 + 100000)

Verdict:
- SUPPORT iff rho_observed < 0 and p <= 0.05;
- NO-SUPPORT otherwise;
- INCONCLUSIVE if the population gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for the verdict:

- R_ctx;
- R_axis;
- R_axis / R_ctx;
- finite-ray q10, q25, q75, q90;
- finite-ray fraction;
- shell exposure fractions and owner-pair diversity at 1x, 2x, 4x, 8x, 16x R_ctx;
- induction radius;
- pre/post slow-separation norm and gain;
- dormant-context source;
- conditioning index;
- block-specific state counts and outcome-rate summaries.

Secondary p-values, if any, are nominal only.

## Integrity checks

Before and after fresh generation verify:

- EI-008 diff from 9e8ce7c is empty;
- canonical probe contract is unchanged from 0324fa4;
- this preregistration file is unchanged from its preregistration commit;
- fresh roots do not overlap prior EI-BASIN root families;
- conditioning and probe namespaces are disjoint from each other and prior spent namespaces;
- k=45 score/norm/matching tolerances are unchanged;
- induced endpoint decisions are recomputed exactly;
- conditioning and probe washes do not change slow state;
- serialization/retrieval guards remain valid where applicable;
- canonical rank is derived, never hard-coded.

## Interpretation boundary

SUPPORT would support only this controlled claim:

Among fresh controlled dormant latent-memory states produced by the frozen induction/write/conditioning mechanism, smaller pre-intervention canonical q50 is associated with higher probability of re-expression under an independently sampled shared wash context.

It would not establish the natural frequency of such states because first split and dormancy context are controlled.

It would not establish curiosity, boredom, desire, awareness, consciousness, selfhood, or any anthropomorphic interpretation.

NO-SUPPORT means the q50 observability hypothesis failed under this controlled intervention.

INCONCLUSIVE means the frozen controlled generator still failed the population gate.

## Relationship to EI-BASIN-004

EI-BASIN-005 is a new experiment, not an extension.

EI-BASIN-004 required a rare natural future to trigger first split and reconvergence. EI-BASIN-005 controls first-split induction and dormant-context selection while preserving real owner-specific slow writes and using independent outcome probes.

The primary q50 predictor and independent shared-wash re-expression concept are retained.
