# EI-BASIN-010 fixed-score probability validation result v1

Status: **SUPPORT**

This is the fresh held-out probability-validation experiment preregistered in:

- `docs/experiments/EI-BASIN-010-probability-preregister-v1.md`
- preregistration commit:
  `e380558 Preregister EI-BASIN-010 probability validation`

Frozen score development:

- `docs/experiments/EI-BASIN-010-calibration-development-v1.md`
- `docs/experiments/EI-BASIN-010-fixed-score-v1.json`
- artifact SHA-256:
  `5ac48a1ab75f733ddc10c58c1548a5813bbc5153ad2cfbc08b06594b6a232288`
- freeze commit:
  `0dd8a6f Freeze EI-BASIN-010 probabilistic scores`

Held-out runner:

- `experiments/ei_basin010_probability_validation.py`
- implementation commit:
  `0fc7516 Implement EI-BASIN-010 probability runner`
- secondary-diagnostic hardening:
  `cad6d34 Harden EI-BASIN-010 calibration diagnostics`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

Prior statuses remain unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**
- EI-BASIN-009: **SUPPORT**

## Probability-validation question

EI-BASIN-009 established that q50 adds prospective rank information beyond a
frozen slow-separation/history baseline.

EI-BASIN-010 asks the stronger predictive question:

> Does a q50-augmented probability model, frozen entirely on spent populations,
> assign more accurate held-out prospective probabilities than a frozen
> baseline model without q50?

The target is **proper scoring**, not another rank-correlation test.

## Frozen models

Both scores were trained only on the 198 spent primary states from
EI-BASIN-008 and EI-BASIN-009.

### Baseline

Frozen features:

- ln(slow separation)
- discovery step
- owner-divergent discovery-step count

### Full

The same baseline features plus:

- ln(q50)

All transforms, training means/scales, feature order and logistic coefficients
were frozen before EI-BASIN-010 fresh roots were opened.

No fresh re-centering, coefficient fitting or probability calibration is
allowed before primary scoring.

## Fresh naturalistic population

Exactly 128 fresh worlds were instantiated under the frozen block bases:

- 900504256
- 910856999
- 920759462
- 930131859

Naturally arising dormant states found:

    **97 / 128**

Operational occurrence rate under the frozen 4-pair x 16-step process:

    **0.7578125**

Primary exclusions:

- no natural dormant state: **31**
- insufficient finite canonical rays: **0**

Primary states:

    **97**

Block counts:

- block 0: **25**
- block 1: **26**
- block 2: **24**
- block 3: **22**

The preregistered population gate required:

- at least 80 primary states total;
- at least 18 primary states in every block.

Both conditions passed.

## Prediction-before-outcome integrity

For every primary state:

1. the natural dormant state was selected;
2. q50 was computed;
3. the frozen baseline and full score artifacts produced:
   - p_baseline
   - p_full
4. only after those probabilities were fixed were the 16 prospective
   shared-natural future rollouts generated.

No fresh outcome entered the score computation.

## Primary proper-score result

For state i with k_i re-expressions out of 16, the preregistered per-rollout
Bernoulli log loss was:

    L_i(p) =
      -[k_i log(p) + (16-k_i) log(1-p)] / 16

Primary state-level improvement:

    Delta_i = L_i(p_baseline) - L_i(p_full)

Positive Delta favors the q50-augmented full score.

Held-out mean log loss:

Baseline:

    **0.5779220646**

Full:

    **0.5384608371**

Observed mean log-loss improvement:

    **+0.0394612275**

The preregistered paired model-label randomization test used:

- **100,000** independent state-level swaps/sign flips;
- RNG seed **1628796489**.

Permuted mean improvements at least as large as observed:

    **20 / 100,000**

With the frozen +1 correction:

    **p = 0.000209997900021**

The preregistered SUPPORT rule required:

- population gate passes;
- mean log-loss improvement > 0;
- one-sided p <= 0.05.

All conditions pass.

Therefore:

# **EI-BASIN-010 = SUPPORT**

## Secondary Brier score

The Brier result is secondary but directionally agrees with the primary proper
score.

Baseline mean Brier:

    **0.1994068203**

Full mean Brier:

    **0.1820122242**

Mean Brier improvement:

    **+0.0173945962**

Thus the q50-augmented score improves both preregistered log loss and the
secondary squared-probability error.

## Outcome and prediction distributions

Observed prospective re-expression rate across the 97 primary states:

- minimum: **0.0**
- median: **0.5625**
- mean: **0.52771**
- maximum: **1.0**

Baseline frozen predictions:

- mean: **0.51385**
- standard deviation: **0.20441**
- minimum: **0.00948**
- maximum: **0.75327**

Full frozen predictions:

- mean: **0.51492**
- standard deviation: **0.22496**
- minimum: **0.01363**
- maximum: **0.94755**

The full score is therefore somewhat sharper while retaining an aggregate mean
close to the observed fresh outcome rate.

## Fixed-bin calibration diagnostics

Calibration bins were frozen as:

- [0,.2)
- [.2,.4)
- [.4,.6)
- [.6,.8)
- [.8,1]

### Baseline

Approximate mean prediction -> observed rollout rate:

- 0.083 -> 0.051
- 0.296 -> 0.269
- 0.532 -> 0.581
- 0.681 -> 0.693
- no states in [0.8,1]

### Full

Approximate mean prediction -> observed rollout rate:

- 0.098 -> 0.067
- 0.325 -> 0.278
- 0.531 -> 0.494
- 0.685 -> 0.786
- 0.860 -> 0.800

These are descriptive calibration checks only.

## Calibration intercept and slope

Post-outcome diagnostic recalibration produced:

Baseline:

- intercept: **+0.0339**
- slope: **1.1750**

Full:

- intercept: approximately **0.00024**
- slope: approximately **1.3297**

The full calibration fit retained a precision-loss warning and is therefore
reported only as an approximate secondary diagnostic.

Neither calibration fit participates in the primary verdict.

## Continuity with prior geometry results

Secondary raw fresh associations:

- q50 vs future re-expression:
  **Spearman rho = -0.46738**
- slow separation vs future re-expression:
  **Spearman rho = +0.47911**

These are consistent with the previous picture in which latent-difference
magnitude and observability geometry both contain predictive information.

The EI-BASIN-010 result is stronger than either raw association alone because
its predictions were fully frozen before the fresh outcomes were generated.

## Implementation incident before completed result

The first EI-BASIN-010 fresh execution completed natural discovery and future
generation in memory but terminated before writing any result summary.

Cause:

- a **secondary-only** calibration intercept/slope diagnostic used BFGS;
- one fresh calibration fit reported numerical precision loss;
- the runner treated that secondary diagnostic failure as fatal.

At that point:

- no output directory had been created;
- no summary JSON had been written;
- no primary log-loss result or randomization statistic had been exposed;
- the frozen score artifact was unchanged;
- the preregistration was unchanged.

The runner was corrected so that secondary calibration fitting:

1. tries BFGS;
2. falls back to L-BFGS-B on numerical failure;
3. records an approximate/failed diagnostic instead of aborting the
   confirmatory primary analysis.

This fix was validated on spent EI-BASIN-008/009 states before rerunning the
same frozen fresh roots.

Fix commit:

    cad6d34 Harden EI-BASIN-010 calibration diagnostics

The correction did not change:

- fresh roots;
- natural discovery;
- q50 computation;
- frozen probabilities;
- prospective future seeds/outcomes;
- primary log-loss definition;
- paired randomization test;
- population gate;
- SUPPORT criterion.

The completed result is the second execution under the same frozen primary
contract.

## Mechanistic interpretation

The evidence chain now contains a quantitative predictive step:

1. natural trajectories create persistent slow-state differences;
2. some states become behaviorally dormant under a shared current context;
3. slow-separation/history variables carry substantial predictive information;
4. q50 adds independent prospective information beyond those variables;
5. coefficients and transforms learned only from spent states can be frozen;
6. on a new fresh population, the q50-augmented score assigns probabilities
   with lower held-out proper loss than the baseline score.

Therefore q50 is no longer supported only as a rank-order observability
coordinate.

It now has demonstrated **out-of-training quantitative probability value** in
the frozen naturalistic process.

## Interpretation boundary

The defensible result is:

> under a fresh preregistered naturalistic paired-trajectory process, a
> probabilistic score augmented with frozen q50 information achieves lower
> prospective held-out log loss than a frozen slow-separation/history-only
> score.

This does not establish that:

- the current logistic form is optimal;
- the probabilities are universally calibrated;
- q50 causally mediates re-expression;
- the frozen process represents a universal natural frequency;
- the result transfers to unrelated architectures or real-world agents;
- curiosity, boredom, desire, awareness, consciousness or selfhood is present.

EI-BASIN-003 remains NO-GO and EI-BASIN-004 remains INCONCLUSIVE.

## Integrity

Post-run integrity checks are green:

- EI-008 candidate diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- frozen score artifact SHA-256:
  `5ac48a1ab75f733ddc10c58c1548a5813bbc5153ad2cfbc08b06594b6a232288`;
- EI-BASIN-010 preregistration unchanged from `e380558`;
- fresh root family disjoint from prior EI-BASIN roots;
- discovery/future seed spaces disjoint;
- fresh namespaces checked against EI-BASIN-009, whose own integrity audit
  covers earlier spent namespaces;
- predictions generated before prospective outcomes;
- frozen score loaded from artifact with no refit;
- deterministic regression suite:
  **294 / 294 PASS**.

Unrelated concurrent workspace changes were deliberately left untouched,
including modified CURRENT_STATUS.md, FOUNDATION.md, README.md and unrelated
OWN/PTY/SAFE/SK/ledger files.

## Next research question

The highest-information next step is now a **causal geometry intervention**.

The predictive case is already supported at several levels:

- raw prospective association;
- cross-intervention transfer;
- cross-memory-generation transfer;
- naturalistic prospective validation;
- incremental validity beyond slow-state magnitude/history;
- fresh proper-score improvement from a frozen q50 probability model.

Another nearby predictive replication would add less information.

A new causal contract should instead ask:

> if q50-relevant observability geometry is deliberately moved while
> approximately preserving slow-separation magnitude and other baseline
> quantities, does future re-expression change in the predicted direction?

That experiment would require:

- a prospective intervention constructed independently of outcome;
- explicit matching/tolerance rules for slow separation and baseline variables;
- separate positive/negative geometry shifts where feasible;
- fresh roots and new namespaces;
- a causal falsification criterion frozen before opening outcomes.

EI-BASIN-010 is now closed; its 97 primary states are spent.

## Files

- development fitter:
  `experiments/ei_basin010_calibration_dev.py`
- frozen score artifact:
  `docs/experiments/EI-BASIN-010-fixed-score-v1.json`
- development report:
  `docs/experiments/EI-BASIN-010-calibration-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-010-probability-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin010_probability_validation.py`
- raw held-out result:
  `runs/ei-basin010-probability-heldout-v1/`
