# EI-BASIN-015 natural observational scope/sufficiency diagnostic v1

Status: **SPENT DIAGNOSTIC ONLY / EI-BASIN-015 SUPPORT UNCHANGED**

This diagnostic asks whether the owner-boundary coordinate remains useful on
the original untreated dormant slow pair, rather than only as an intervention
selection coordinate.

## Population

Use the frozen EI-BASIN-015 Stage-1 population:

- worlds: **256**
- naturally arising dormant states: **192**
- q50-eligible natural states: **192 / 192**
- block counts: **46 / 52 / 48 / 46**

No state is excluded from the q50 vs boundary comparison.

## Untreated natural coordinate

For each natural dormant state and each of the frozen 16 EI-BASIN-015
calibration contexts, compute:

    B(S,e) = weaker-branch signed distance to the strongest different-owner
             decision boundary

without rotating or otherwise intervening on the slow pair.

Define:

    B_nat = mean_e B(S,e)

Lower B_nat means the natural dormant pair is, on average, closer to or beyond
a different-owner decision boundary under the calibration context ensemble.

## Natural observational outcome

The untreated dormant pair is restored exactly and evaluated on the frozen
EI-BASIN-015 outcome namespace:

- 16 matched natural future environments
- 4-step horizon
- shared washes within the pair
- ordinary same-owner chapters
- first owner divergence = re-expression

The calibration and outcome namespaces are seed-disjoint.

## Rank association

Natural boundary mean versus future re-expression rate:

    Spearman rho = **-0.65798**

Natural boundary minimum versus future re-expression:

    rho = **-0.54998**

Canonical q50 versus future re-expression:

    rho = **-0.40449**

Thus B_nat has substantially stronger monotonic association with untreated
future re-expression than q50 on the same 192-state population.

## Fixed model family

Baseline controls are inherited from EI-BASIN-009/010:

- log(slow separation)
- discovery step
- prior owner-divergent step count

Four binomial probability models are compared:

1. baseline
2. baseline + log(q50)
3. baseline + B_nat
4. baseline + log(q50) + B_nat

Models are evaluated with leave-one-block-out cross-validation.

Every held-out block is scored only by a model fitted on the other three
blocks.

## Leave-one-block-out proper scoring

Mean state log loss:

- baseline: **0.60376**
- +q50: **0.56411**
- +B_nat: **0.47546**
- +q50+B_nat: **0.47654**

Mean Brier score:

- baseline: **0.21124**
- +q50: **0.19047**
- +B_nat: **0.15691**
- +q50+B_nat: **0.15697**

Lower is better.

## Paired CV improvements

### q50 over baseline

Mean log-loss improvement:

    **+0.03965**

Bootstrap95:

    **[+0.00816, +0.07110]**

Mean Brier improvement:

    **+0.02077**

Bootstrap95:

    **[+0.00844, +0.03360]**

q50 therefore reproduces its prior predictive value on this spent population.

### B_nat over baseline

Mean log-loss improvement:

    **+0.12830**

Bootstrap95:

    **[+0.08254, +0.17328]**

Mean Brier improvement:

    **+0.05433**

Bootstrap95:

    **[+0.03540, +0.07318]**

B_nat improves proper scoring much more strongly than q50.

### Combination over q50

Mean log-loss improvement:

    **+0.08757**

Bootstrap95:

    **[+0.04940, +0.12365]**

Mean Brier improvement:

    **+0.03350**

Bootstrap95:

    **[+0.01801, +0.04815]**

Boundary geometry therefore contains substantial predictive information beyond
q50.

### Combination over B_nat

Mean log-loss improvement:

    **-0.00108**

Bootstrap95:

    **[-0.00587, +0.00362]**

Mean Brier improvement:

    **-0.000054**

Bootstrap95:

    **[-0.00188, +0.00184]**

No incremental q50 value is detectable once B_nat is present in this spent
leave-one-block-out analysis.

## Coverage advantage

B_nat is defined for all 192 natural dormant states.

On all 192 states, boundary over baseline yields:

- log-loss improvement: **+0.12830**
- bootstrap95: **[+0.08139, +0.17292]**
- Brier improvement: **+0.05433**
- bootstrap95: **[+0.03497, +0.07311]**

q50 also happens to be eligible for all 192 states here, so the direct
comparison is not driven by missing-q50 coverage.

## Interpretation

This diagnostic extends the EI-BASIN-015 causal result into the untreated
natural regime.

The strongest spent-state reading is:

> owner-boundary placement is not merely useful for choosing an artificial
> slow rotation; the same local geometry strongly predicts natural future
> re-expression of an untouched dormant slow pair.

Furthermore:

> on this spent population, B_nat captures essentially all predictive value
> provided by q50 under the tested linear-logistic model family, while q50 does
> not show detectable incremental value once B_nat is included.

This is **not yet a fresh sufficiency validation**.

The fixed model family was developed after seeing EI-BASIN-015 data.

## Frozen candidate models for fresh validation

The four full-data spent models have been serialized to:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

They must not be refit on a future EI-BASIN-016 validation population.

## Recommended fresh question

A fresh observational validation should ask two distinct questions:

1. **Boundary superiority**:
   does the frozen boundary model achieve lower proper scoring loss than the
   frozen q50 model?

2. **q50 incremental value after boundary geometry**:
   does the frozen combo model improve proper scoring over the frozen
   boundary-only model?

The first can establish prospective superiority of the local boundary
coordinate over q50.

The second should be interpreted conservatively: failure to improve would be
evidence of no detected incremental q50 value under this model family, not a
mathematical proof of universal sufficiency.

## Files

- diagnostic runner:
  `experiments/ei_basin015_natural_observational_scope.py`
- raw diagnostic:
  `runs/ei-basin015-boundary-coordinate-heldout-v1/natural_observational_scope_v1.json`
- frozen model artifact:
  `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
