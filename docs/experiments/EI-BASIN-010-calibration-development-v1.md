# EI-BASIN-010 fixed probabilistic score — development v1

Status: **DEVELOPMENT / SCORE FROZEN BEFORE FRESH VALIDATION**

EI-BASIN-010 changes the target from rank association to quantitative
probability quality.

The score is trained only on already-spent naturalistic populations:

- EI-BASIN-008: 102 primary states;
- EI-BASIN-009: 96 primary states;
- total: **198** spent states.

Both populations use the same prospective target:

- 16 shared-natural future rollouts/state;
- 4-step future horizon;
- re-expression = first exact owner divergence;
- state outcome = count of re-expressed rollouts out of 16.

No fresh EI-BASIN-010 state is used for fitting, scaling, transformation choice,
or coefficient selection.

## Fixed model family

Exactly two binomial logistic models are trained.

### Baseline

Predictors:

1. ln(slow separation)
2. discovery step
3. owner-divergent discovery-step count

### Full

The same three baseline predictors plus:

4. ln(q50)

No feature search, interaction search, spline, polynomial, owner identity, block
effect, alternate radius metric, or shell statistic is used.

For future application, positive-valued log features use the transform:

    ln(max(x, 1e-12))

The 1e-12 floor is a numerical guard only. All spent training values were above
that floor.

## Standardization

Each raw transformed feature is standardized using the **spent 008+009
training-population mean and population standard deviation**.

Those means and scales are frozen in:

    docs/experiments/EI-BASIN-010-fixed-score-v1.json

Fresh validation must use these exact training values. Fresh-population
re-centering or re-scaling is prohibited.

## Fitting

Each state contributes its observed re-expression count out of 16.

Both models maximize the aggregated binomial likelihood:

    sum_i [k_i log(p_i) + (16-k_i) log(1-p_i)]

with a standard logistic link.

No regularization is used.

The fixed score artifact contains:

- feature order;
- transform declaration;
- training means;
- training scales;
- intercept and all coefficients;
- development-only training proper scores.

## Frozen coefficients

Baseline feature order:

- log_slow_separation
- discovery_step
- divergence_count

Training means:

- -0.9459579511654574
- 2.601010101010101
- 1.4393939393939394

Training population standard deviations:

- 1.4527531179515252
- 2.952040723675981
- 1.0069774938371672

Baseline coefficients, intercept first:

- -0.13790269308325237
- +1.1975872016398468
- -0.3486431362826295
- +0.027245658594489318

Full feature order:

- log_slow_separation
- discovery_step
- divergence_count
- log_q50

The first three means/scales are identical to baseline.

q50 training mean:

- -0.046942013410764545

q50 training population standard deviation:

- 0.7740220133170481

Full coefficients, intercept first:

- -0.12120542952524735
- +1.2251696989970062
- -0.28037481004816245
- -0.009816664613268798
- **-0.5501017231371764** for standardized log(q50)

The negative q50 coefficient is directionally consistent with earlier held-out
rank evidence, but it is a spent-training estimate rather than new validation.

## Development-only training diagnostics

Across the 198 spent states:

Observed aggregate re-expression rate:

    **0.49684**

Baseline:

- log loss: **0.57920**
- Brier score: **0.20025**
- prediction range: **0.01644 to 0.80751**

Full:

- log loss: **0.55707**
- Brier score: **0.19015**
- prediction range: **0.01513 to 0.96245**

These are in-sample diagnostics only.

They are not confirmatory evidence and must not be used to modify the frozen
model after this development commit.

## Fresh validation target

A fresh EI-BASIN-010 experiment should reuse the exact EI-BASIN-008/009
naturalistic discovery and future process on a new root family.

For each fresh primary state compute two probabilities **before reading the
future outcome**:

    p_baseline
    p_full

using only the frozen artifact.

Primary proper score:

    per-rollout Bernoulli log loss

For state i with k_i re-expressions out of 16:

    L_i(p) =
      -[k_i log(p) + (16-k_i) log(1-p)] / 16

Primary state-level improvement:

    Delta_i = L_i(p_baseline) - L_i(p_full)

Positive Delta means the q50-augmented model predicts better.

Primary held-out statistic:

    mean_i Delta_i

A one-sided paired model-label randomization/sign-flip test should be frozen
before fresh data.

Secondary only:

- Brier score difference;
- calibration intercept and slope;
- fixed probability-bin calibration;
- prediction-range and sharpness summaries.

## Interpretation boundary

A successful fresh validation would support:

> adding frozen q50 information improves quantitative prospective probability
> predictions beyond a frozen slow-separation/history baseline.

It would not mean the model is optimal, universally calibrated, causal, or
anthropomorphic.

## Files

- development fitter:
  `experiments/ei_basin010_calibration_dev.py`
- frozen score artifact:
  `docs/experiments/EI-BASIN-010-fixed-score-v1.json`
