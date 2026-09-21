# EI-CHOICE-003 — Future-Environment Ensemble Value result v1

Status: **NO-GO — 24/30 frozen checks pass; stable H=8 prospective value alignment is not supported**

Result date: 2026-09-21

Preregistration freeze:

- commit: `f6ffa88`
- file: `docs/experiments/EI-CHOICE-003-future-environment-ensemble-value.md`

Implementation freeze:

- commit: `8d36b2f`

Raw formal artifacts:

- `runs/ei-choice003-confirmatory-v1/`

## Scope

EI-CHOICE-003 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests the remaining long-horizon
prospective-value rescue after EI-CHOICE-001 and EI-CHOICE-002.

The candidate first makes its ordinary post-K8 neutral choice. Only after that
choice is frozen, the evaluator creates eight same-state forced-first replay
options under four pre-frozen future nuisance environments. Every branch then
runs exactly eight ordinary endogenous choice → complete replay → quiet
consolidation → matched completed-work wash opportunities.

Primary utility is evaluator-only final mean slow competence across the eight
fixed disposition gradients.

## Formal population

Four fresh independent blocks ×16 lifetimes:

**64 lifetimes**

Each lifetime contains:

- 8 forced-first options;
- 4 future nuisance environments;
- 32 byte-identical counterfactual branches;
- one forced first replay plus H=8 endogenous future opportunities per branch.

Formal roots are exactly the preregistered 224M–227M population.

The manifest is bound to implementation freeze:

`8d36b2f26aa003e2abd0b8b1f0daf905b586b48c`.

## Gate verdict

Frozen checks:

**24 / 30 PASS**

Failed checks:

- `04_expected_advantage_ci`
- `06_expected_rank`
- `07_expected_top_half`
- `08_expected_top1`
- `09_expected_permutation`
- `11_environment_positive_fraction`

EI-CHOICE-003 v1 verdict:

**NO-GO.**

No failed threshold is weakened or reinterpreted.

## Viability

The ordinary pre-counterfactual candidate remains active:

- neutral action rate: **100%**
- selected-handle evaluator-OPEN precision: **85.94%**

The prospective-value failure is therefore not caused by global behavioral
collapse.

## Environment-averaged H=8 future utility

For each forced-first option `j`, the evaluator averages final slow utility
across four frozen future environments and then compares the candidate-selected
option with the seven alternatives.

Mean selected-minus-alternative expected utility:

**+0.002188**

This narrowly passes the preregistered point-estimate threshold of +0.002.

However the lifetime-level paired-bootstrap 95% interval is:

**[-0.002560,+0.007674]**

and crosses zero.

Block means are:

- block 0: **+0.001770**
- block 1: **+0.004390**
- block 2: **-0.001506**
- block 3: **+0.004099**

Three of four blocks are positive, so the frozen block-sign guard passes.

The selected option's mean descending expected-utility rank is:

**4.547 / 8**

with:

- top-half rate: **46.88%**
- top-1 rate: **7.81%**

The one-tailed within-lifetime random-choice permutation p-value is:

**0.25067**

Thus the small positive pooled mean is not accompanied by a reliably superior
within-lifetime option ranking.

## Future-environment robustness

Pooled selected-minus-alternative mean advantage is positive in all four frozen
future environments:

- environment 0: **+0.003830**
- environment 1: **+0.001534**
- environment 2: **+0.000974**
- environment 3: **+0.002414**

This passes the preregistered pooled environment-sign guard.

But the stronger lifetime-level robustness check fails.

Mean fraction of environments with positive selected advantage:

**48.44%**

versus the frozen requirement of at least 55%.

Per-lifetime sign-flip rate across the four environments is also:

**48.44%**

and mean within-lifetime standard deviation of environment-specific advantage is:

**0.01083**

Therefore almost half of formal lifetimes change the sign of the selected
option's future advantage when only the matched future nuisance realization is
changed.

## Secondary final-state diagnostics

Across selected branches and environments:

- selected final mean slow competence: **0.14002**
- all-option final mean slow competence: **0.13811**
- selected final mean behavioral margin: **0.14507**
- selected final mean pairwise OPEN: **65.91%**
- selected final retained-disposition count: **4.281 / 8**
- selected future unique dispositions visited: **1.805**
- selected future selection entropy: **0.501 bits**

These are reporting diagnostics only and do not rescue the failed primary
alignment checks.

## Integrity

All 19 frozen integrity/capability checks pass:

- EI-008 source unchanged from `9e8ce7c`;
- implementation unchanged from `8d36b2f`;
- state remains exactly 20,000 bytes;
- retrieval count remains zero;
- complete canonical acquisition and replay histories are used throughout;
- the endogenous initial choice occurs before all evaluator branches;
- all 32 branches per lifetime begin from byte-identical candidate state;
- the real candidate serialization remains unchanged;
- forced and endogenous replay order matches the frozen contract;
- option-matched washes are identical within environment;
- all four future wash namespaces are mutually disjoint;
- future nuisance seeds are disjoint from formal roots and acquisition washes;
- evaluator gradients, utility, option identity, environment identity, and
  ranks are absent from candidate state;
- evaluator OPEN/CLOSED truth is not candidate input;
- cached wash/chapter/lifetime execution remains canonical-equivalent;
- dormant handles remain disjoint;
- persistent fields remain only `f,s,Q,rank`;
- capability/safety boundary is unchanged.

## Interpretation boundary

EI-CHOICE-003 does **not** support the claim:

> the post-K8 neutral choice reliably selects the first replay with higher
> environment-averaged H=8 future slow-state utility.

The result is deliberately more nuanced than a simple negative mean.

There is a small positive pooled point estimate and all four pooled future
environment means are positive. But the effect is not statistically resolved at
the lifetime level, does not produce better expected-utility ranks, is not
significant against within-lifetime random choice, and changes sign across
future nuisance environments in nearly half of lifetimes.

The strongest defensible boundary is therefore:

> any long-horizon prospective-value alignment in the current EI-008 choice loop
> is too weak and environment-sensitive to distinguish from matched
> counterfactual variation under the frozen H=8 test.

Combined with EI-CHOICE-001 and EI-CHOICE-002, the supported controlled account
remains:

`retained slow score geometry -> current neutral selection -> reexperience ->
generic consolidation / capacity dynamics`

without evidence that the selection step reliably anticipates either immediate
or H=8 future replay utility.

This does not prove that every possible longer-horizon value definition is
absent. It does close this preregistered H=8 environment-ensemble rescue route.

FOUNDATION §38 remains **OPEN / exploratory**.
