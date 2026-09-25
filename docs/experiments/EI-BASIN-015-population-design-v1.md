# EI-BASIN-015 eligibility-only population design v1

Status: **POPULATION DESIGN / NO FRESH OUTCOME OPENED**

EI-BASIN-014 is formally closed as **INCONCLUSIVE**.

The only reason for the inconclusive verdict was the frozen population balance
gate:

- total eligible states: 49 >= 48
- block counts: 9 / 9 / 16 / 15
- required: >=10 eligible states in every block

EI-BASIN-015 population design uses only the observed **eligibility yield** from
EI-BASIN-014.

No EI-BASIN-014 outcome rate, treatment effect, discordance count, or p-value
is used for sample-size design.

## Frozen eligibility basis

EI-BASIN-014 used 32 worlds/block.

Observed calibration-eligible counts:

- block 0: 9 / 32 = **0.28125**
- block 1: 9 / 32 = **0.28125**
- block 2: 16 / 32 = **0.50000**
- block 3: 15 / 32 = **0.46875**

Worst observed block yield:

    p_hat_worst = **0.28125**

For conservative planning, use the exact one-sided 90% Clopper-Pearson lower
bound from 9 eligible out of 32:

    p_lower_90 = **0.1774169229**

This lower bound is used only for feasibility planning.

## Formal population gate retained unchanged

EI-BASIN-015 keeps the same causal-state population requirement:

- at least **48** eligible states total
- at least **10** eligible states in every block

No outcome-based power target is used.

## Two-stage fresh accrual

### Stage 1

Open exactly:

    **64 worlds/block**

Total:

    **256 worlds**

During Stage 1, run only:

- natural dormant-state discovery
- boundary-calibration axis selection
- calibration eligibility gate

Do **not** generate, read, cache, summarize, or inspect any outcome-future
seed or behavioral outcome.

After all Stage-1 eligibility is complete, evaluate only the frozen formal
population gate.

If both conditions already pass:

- >=48 total eligible
- >=10 eligible in every block

then freeze the Stage-1 population and stop accrual.

Only after that freeze may the outcome bank be opened.

At the observed worst EI-BASIN-014 yield p=0.28125:

- P(single block gets >=10 eligible from 64) = **0.993652**
- approximate independent four-block joint probability = **0.974849**

At the conservative exact 90% lower-bound yield p=0.177417:

- P(single block >=10) = **0.720230**
- four-block joint probability = **0.269082**

Thus Stage 1 is efficient under the observed yield but is not relied upon as
the final robustness guarantee.

### Stage 2

If and only if Stage 1 fails the frozen formal population gate, open exactly
an additional:

    **48 worlds/block**

giving a final maximum of:

    **112 worlds/block**

Total maximum fresh population:

    **448 worlds**

Again, Stage 2 performs only discovery + calibration eligibility until the
final population is frozen.

No outcome seeds may be opened between Stage 1 and Stage 2.

At observed worst-block yield p=0.28125:

- P(single block >=10 from 112) = **0.99999987**
- four-block joint probability = **0.99999948**

At conservative p_lower_90=0.177417:

- P(single block >=10 from 112) = **0.997190**
- four-block joint probability = **0.988808**

This provides substantial margin against a repeat of EI-BASIN-014's 9/9
block-balance failure.

## Accrual stopping rule

The stopping rule is frozen prospectively:

1. run Stage 1 eligibility only
2. if the formal gate passes, stop at 64 worlds/block
3. otherwise open all four Stage-2 blocks to 112 worlds/block
4. after Stage 2, freeze the population regardless of whether the gate passes
5. only then may outcome generation begin

The decision to stop or continue uses **eligibility only**.

It never uses:

- risk-arm outcome rate
- safe-arm outcome rate
- causal Delta
- environment discordance
- q50 outcome association
- any outcome-bank information

## Why all four blocks expand together

If Stage 2 is required, every block expands from 64 to 112 worlds.

This avoids post-hoc unequal block accrual driven by which block happened to
miss the Stage-1 threshold.

It also keeps the fresh root plan simple and fully auditable.

## Causal mechanism retained unchanged

EI-BASIN-015 should otherwise copy EI-BASIN-014 exactly:

- +/-15-degree invariant-preserving slow rotation
- frozen canonical axis family
- boundary coordinate B
- 16-context calibration bank
- choose axis maximizing calibration mean R_B contrast
- risk = lower calibration mean B
- safe = higher calibration mean B
- require R_B >=0.030
- require >=14/16 calibration contexts with positive contrast
- q50 excluded from selection / eligibility / labeling / verdict
- 16 outcome environments
- 4-step outcome horizon
- matched future seeds across risk/safe arms
- state-level causal Delta = rate_risk - rate_safe
- 100,000 one-sided state-level sign flips

Only the fresh population accrual plan changes.

## Interpretation boundary

This design is not a reanalysis or rescue of EI-BASIN-014.

EI-BASIN-014 remains permanently INCONCLUSIVE.

EI-BASIN-015, if preregistered, must use:

- new roots
- new discovery namespace
- new calibration namespace
- new outcome namespace
- a new permutation seed

and must be treated as an independent prospective confirmation.

## File

- population design runner:
  `experiments/ei_basin015_population_design.py`
