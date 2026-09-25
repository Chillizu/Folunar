# EI-BASIN-011 causal q50 geometry intervention contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh paired causal intervention experiment after predictive
validation through EI-BASIN-010.

Prior statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**
- EI-BASIN-009: **SUPPORT**
- EI-BASIN-010: **SUPPORT**

## Research question

If current q50-relevant shared-context geometry is deliberately shifted while
holding the latent slow-state pair, slow separation, discovery history and
baseline shared owner fixed, does prospective natural re-expression change in
the predicted direction?

Expected direction:

    lower q50 -> higher future re-expression probability

The primary estimand is the paired total downstream effect of the initial
shared-fast-context intervention under the frozen 4-step shared-natural future
process.

It is not restricted to a one-step direct effect; any later same-owner chapter
differences induced by the initial context perturbation are part of the total
effect.

## Frozen inherited naturalistic process

EI-BASIN-011 reuses the EI-BASIN-008/009/010 natural discovery process.

Each world contains exactly **4** independent discovery branch pairs.

Each pair:

1. begins from byte-identical copies of the standard cached lifetime state;
2. runs at most **16** discovery steps;
3. at each step each branch receives an independent untargeted wash;
4. each branch evaluates its exact owner decision;
5. if an owner is selected, that branch receives one corresponding owner
   chapter with quiet=True;
6. no owner or decision boundary is selected by the experimenter.

A dormant candidate is allowed only after at least one natural owner-decision
divergence has occurred in that pair.

A checkpoint becomes dormant when:

- slow separation > 1e-12;
- exact endpoint owners agree under the shared fast midpoint.

Each pair keeps only its earliest candidate.

Each world contributes at most one selected state:

1. lowest discovery step;
2. tie-break by lowest pair index.

If no candidate exists under the frozen 4-pair x 16-step discovery plan,
exclude with:

    no_natural_dormant_state

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-011-causal-geometry-v1:block:{i}

using:

    base_i = 1000000000 + i*10000000 + 100000
             + (first64(hash) mod 800000)

Frozen block bases:

- block 0: **1000355163**
- block 1: **1010735035**
- block 2: **1020230311**
- block 3: **1030134796**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literal values had no repository matches before preregistration.

## Discovery namespace

Frozen discovery namespace:

    DISCOVERY_NAMESPACE = 1671201681

Discovery seed for root r, pair p=0..3, branch b=0..1, step t=0..15:

    seed = r + DISCOVERY_NAMESPACE + p*100 + b*40 + t

Fresh discovery seed range under the frozen plan is approximately:

    2671556844 .. 2701367832

## Baseline canonical q50

At the selected natural dormant state define:

- shared fast midpoint: f0
- fixed slow states: s_old, s_new
- baseline common owner: owner0
- canonical q50: q0

q0 is computed using the frozen canonical shared-context geometry from:

    0324fa4 Freeze shared-context observability probes

The state must satisfy the usual q50 primary eligibility:

- derived canonical rank;
- finite-ray fraction >= 0.5;
- finite q0.

Otherwise exclude with:

    insufficient_finite_probe_rays

## Frozen intervention direction

Using the frozen canonical +/- decision-relevant rays at f0:

1. compute first-exposure radius for every finite ray;
2. select the finite ray whose first-exposure radius is closest to q0;
3. tie-break by:
   - lowest canonical axis index;
   - + sign before - sign.

Let the selected unit ray direction be d.

No future outcome participates in direction selection.

## Frozen symmetric intervention dose

Development tested alpha values:

- 0.10
- 0.25
- 0.40
- 0.50

using geometry only on spent EI-BASIN-010 states.

Freeze:

    alpha = 0.25

Construct two symmetric candidate contexts:

    f_plus  = f0 + 0.25 * q0 * d
    f_minus = f0 - 0.25 * q0 * d

Therefore:

    ||f_plus - f0|| = ||f_minus - f0|| = 0.25*q0

and the two arms have identical slow states and identical slow separation.

## Frozen intervention viability gate

Compute exact endpoint decisions and canonical q50 for f_plus and f_minus.

A state enters the causal paired population only if all conditions hold:

1. f_plus produces exact owner agreement between the two branches;
2. f_minus produces exact owner agreement between the two branches;
3. both endpoint common owners equal owner0;
4. both endpoint q50 values are finite;
5. define:

       q_low  = min(q_plus, q_minus)
       q_high = max(q_plus, q_minus)

   and require:

       q_low < q0 < q_high

6. require nontrivial geometry separation:

       (q_high - q_low) / q0 >= 0.05

Otherwise exclude with an intervention-specific reason:

- intervention_owner_changed
- intervention_q50_nonfinite
- intervention_not_bracketing
- intervention_gap_too_small

No alternate direction, alternate alpha or second attempt is allowed after a
state fails this frozen intervention gate.

## Frozen arm labeling

Only after both endpoint q50 values are computed and before any future outcome
is generated:

- **low-q50 arm** = endpoint with smaller q50;
- **high-q50 arm** = endpoint with larger q50.

If numerical equality occurs, the state fails the 5% gap gate.

At treatment assignment the two arms have exactly identical:

- s_old;
- s_new;
- slow separation;
- discovery step;
- owner-divergent discovery history;
- original baseline shared owner;
- fast-context displacement norm from f0.

They differ only in the direction of the symmetric shared-fast-context
intervention and resulting q50 geometry.

## Development basis

Development source:

    docs/experiments/EI-BASIN-011-causal-geometry-development-v1.md

Development commit:

    2c76b7d Develop EI-BASIN-011 causal geometry intervention

On 97 spent EI-BASIN-010 primary states at alpha 0.25:

- same-owner symmetric feasibility: 84 / 97;
- bracketed baseline q50: 68 / 97;
- bracketed + >=5% relative q50 gap: **66 / 97**;
- block counts for the final development gate:
  **15 / 16 / 19 / 16**;
- median relative q50 separation among same-owner feasible states:
  approximately **0.2004**.

No prospective future outcome was inspected during intervention development.

## Fresh future namespace

Frozen future namespace:

    FUTURE_NAMESPACE = 1775829398

Future seed for root r, environment e=0..15, step t=0..3:

    seed = r + FUTURE_NAMESPACE + e*20 + t

Fresh future seed range under the frozen plan is approximately:

    2776184561 .. 2805995497

An explicit exact collision audit before preregistration found:

- no overlap between fresh discovery and future seed spaces;
- no overlap of either fresh space with checked spent EI-BASIN-004 through
  EI-BASIN-010 seed spaces.

## Paired prospective futures

Every causal-eligible state receives exactly **16 matched future environments**
for each arm.

For environment e:

- low-q50 and high-q50 arms use the exact same future seed sequence;
- within an arm, the two branch copies use the exact same wash at each step.

Each arm starts from:

- the same fixed s_old and s_new;
- its intervention-specific shared fast context.

At each of at most **4** future steps:

1. generate the shared wash for that environment/step;
2. apply it to both branches within the arm;
3. verify wash itself does not change slow state;
4. evaluate exact owners;
5. if owners diverge, mark that arm/environment as re-expressed and stop;
6. if owners agree and are non-None, both branches in that arm receive that same
   owner chapter with quiet=True;
7. if both are None, no chapter is applied;
8. continue until first divergence or horizon 4.

Because the two causal arms share the same future seed sequence, environmental
future variation is paired.

## Primary causal outcome

For each state:

    rate_low  = fraction of 16 future environments re-expressing
                from the low-q50 arm

    rate_high = fraction of 16 future environments re-expressing
                from the high-q50 arm

Primary paired causal contrast:

    Delta_i = rate_low - rate_high

Expected direction:

    Delta_i > 0

Primary statistic:

    mean_Delta = mean_i Delta_i

## Primary paired randomization test

Use exactly **100000** one-sided state-level sign-flip permutations with RNG
seed:

    3682077540

For each permutation:

- multiply every state-level Delta_i independently by +1 or -1 with probability
  0.5;
- compute the permuted mean Delta.

One-sided p-value:

    (1 + count(mean_Delta_perm >= mean_Delta_observed))
    / (1 + 100000)

This test preserves each state's matched intervention construction and matched
future-environment aggregation.

## Population gate

Run the primary causal analysis only if:

- at least **48** causal-eligible states total;
- every block contributes at least **10** causal-eligible states.

Otherwise verdict:

    INCONCLUSIVE

The gate is based on the geometry-only development yield and does not depend on
future causal outcomes.

After observing fresh feasibility:

- no extra roots;
- no extra discovery pairs;
- no longer discovery horizon;
- no alternate canonical ray;
- no alternate alpha;
- no relaxed q50 gap;
- no extra future environments;
- no longer future horizon.

## Primary verdict

- **SUPPORT** iff:
  - population gate passes;
  - mean_Delta > 0;
  - one-sided sign-flip p <= 0.05.
- **NO-SUPPORT** otherwise if population gate passes.
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for the primary verdict:

- mean and distribution of q_low, q0, q_high;
- relative q50 intervention gap;
- arm-specific re-expression rates;
- fraction of states with Delta_i > 0, =0, <0;
- environment-level discordant pair counts:
  - low re-expresses / high does not;
  - high re-expresses / low does not;
- first-divergence-step summaries by arm;
- treatment effect stratified descriptively by intervention q50 gap;
- original slow separation and discovery history;
- whether plus or minus endpoint became the low-q50 arm.

No secondary p-value may alter the primary verdict.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from prior EI-BASIN root families;
- discovery/future spaces disjoint from each other and checked prior spent
  namespaces;
- discovery branch starts byte-identical;
- selected candidate contains genuine natural owner-divergence history;
- original baseline is exact owner-equal;
- intervention changes only shared fast context at assignment;
- slow states are byte/numerically unchanged by intervention;
- symmetric displacement norms match;
- both intervention endpoints retain owner0;
- arm labels are determined before future outcomes;
- low/high arms receive identical future seed sequences;
- future washes within each arm are shared across the two branches;
- canonical q50 and direction selection use the frozen definitions.

## Interpretation boundary

SUPPORT would mean:

> within a fresh paired naturalistic population, deliberately shifting current
> shared-context geometry to a lower-q50 state while preserving the latent slow
> pair, slow separation, discovery history, displacement magnitude and baseline
> shared owner causally increases subsequent re-expression under matched
> shared-natural futures.

This would support a causal role for current observability geometry in
re-expression susceptibility.

It would still not establish:

- that q50 itself is the unique mediator;
- that all q50 changes are causally equivalent;
- that the effect transfers to unrelated architectures;
- a universal natural occurrence rate;
- curiosity, boredom, desire, awareness, consciousness, selfhood, or other
  anthropomorphic properties.

NO-SUPPORT would falsify this frozen causal intervention claim under the
current process.

INCONCLUSIVE would mean intervention feasibility fails the frozen population
gate.

EI-BASIN-010 and all earlier held-out populations remain closed regardless of
EI-BASIN-011 result.
