# EI-BASIN-009 incremental q50 validity result v1

Status: **SUPPORT**

This is the fresh prospective incremental-validity test preregistered in:

- `docs/experiments/EI-BASIN-009-incremental-preregister-v1.md`
- preregistration commit:
  `e6abc61 Preregister EI-BASIN-009 incremental validity`

Development is recorded in:

- `docs/experiments/EI-BASIN-009-incremental-development-v1.md`
- commit:
  `a166b07 Develop EI-BASIN-009 incremental validity test`

Held-out runner:

- `experiments/ei_basin009_incremental_validity.py`
- commit:
  `5b94c35 Implement EI-BASIN-009 incremental validity runner`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

Prior statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**

## Incremental-validity question

EI-BASIN-008 established that canonical q50 prospectively predicts later
shared-natural re-expression in naturally arising dormant latent-memory states.

EI-BASIN-009 asks the stronger question:

> Does q50 provide predictive information beyond simple pre-future state/history
> variables, especially slow-separation magnitude?

The frozen reduced baseline contains exactly:

- ranked slow separation at dormant-state selection;
- ranked discovery step;
- ranked number of owner-divergent discovery steps before selection;
- block fixed effects.

The primary incremental variable is ranked q50 after residualizing it on that
same baseline.

No geometry variable other than q50 enters the primary full model.

## Fresh naturalistic process

The naturalistic discovery and prospective-future mechanisms are inherited
unchanged from EI-BASIN-008, but use fresh roots and fresh namespaces.

Each world:

- has four independent branch pairs;
- each pair begins byte-identical;
- each branch follows untargeted wash -> exact decide -> selected-owner chapter;
- discovery runs at most 16 steps;
- candidate admission requires a genuine prior natural owner-decision
  divergence;
- candidate baseline requires exact owner equality under the shared fast
  midpoint;
- one earliest candidate maximum is selected per world.

Prospective future:

- 16 independent shared-natural rollouts/state;
- each starts from the selected shared dormant midpoint;
- future horizon = 4 steps;
- both branches receive identical washes within each rollout;
- if owners remain equal and non-None, both receive the same selected-owner
  chapter;
- re-expression is the first exact owner divergence.

Primary outcome:

    Y = fraction of 16 future rollouts re-expressing within 4 steps

## Fresh population

Exactly 128 fresh worlds were instantiated under the frozen roots:

- 800250851
- 810805894
- 820731622
- 830836757

Naturally arising dormant states found:

    **96 / 128**

Operational occurrence rate under this exact 4-pair x 16-step process:

    **0.75**

Primary exclusions:

- no natural dormant state within the frozen discovery plan: **32**
- insufficient finite canonical rays: **0**

Primary-eligible states:

    **96**

Block counts:

- block 0: **20**
- block 1: **27**
- block 2: **23**
- block 3: **26**

The preregistered population gate required:

- at least 80 primary states total;
- at least 18 primary states in every block.

Both conditions passed.

## Statistical viability

The frozen reduced design contains 7 columns:

- intercept;
- ranked slow separation;
- ranked discovery step;
- ranked owner-divergent-step count;
- block 1, 2, and 3 indicators.

Fresh design rank:

    **7 / 7**

Residual q50 norm:

    **9.4957**

Residual ranked-Y norm:

    **7.2702**

All preregistered viability guards passed.

After the frozen baseline is removed, q50 retains:

    **0.96915**

of its total ranked variation by Euclidean norm.

Thus the baseline does not numerically determine q50.

## Primary incremental result

Primary statistic:

    r_incremental = corr(
        residual(rank(q50) ~ baseline),
        residual(rank(Y) ~ baseline)
    )

Observed held-out value:

    **r_incremental = -0.3195291925**

The preregistered one-sided Freedman-Lane test used:

- **100,000** permutations;
- RNG seed **3205542601**;
- reduced-model Y residuals permuted only within block;
- the same frozen reduced model refit by projection on every pseudo-outcome.

Permuted statistics at least as negative as observed:

    **72 / 100,000**

With the frozen +1 correction:

    **p = 0.000729992700073**

The frozen support rule required:

- population and viability gates pass;
- r_incremental < 0;
- one-sided p <= 0.05.

All conditions pass.

Therefore:

# **EI-BASIN-009 = SUPPORT**

## Incremental explanatory gain

On standardized ranked Y:

Reduced baseline R-squared:

    **0.44942**

Full model after adding residualized q50:

    **0.50563**

Incremental ranked R-squared:

    **+0.05621**

This R-squared difference is descriptive but directly reflects the same frozen
nested rank-linear geometry used by the primary test.

The confirmatory claim is based on the preregistered one-sided Freedman-Lane
test, not on a post-hoc R-squared threshold.

## Raw associations

Secondary raw associations help interpret the incremental result:

- raw q50 vs future re-expression:
  **Spearman rho = -0.31067**
- raw slow separation vs future re-expression:
  **Spearman rho = +0.61817**

Slow separation is therefore a strong predictor in this fresh population.

The central EI-BASIN-009 result is not that q50 is stronger than slow
separation. It is that q50 remains significantly predictive **after**
slow-separation magnitude and the simple discovery-history baseline have been
removed.

This directly addresses the concern that q50 might merely be a complicated
proxy for latent-difference magnitude.

## Other descriptive results

Prospective outcome distribution:

- minimum: **0.0**
- median: **0.375**
- mean: **0.47461**
- maximum: **1.0**

Dormant-state discovery step:

- minimum: **0**
- median: **2**
- mean: **2.78**
- maximum: **14**

Slow separation:

- minimum: **0.00259**
- median: **0.54048**
- mean: **0.69237**
- maximum: **2.17312**

Selected secondary Spearman associations with prospective future outcome:

- R_axis: **-0.2492**
- R_ctx: **-0.2407** on 95 finite-R_ctx states
- q10: **-0.2766**
- q25: **-0.2597**
- q75: **-0.2973**
- q90: **-0.2870**
- discovery step: **-0.3265**
- owner-divergent-step count: **-0.0368**
- finite-ray fraction: **+0.1618**

These secondary values do not alter the primary verdict.

## Interpretation

The combined EI-BASIN-008/009 evidence supports a more specific statement than
raw prospective correlation alone:

1. naturally generated branch histories produce persistent slow-state
   differences;
2. some such states become behaviorally dormant under a shared current context;
3. slow-separation magnitude itself carries substantial information about later
   re-expression;
4. simple discovery-history variables also carry information;
5. after explicitly adjusting for those variables, canonical q50 still carries
   additional prospective information about later shared-natural behavioral
   re-expression.

Thus q50 behaves as more than a scalar restatement of how far apart the two
slow states are.

Its incremental effect is moderate rather than dominant:

- the baseline already explains a substantial fraction of ranked outcome
  variation;
- adding q50 increases ranked R-squared by roughly 5.6 percentage points;
- the preregistered partial rank association remains about -0.32.

This is consistent with q50 representing a distinct **context-observability
geometry** layered on top of latent-state magnitude.

## What this does not establish

EI-BASIN-009 does not show that q50 is a complete or optimal predictor.

It does not show causal mediation by q50.

It does not establish that slow separation, q50, and future dynamics are
statistically independent.

It does not establish a universal natural occurrence frequency.

It does not rescue EI-BASIN-003 or change EI-BASIN-004 from INCONCLUSIVE.

It does not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

The defensible result is:

> under a fresh preregistered naturalistic paired-trajectory process, canonical
> q50 adds prospective predictive information about later shared-natural
> behavioral re-expression beyond slow-separation magnitude, discovery timing,
> divergence-history count, and block effects.

## Integrity

Post-run integrity checks are green:

- EI-008 candidate diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-009 preregistration diff from `e6abc61`: empty;
- fresh roots disjoint from prior EI-BASIN root families;
- discovery/future seed spaces disjoint from one another;
- fresh namespaces directly checked against spent EI-BASIN-004/005/006/007/008
  namespaces;
- fresh discovery seed count: **16384**
- fresh future seed count: **8192**
- discovery branch starts byte-identical;
- selected candidates require genuine natural owner-divergence history;
- selected baselines are exact owner-equal under the shared midpoint;
- future washes are identical across branches within a rollout;
- canonical rank is derived rather than hard-coded;
- reduced baseline matches the frozen 7-column contract;
- deterministic regression suite:
  **294 / 294 PASS**.

Unrelated concurrent workspace changes were deliberately left untouched:

- modified `FOUNDATION.md`;
- untracked OWN/PTY experiment documents present during the run.

They were not staged into EI-BASIN-009 commits.

## Next research question

The strongest next step is no longer to demonstrate another incremental
association with more covariates.

The current evidence now separates:

- latent-difference magnitude;
- context-observability geometry;
- prospective naturalistic re-expression.

A higher-information next phase is **calibration and prospective prediction**:

- freeze a compact predictive score combining baseline + q50;
- train/calibrate it only on spent development populations;
- preregister probability bins or a proper scoring rule;
- evaluate on a new fresh-root population whether predicted re-expression
  probabilities are quantitatively calibrated, not merely rank-correlated.

Alternatively, a causal intervention study could manipulate q50-relevant
geometry while approximately preserving slow-separation magnitude, but that
would require a new causal contract and stronger intervention assumptions.

EI-BASIN-009 itself must remain closed; its 96 primary states are now spent.

## Files

- development:
  `experiments/ei_basin009_incremental_validity_dev.py`
- development result:
  `docs/experiments/EI-BASIN-009-incremental-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-009-incremental-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin009_incremental_validity.py`
- raw held-out result:
  `runs/ei-basin009-incremental-heldout-v1/`
