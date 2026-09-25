# EI-BASIN-010 fixed-score probability validation contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh quantitative probability-validation experiment after
EI-BASIN-009 established incremental q50 validity.

Prior statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**
- EI-BASIN-009: **SUPPORT**

## Research question

Does a completely frozen q50-augmented probabilistic score improve
quantitative held-out prediction of prospective natural re-expression beyond a
completely frozen slow-separation/history baseline?

The target is proper scoring, not rank association.

## Frozen score artifact

All predictive transforms, training means/scales, feature order and
coefficients are frozen in:

    docs/experiments/EI-BASIN-010-fixed-score-v1.json

Artifact SHA-256:

    5ac48a1ab75f733ddc10c58c1548a5813bbc5153ad2cfbc08b06594b6a232288

Artifact commit:

    0dd8a6f Freeze EI-BASIN-010 probabilistic scores

The artifact was trained only on spent EI-BASIN-008 and EI-BASIN-009 primary
states.

No EI-BASIN-010 fresh observation may change:

- feature transforms;
- training means;
- training scales;
- coefficients;
- model family;
- clipping rule;
- feature order.

## Frozen model definitions

Both models are binomial logistic scores predicting the probability that one
shared-natural future rollout re-expresses within 4 steps.

### Baseline features

1. ln(max(slow_separation, 1e-12))
2. discovery_step
3. owner_divergent_steps_before_selection

Each transformed feature is standardized using the frozen spent-training mean
and population standard deviation from the score artifact.

### Full features

The same three baseline features plus:

4. ln(max(q50, 1e-12))

q50 uses its own frozen spent-training mean and population standard deviation.

Predictions are the direct logistic outputs from the frozen coefficients.

No fresh recalibration is allowed before the primary scoring comparison.

## Fresh naturalistic process

EI-BASIN-010 reuses the EI-BASIN-008/009 discovery and prospective-future
process unchanged except for fresh roots and namespaces.

Each world contains exactly **4** independent discovery branch pairs.

Each pair:

1. begins from byte-identical copies of the standard cached lifetime state;
2. runs at most **16** discovery steps;
3. each branch receives an independent untargeted wash at each step;
4. each branch evaluates its exact owner decision;
5. if an owner is selected, that branch receives one corresponding owner
   chapter with quiet=True;
6. no owner or boundary is selected by the experimenter.

A dormant candidate is allowed only after at least one natural owner-decision
divergence has occurred in that pair.

A checkpoint is dormant when:

- slow separation > 1e-12;
- exact endpoint owners agree under the shared fast midpoint.

Each pair keeps its earliest candidate.

Each world contributes at most one selected state, chosen by:

1. lowest discovery step;
2. tie-break by lowest pair index.

If no candidate exists within the frozen 4-pair x 16-step discovery process,
exclude with:

    no_natural_dormant_state

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-010-probability-calibration-v1:block:{i}

using:

    base_i = 900000000 + i*10000000 + 100000 + (first64(hash) mod 800000)

Frozen block bases:

- block 0: **900504256**
- block 1: **910856999**
- block 2: **920759462**
- block 3: **930131859**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literal values had no repository matches before preregistration.

## Discovery namespace

Frozen namespace:

    DISCOVERY_NAMESPACE = 3036846895

Discovery seed for root r, pair p=0..3, branch b=0..1, step t=0..15:

    seed = r + DISCOVERY_NAMESPACE + p*100 + b*40 + t

All within-root offsets are <1000.

## q50 eligibility

For the selected naturally arising dormant state compute the frozen canonical
observability geometry from commit:

    0324fa4 Freeze shared-context observability probes

The full model requires finite canonical q50.

Primary score eligibility requires:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite q50.

Otherwise exclude with:

    insufficient_finite_probe_rays

## Prediction-before-outcome rule

For every primary-eligible state:

1. compute all baseline input features;
2. compute q50;
3. apply only the frozen score artifact;
4. record:
       p_baseline
       p_full
5. only after those predictions are fixed, generate prospective future
   outcomes.

The held-out runner must preserve this ordering.

## Prospective shared-natural future

Each primary state receives exactly **16** independent prospective shared
natural future rollouts.

Each rollout:

1. begins from copies of the selected naturally generated branch states;
2. both fast states are set to the selected dormant shared midpoint;
3. exact baseline owner agreement is verified;
4. run at most **4** future steps.

Frozen future namespace:

    FUTURE_NAMESPACE = 3113468650

Future seed for root r, environment e=0..15, step t=0..3:

    seed = r + FUTURE_NAMESPACE + e*20 + t

At each step:

1. generate one shared wash;
2. apply exactly that same wash to both branches;
3. verify wash itself does not change slow state;
4. evaluate exact owners;
5. if owners differ, mark rollout re-expressed and stop;
6. if owners agree and are non-None, both receive that same owner chapter with
   quiet=True;
7. if both are None, no chapter is applied;
8. continue until divergence or the 4-step limit.

For each state:

    k_i = number of re-expressed rollouts out of 16

## Primary proper score

For probability p and state outcome count k_i:

    L_i(p) =
      -[k_i log(p) + (16-k_i) log(1-p)] / 16

Numerical probability clipping for scoring only:

    p_score = clip(p, 1e-12, 1-1e-12)

Primary per-state improvement:

    Delta_i = L_i(p_baseline) - L_i(p_full)

Positive Delta means the q50-augmented frozen score predicts better.

Primary statistic:

    mean_Delta = mean_i Delta_i

## Primary paired randomization test

Use exactly **100000** one-sided paired model-label randomizations with RNG
seed:

    1628796489

For each permutation:

- independently for every primary state, swap the baseline/full model labels
  with probability 0.5;
- equivalently multiply Delta_i by an independent random sign in {-1,+1};
- compute the permuted mean Delta.

One-sided p-value:

    (1 + count(mean_Delta_perm >= mean_Delta_observed))
    / (1 + 100000)

This is a paired prediction comparison. Block membership is preserved because
each state's two frozen predictions remain paired within that state.

## Population gate

Primary analysis requires:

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
- no score refit;
- no fresh scaling;
- no recalibration before primary scoring;
- no relaxed exclusions.

## Primary verdict

- **SUPPORT** iff:
  - population gate passes;
  - observed mean_Delta > 0;
  - one-sided paired randomization p <= 0.05.
- **NO-SUPPORT** otherwise if the population gate passes.
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary proper-score and calibration analyses

Report but do not use for the primary verdict:

- baseline mean log loss;
- full mean log loss;
- baseline mean Brier score;
- full mean Brier score;
- mean Brier improvement;
- prediction mean, standard deviation and range;
- calibration intercept and slope for each frozen score, fitted only as a
  post-outcome diagnostic;
- fixed equal-width probability bins:
  [0,.2), [.2,.4), [.4,.6), [.6,.8), [.8,1];
- observed rollout frequency and mean prediction in each bin;
- raw q50 and slow-separation rank associations for continuity with prior work.

Fresh calibration fits are diagnostic only and may not alter the frozen score.

## Calibration diagnostic definition

For each frozen model separately, fit after outcomes are observed:

    logit(P(re-expression)) =
      alpha + beta * logit(p_frozen)

using aggregated binomial counts k_i out of 16.

Ideal diagnostic calibration:

    alpha = 0
    beta = 1

These values are descriptive only.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- frozen score artifact SHA-256 exactly matches the preregistered hash;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from all prior EI-BASIN root families;
- discovery and future seed spaces disjoint from one another and checked prior
  spent namespaces;
- branch payloads byte-identical at discovery start;
- each selected candidate contains genuine natural owner-divergence history;
- candidate baseline owners agree under the shared midpoint;
- frozen score predictions are computed before future outcomes;
- future washes are identical across branches within a rollout;
- canonical rank is derived rather than hard-coded;
- all frozen score transforms and coefficients are loaded from the artifact
  without fresh refitting.

## Interpretation boundary

SUPPORT would mean:

> a q50-augmented probabilistic score frozen entirely on spent populations
> achieves lower held-out prospective log loss than a frozen
> slow-separation/history baseline under a fresh naturalistic process.

This would establish quantitative predictive value beyond rank association.

It would not mean the score is optimal, universally calibrated, causally
identified, or applicable outside the frozen process.

It would not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

NO-SUPPORT would mean the frozen q50 augmentation fails to improve held-out
proper scoring under this population.

INCONCLUSIVE would mean the fresh naturalistic process fails the population
gate.

EI-BASIN-008 and EI-BASIN-009 remain closed regardless of EI-BASIN-010 result.
