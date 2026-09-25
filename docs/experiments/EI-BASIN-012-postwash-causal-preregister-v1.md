# EI-BASIN-012 post-wash decision-time causal intervention contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh causal experiment after EI-BASIN-011 returned
**NO-SUPPORT** for a pre-wash fast-context q50 intervention.

EI-BASIN-011 remains closed and NO-SUPPORT.

A spent-state diagnostic showed that the EI-BASIN-011 treatment was usually
destroyed or reversed by the first shared future wash before the first future
decision.

EI-BASIN-012 changes only the **timing** of the intervention:

> the same frozen q50-targeted fast-context intervention is applied after the
> environment's first shared wash and immediately before the decision.

The dose, canonical-ray rule, owner-preservation rule, q50 bracketing rule and
minimum geometry gap are inherited unchanged.

## Research question

If q50-relevant shared-context geometry is manipulated at the actual
decision-time context, while the latent slow pair and natural history remain
fixed, does lower q50 causally increase subsequent re-expression probability?

Expected direction:

    lower decision-time q50 -> higher downstream re-expression

The primary estimand is a paired downstream total effect over steps 1..3 after
the step-0 treatment assignment and common-owner chapter.

## Prior statuses

Unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**
- EI-BASIN-009: **SUPPORT**
- EI-BASIN-010: **SUPPORT**
- EI-BASIN-011: **NO-SUPPORT**

## Frozen natural dormant-state discovery

EI-BASIN-012 reuses the established natural discovery process.

Each world contains exactly **4** independent discovery branch pairs.

Each pair:

1. begins from byte-identical copies of the standard cached lifetime state;
2. runs at most **16** discovery steps;
3. each branch receives an independent untargeted wash at each step;
4. each branch evaluates its exact owner decision;
5. if an owner is selected, that branch receives one corresponding owner
   chapter with quiet=True;
6. no owner or decision boundary is selected by the experimenter.

A dormant candidate is allowed only after at least one natural owner-decision
divergence has occurred in the pair.

A checkpoint is dormant when:

- slow separation > 1e-12;
- exact endpoint owners agree under the shared fast midpoint.

Each pair keeps only its earliest candidate.

Each world contributes at most one selected natural dormant state:

1. lowest discovery step;
2. tie-break by lowest pair index.

If no state is found within the frozen 4-pair x 16-step process, exclude with:

    no_natural_dormant_state

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-012-postwash-causal-v1:block:{i}

using:

    base_i = 1100000000 + i*10000000 + 100000
             + (first64(hash) mod 800000)

Frozen block bases:

- block 0: **1100726735**
- block 1: **1110247077**
- block 2: **1120860509**
- block 3: **1130745466**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literals had no repository matches before preregistration.

## Discovery namespace

Frozen namespace:

    DISCOVERY_NAMESPACE = 1851799912

Discovery seed for root r, pair p=0..3, branch b=0..1, step t=0..15:

    seed = r + DISCOVERY_NAMESPACE + p*100 + b*40 + t

## Baseline q50 eligibility

For the selected natural dormant state compute the frozen canonical
observability geometry from:

    0324fa4 Freeze shared-context observability probes

Require:

- derived canonical rank;
- finite-ray fraction >= 0.5;
- finite baseline q50.

Otherwise exclude with:

    insufficient_finite_probe_rays

No alternate geometry measure may replace q50.

## Frozen future namespace

Frozen future namespace:

    FUTURE_NAMESPACE = 1978039022

Future seed for root r, environment e=0..15, step t=0..3:

    seed = r + FUTURE_NAMESPACE + e*20 + t

Exact pre-preregistration collision audit found:

- no overlap between EI-BASIN-012 discovery and future spaces;
- no overlap of either fresh space with checked spent EI-BASIN-004 through
  EI-BASIN-011 spaces.

## Environment-level post-wash treatment assignment

For each natural dormant state, inspect exactly **16** candidate future
environments in index order e=0..15.

For each environment:

### Step A: natural step-0 shared wash

1. restore the selected branch pair;
2. set both branch fast states to the selected natural dormant shared midpoint;
3. generate the environment's step-0 shared wash;
4. apply exactly that same wash to both branches;
5. verify the wash itself does not change slow state;
6. require the two branch fast contexts remain identical after the shared wash.

Let the resulting shared fast context be:

    f0_postwash

### Step B: post-wash dormant baseline guard

Evaluate exact owners under f0_postwash.

If owners differ, the environment has already re-expressed before treatment and
is **not intervention-eligible**:

    postwash_baseline_reexpressed

If owners agree, define the common post-wash owner:

    owner0

### Step C: frozen decision-time q50 geometry

Compute current canonical q50:

    q0

using the unchanged frozen canonical rays and the fixed slow pair.

Require q0 positive and finite.

Select the finite canonical +/- ray whose first-exposure radius is closest to
q0.

Tie-break exactly by:

1. lowest canonical axis index;
2. + sign before - sign.

Let the selected unit direction be d.

### Step D: frozen symmetric intervention

Use exactly:

    alpha = 0.25

Construct:

    f_plus  = f0_postwash + 0.25*q0*d
    f_minus = f0_postwash - 0.25*q0*d

The two treatment endpoints therefore have equal Euclidean displacement norm
from the actual decision-time baseline context.

The latent slow states are unchanged.

### Step E: frozen intervention viability gate

Require all of:

1. both branches agree under f_plus;
2. both branches agree under f_minus;
3. both endpoint common owners equal owner0;
4. endpoint q50 values q_plus and q_minus are finite;
5. define:
       q_low  = min(q_plus, q_minus)
       q_high = max(q_plus, q_minus)
6. require:
       q_low < q0 < q_high
7. require:
       (q_high - q_low) / q0 >= 0.05

Failure reasons:

- postwash_intervention_owner_changed
- postwash_intervention_q50_nonfinite
- postwash_intervention_not_bracketing
- postwash_intervention_gap_too_small

No alternate ray, dose or second intervention attempt is allowed.

## Frozen state-level environment gate

A natural dormant state enters the primary causal population only if at least:

    **4**

of its 16 candidate environments pass the full post-wash intervention gate.

For an eligible state, select exactly:

    the first 4 eligible environments by environment index

All later eligible environments are ignored for the primary causal analysis.

This gives every causal state equal primary weight and exactly four matched
environment-level treatment comparisons.

Development basis on 102 spent EI-BASIN-011 natural states:

- 665 / 1632 environments intervention-eligible;
- median eligible environments/state: 7;
- states with >=4 eligible environments: **72 / 102**;
- block counts at >=4:
  **17 / 19 / 14 / 22**.

Development used geometry only and inspected no downstream future outcome.

Development source:

    docs/experiments/EI-BASIN-012-postwash-causal-development-v1.md

Development commit:

    4260b71 Develop EI-BASIN-012 post-wash causal intervention

## Frozen arm labeling

For every selected environment, label before any post-treatment chapter or
future outcome:

- **low-q50 arm** = endpoint with smaller q50;
- **high-q50 arm** = endpoint with larger q50.

At treatment assignment the two arms have identical:

- s_old;
- s_new;
- slow separation;
- discovery history;
- post-wash baseline owner;
- displacement magnitude from f0_postwash;
- future environment identity and future seed sequence.

They differ in the symmetric shared-fast intervention direction and measured
decision-time q50.

## Step-0 common-owner decision and chapter

The intervention gate guarantees that both low/high arms remain dormant and
retain owner0 immediately after treatment.

Therefore the immediate step-0 decision itself is not counted as a
re-expression outcome.

For each arm:

1. instantiate the two branches at its treatment fast context;
2. verify both exact owners equal owner0;
3. if owner0 is non-None, apply the ordinary owner0 chapter with quiet=True to
   both branches within that arm;
4. if owner0 is None, apply no chapter.

Any arm-specific slow-state evolution induced by this normal post-treatment
chapter is part of the downstream total effect of the decision-time context
intervention.

## Downstream matched future

After the common-owner step-0 decision/chapter, continue exactly through future
steps:

    **1, 2, 3**

using the already frozen environment seed sequence.

For every step:

1. low/high arms use the same environment/step seed;
2. within an arm, the two branches receive the same shared wash;
3. verify the wash itself does not directly change slow state;
4. evaluate exact owners;
5. if owners diverge, mark that arm/environment re-expressed and stop;
6. if owners remain equal and non-None, both branches within that arm receive
   the corresponding same-owner chapter with quiet=True;
7. if both owners are None, apply no chapter.

Thus every selected environment produces two matched binary downstream
outcomes:

    Y_low  in {0,1}
    Y_high in {0,1}

## Primary state-level causal contrast

Each primary state uses exactly four selected environments.

Define:

    rate_low  = mean(Y_low  over 4 environments)
    rate_high = mean(Y_high over 4 environments)

Primary state contrast:

    Delta_i = rate_low - rate_high

Expected direction:

    Delta_i > 0

Primary statistic:

    mean_Delta = mean_i Delta_i

## Primary paired sign-flip test

Use exactly **100000** one-sided state-level sign-flip permutations with RNG
seed:

    608250207

For each permutation:

- independently multiply every state-level Delta_i by +1 or -1 with equal
  probability;
- compute the permuted mean Delta.

One-sided p-value:

    (1 + count(mean_Delta_perm >= mean_Delta_observed))
    / (1 + 100000)

## Population gate

Run the primary causal test only if:

- at least **48** primary causal states total;
- every block contributes at least **10** primary causal states.

Otherwise verdict:

    INCONCLUSIVE

After fresh feasibility is observed:

- no extra roots;
- no extra discovery pairs;
- no longer discovery horizon;
- no extra candidate environments;
- no reduction below 4 eligible environments/state;
- no alternate intervention ray;
- no alternate alpha;
- no relaxed 5% q50-gap gate;
- no extra downstream steps.

## Primary verdict

- **SUPPORT** iff:
  - population gate passes;
  - mean_Delta > 0;
  - one-sided sign-flip p <= 0.05.
- **NO-SUPPORT** otherwise if the population gate passes.
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for the primary verdict:

- natural dormant-state occurrence rate;
- eligible post-wash environments/state;
- environment-level geometry failure reasons;
- q_low / q0 / q_high distributions;
- relative q50 gap;
- rate_low and rate_high distributions;
- state Delta sign counts;
- low-only vs high-only matched environment discordance;
- first-divergence-step summaries;
- plus/minus endpoint becoming low-q50;
- slow separation and discovery-history summaries;
- post-step0 chapter slow-separation changes by arm.

No secondary p-value may alter the primary verdict.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from all prior EI-BASIN roots;
- fresh discovery/future spaces disjoint from each other and checked spent
  EI-BASIN-004 through EI-BASIN-011 spaces;
- discovery branches start byte-identical;
- selected natural state contains genuine prior owner-divergence history;
- step-0 wash is shared within each branch pair and does not change slow state;
- treatment construction begins only after the step-0 wash;
- treatment changes only shared fast context at assignment;
- treatment displacement is symmetric;
- endpoint common owners remain owner0;
- arm labels are fixed before the step-0 chapter and all downstream outcomes;
- exactly the first four eligible environment indices are used;
- low/high arms share identical downstream step1..3 environment seeds;
- canonical q50/direction definitions remain frozen.

## Interpretation boundary

SUPPORT would mean:

> after eliminating the dominant first-wash treatment washout identified in
> EI-BASIN-011, a lower-q50 decision-time shared-context intervention causes
> higher subsequent re-expression under matched downstream natural dynamics.

This would provide evidence for a causal role of decision-time observability
geometry under this specific intervention.

It would not establish q50 as the unique causal mediator.

NO-SUPPORT would be substantially stronger evidence against a simple
fast-context causal-mediator interpretation, because the main EI-BASIN-011
washout mechanism has been removed.

INCONCLUSIVE would mean the frozen post-wash intervention process failed the
population gate.

EI-BASIN-011 remains NO-SUPPORT regardless of EI-BASIN-012 outcome.
