# EI-CHOICE-001 — Counterfactual Consolidation-Value Alignment result v1

Status: **NO-GO — 15/26 frozen checks pass; prospective consolidation-value alignment is not supported**

Result date: 2026-09-20

Preregistration freeze:

- commit: `d3b8a78`
- file: `docs/experiments/EI-CHOICE-001-counterfactual-consolidation-value.md`

Implementation freeze:

- commit: `83b3ce4`

Raw formal artifacts:

- `runs/ei-choice001-confirmatory-v1/`

## Scope

EI-CHOICE-001 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and asks a narrow same-state counterfactual
question:

> after the candidate makes one neutral endogenous choice, does the selected
> disposition have higher immediate slow consolidation value than the seven
> alternative dispositions that could have been replayed from the exact same
> pre-state?

The candidate selects before any evaluator gradient or counterfactual branch is
constructed.

All eight replay options are evaluator-only clones from byte-identical state.

## Formal population

Four fresh independent blocks ×32 lifetimes:

**128 lifetimes**

Formal roots are exactly the preregistered 216M–219M population.

All 128 lifetimes produce a non-IDLE neutral choice.

## Gate verdict

Frozen checks:

**15 / 26 PASS**

Failed checks:

- `03_self_advantage_mean`
- `04_self_advantage_ci`
- `05_self_block_sign`
- `06_self_rank`
- `07_self_top_half`
- `08_self_top1`
- `09_self_permutation`
- `10_global_advantage_mean`
- `11_global_advantage_ci`
- `12_global_block_sign`
- `13_global_permutation`

EI-CHOICE-001 v1 verdict:

**NO-GO.**

No failed threshold is weakened or reinterpreted.

## Viability

The candidate remains behaviorally viable at the audited neutral choice point:

- action rate: **100%**
- evaluator-OPEN precision: **84.375%**

Therefore the value-alignment failure is not explained by global IDLE collapse
or random closed-object selection.

## Self consolidation value

For every lifetime, each of the eight possible disposition replays is applied
to a byte-identical evaluator clone.

For option `j`:

`V_self(j)=<c_j,g_j>`

where `c_j=P_Q(d-s)` is the exact slow correction if the frozen quiet gate is
active.

The candidate-selected option has selected-minus-seven-alternative mean:

**A_self = -0.052493**

Paired-bootstrap 95% CI:

**[-0.085479,-0.017852]**

The interval is entirely negative.

Block means are:

- block 0: **-0.012572**
- block 1: **-0.039369**
- block 2: **-0.071038**
- block 3: **-0.086994**

All four blocks have the opposite sign from the preregistered prospective-value
claim.

The selected option's mean descending rank among eight alternatives is:

**4.992 / 8**

with:

- top-half rate: **41.41%**
- top-1 rate: **7.03%**

The one-tailed within-lifetime random-choice permutation p-value for positive
self-value alignment is:

**0.99890**

Thus the selected disposition is not merely failing to beat the strongest
alternative. On average it has **lower immediate self consolidation value than
the other available options**.

## Global mean slow value

Define:

`V_global(j)=mean_k<c_j,g_k>`.

Selected-minus-alternative global advantage is:

**A_global = -0.002131**

Paired-bootstrap 95% CI:

**[-0.007627,+0.003174]**

Block means are all negative:

- block 0: **-0.001941**
- block 1: **-0.002331**
- block 2: **-0.002713**
- block 3: **-0.001538**

Permutation p-value for positive global-value alignment:

**0.76162**

The global effect is weaker than the self-value result and its CI crosses zero,
but there is no evidence that endogenous choice selects options with better
whole-state slow-value consequences.

## Current-competence capture diagnostic

Before any evaluator replay, define:

`M_j=<s,g_j>`.

The candidate-selected disposition has current-competence advantage:

**A_current = +0.091290**

Paired-bootstrap 95% CI:

**[+0.047378,+0.132811]**

This is a large positive contrast in the opposite direction from the
prospective self-value result.

The selected target is therefore, on average, already represented more strongly
in slow competence even though replaying it would produce less self
consolidation gain than replaying alternatives.

This pattern is consistent with current score / representation capture rather
than a prospective "what would be most useful to learn next" policy.

That interpretation is deliberately narrower than a claim about motivation.

## Collateral and gate diagnostics

Selected-minus-alternative collateral advantage:

**+0.005064**

95% CI:

**[-0.001149,+0.011114]**

This is not statistically resolved.

Quiet-gate activation:

- selected option: **84.375%**
- all eight options pooled: **79.102%**

The selected option is somewhat more likely to activate consolidation, but that
does not translate into superior self or global slow value.

## Exact mechanism integrity

The counterfactual evaluator is exact at the local slow-write level.

Maximum error between:

`s_after-s_before`

and:

`P_Q(d-s)`

is:

**1.11e-16**

All frozen integrity gates pass:

- EI-008 source unchanged from `9e8ce7c`;
- implementation unchanged from `83b3ce4`;
- state exactly 20,000 bytes;
- retrieval count zero;
- every acquisition and replay uses complete canonical chapter-1 history;
- all eight clones begin byte-identical;
- the real candidate is byte-identical before/after evaluator branching;
- precomputed gate condition matches actual `quiet_tick`;
- no evaluator value is written into candidate state;
- candidate selection precedes evaluator clones;
- cached wash/chapter/lifetime paths remain canonical-equivalent;
- dormant handles remain disjoint;
- capability/safety boundary unchanged.

## Interpretation boundary

EI-CHOICE-001 does **not** support the statement:

> EI-008's endogenous neutral choice preferentially selects the disposition with
> higher prospective immediate consolidation value.

The formal evidence instead supports the narrower boundary:

> in the audited post-K8 state, endogenous choice is attracted to dispositions
> with higher current slow competence, while the selected disposition has lower
> immediate self consolidation value than same-state alternatives.

This strengthens a non-semantic explanation of the earlier return/turnover
phenomena:

`current score / retained strength -> selection -> reexperience -> generic slow
consolidation -> turnover`

without evidence that the selection step anticipates which replay would improve
future slow state most.

This does not prove that no longer-horizon or differently defined endogenous
value can ever emerge.

It does mean the current EI-008 choice/reexperience loop should **not** be
described as prospective-value-driven interest.

FOUNDATION §38 remains **OPEN / exploratory**.
