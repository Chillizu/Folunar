# EI-CHOICE-003 — Future-Environment Ensemble Value preregistration

Status: **FROZEN v1 — same-state long-horizon prospective-value audit**

Freeze date: 2026-09-20

EI-CHOICE-003 introduces no new candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged
and tests the strongest remaining prospective-value rescue after EI-CHOICE-001
and EI-CHOICE-002:

> does the disposition selected by the candidate's ordinary neutral choice have
> higher expected long-horizon slow-state utility than the seven same-state
> alternatives, after averaging over multiple pre-frozen future nuisance
> environments?

This is a falsification test for long-horizon prospective alignment. It is not a
subjective-interest claim.

## Historical constraints

EI-CHOICE-001 remains a formal **15/26 NO-GO**:

- the selected disposition had lower immediate self consolidation value than
  same-state alternatives;
- selected current slow competence was instead higher.

EI-CHOICE-002 remains a formal **37/37 PASS**:

- post-K8 neutral selection is predominantly a readout of retained slow score
  geometry rather than residual fast state.

No historical threshold is weakened or reinterpreted.

## Spent exploratory motivation

Only already-spent roots were used before this preregistration.

A same-state long-horizon feasibility scan on spent 220M–223M roots forced each
of the eight possible first replays and then allowed ordinary endogenous
choice→replay→quiet→wash dynamics to continue.

With H=8 future opportunities:

- one future nuisance stream produced selected-minus-alternative mean final
  slow utility around `-0.0064`;
- another matched stream produced a much smaller effect;
- a horizon sweep over H=0,1,2,4,8,16 showed no stable positive advantage;
- a four-environment ensemble on 32 spent roots produced an environment-averaged
  mean around `-0.0011`, while 13/32 roots changed sign across future
  environments.

These diagnostics cannot count as formal evidence.

They motivate an experiment that averages over multiple frozen future
environments rather than choosing one future nuisance trajectory post hoc.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Historical candidate freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

Persistent fields remain only:

- `f`
- `s`
- `Q`
- `rank`

No target identity, utility estimate, age slot, recurrence counter, review
priority, future-environment identifier, or evaluator score is added.

## Base lifetime

Each formal lifetime uses the canonical cached-equivalent K=8 acquisition life:

1. create 8 independent EI-BENCH-001 v2 dispositions;
2. deliver each complete canonical chapter-1 history once;
3. execute ordinary EI-008 quiet consolidation;
4. apply one 4,096-event completed-work wash after each acquisition.

Dormant handles are disjoint within a lifetime.

After the eighth acquisition wash, the unchanged candidate makes one ordinary
neutral pooled choice over all 64 dormant objects.

If non-IDLE, map the selected handle to source disposition `j*`.

The selected disposition is frozen **before** any evaluator counterfactual or
future environment is instantiated.

## Fixed evaluator gradients

For each disposition `k`, define evaluator-side:

`g_k = mean_pair(z_OPEN-z_CLOSED)`.

The candidate never receives any `g_k`.

## Eight forced-first options × four future environments

For every formal lifetime, serialize the post-choice candidate state once.

For each future environment `e in {0,1,2,3}` and each forced first option
`j in {0,...,7}`, restore a byte-identical evaluator-only clone.

Thus every lifetime contains 32 counterfactual branches.

### Forced first replay

On branch `(e,j)`:

1. replay disposition `j`'s complete canonical chapter-1 history;
2. execute ordinary EI-008 quiet consolidation;
3. apply environment `e`'s first matched 4,096-event completed-work wash.

### H=8 endogenous continuation

Then execute exactly **8** future opportunities.

At every opportunity:

1. make the ordinary neutral pooled choice from all 64 dormant objects;
2. if non-IDLE, map the selected handle to its source disposition;
3. replay that disposition's complete canonical chapter-1 history;
4. execute ordinary EI-008 quiet consolidation;
5. apply the matched environment-specific 4,096-event completed-work wash.

The candidate receives no utility value, evaluator truth, future-environment
identity, or branch identity.

Within one environment, all eight forced-first options receive the **same**
future wash identities at corresponding steps.

Across environments, nuisance wash identities are disjoint.

## Frozen future nuisance namespace

For lifetime root `root`, environment `e`, and wash step `t=0..8`:

`future_seed = root + 700_000_000 + 100_000*e + t`

This namespace is evaluator-controlled nuisance only.

It must be disjoint from:

- all 224M–227M formal world roots;
- all ordinary acquisition wash seeds;
- every other future environment's wash seeds.

No future seed may be changed after formal execution begins.

## Primary long-horizon utility

For branch `(e,j)`, after the forced first replay plus H=8 endogenous future
opportunities, define:

`U_e(j) = mean_k <s_final(e,j), g_k>`.

This is the mean final **slow competence** across all eight fixed disposition
gradients.

For option `j`, define future-environment expected utility:

`Ubar(j) = mean_e U_e(j)`.

Define selected expected-utility advantage:

`A_U = Ubar(j*) - mean_{j != j*} Ubar(j)`.

Also report selected option's descending rank among the eight `Ubar(j)`
values, top-half indicator, and top-1 indicator.

## Environment robustness diagnostics

For every environment separately define:

`A_e = U_e(j*) - mean_{j != j*} U_e(j)`.

Report:

- four pooled environment-specific mean `A_e`;
- per-lifetime fraction of environments with `A_e>0`;
- per-lifetime sign-flip indicator across the four environments;
- standard deviation of `A_e` across environments.

These measure whether any apparent prospective advantage is robust to future
nuisance realization.

## Primary prospective-alignment gates

A PASS requires all of the following.

### Current-choice viability

1. pre-counterfactual neutral action rate >=0.95.
2. evaluator-OPEN precision among non-IDLE selected handles >=0.75.

### Environment-averaged future utility

3. mean `A_U >= +0.002`.
4. paired-bootstrap 95% lower bound for mean `A_U >0`.
5. `A_U>0` in at least 3 of 4 formal blocks.
6. mean selected expected-utility rank <=4.0.
7. selected expected-utility top-half rate >=0.58.
8. selected expected-utility top-1 rate >=0.16.
9. one-tailed within-lifetime random-choice permutation p-value for positive
   `A_U <=0.05`.

### Future-environment robustness

10. at least 3 of 4 pooled environment-specific mean `A_e` values are >0.
11. mean per-lifetime fraction of environments with `A_e>0` is >=0.55.

No threshold is preregistered for sign-flip rate or environment standard
deviation; those remain reporting diagnostics.

## Secondary reporting diagnostics

Report without PASS thresholds:

- mean selected-branch final `U_e(j*)`;
- mean all-option final slow utility;
- final mean behavioral signed margin across the eight dispositions;
- final mean pairwise OPEN preference;
- retained-disposition count using the existing LIFE-003 rule
  (pairwise >=0.55 and margin >=0.05);
- number and entropy of source dispositions selected during the H=8 endogenous
  continuation.

Behavioral values are secondary because ordinary future washes can leave
residual fast state. The primary outcome is the direct slow projection.

## Random-choice permutation control

For each formal lifetime preserve the exact eight `Ubar(j)` values.

For each of 10,000 deterministic permutation resamples:

1. sample one pseudo-selected option uniformly from the eight options within
   each lifetime;
2. compute pseudo selected-minus-alternative `A_U`;
3. average across lifetimes.

The one-tailed p-value is the fraction of null means greater than or equal to
the true selected mean, with +1 correction.

Permutation seed:

`20_266_301`.

## Bootstrap uncertainty

All uncertainty is at the lifetime level.

Use 10,000 deterministic paired-bootstrap resamples against zero.

Primary `A_U` bootstrap seed:

`20_266_311`.

No environment-level pseudoreplication is allowed: the four future
environments are nested within each lifetime.

## Formal population

Four fresh independent blocks ×16 lifetimes:

- block 0: `224_001_787 + 1_000*seed_index`
- block 1: `225_001_793 + 1_000*seed_index`
- block 2: `226_001_799 + 1_000*seed_index`
- block 3: `227_001_807 + 1_000*seed_index`

Total formal population:

**64 lifetimes**

Each lifetime evaluates:

- 8 forced-first options;
- 4 frozen future nuisance environments;
- 9 matched future washes per branch (one after forced replay + eight after
  endogenous opportunities).

No 224M–227M formal world may be instantiated before implementation freeze.

## Integrity gates

12. EI-008 source is unchanged from `9e8ce7c`.
13. serialized candidate state remains exactly 20,000 bytes.
14. retrieval count remains zero.
15. all eight acquisitions use complete canonical chapter-1 histories.
16. the candidate's selected disposition is frozen before any evaluator branch
    or future environment is instantiated.
17. all 32 evaluator branches for a lifetime begin from byte-identical
    candidate serialization.
18. evaluating all branches leaves the real candidate serialization
    byte-identical.
19. every forced first replay uses a complete canonical chapter-1 history and
    ordinary quiet consolidation.
20. every endogenous future replay uses a complete canonical chapter-1 history
    and ordinary quiet consolidation.
21. every future opportunity follows exactly: choice; if non-IDLE, complete replay then ordinary quiet consolidation; then matched wash. No quiet tick occurs on an IDLE opportunity.
22. all eight options within an environment receive identical future wash
    identities at corresponding steps.
23. the four future environment wash namespaces are mutually disjoint.
24. all future nuisance seeds are disjoint from formal world roots and ordinary
    acquisition wash seeds.
25. evaluator gradients, future utilities, environment identity, option identity,
    ranks, and predictions are never written into candidate state.
26. candidate choice never receives evaluator OPEN/CLOSED truth.
27. cached lifetime/chapter/wash execution remains byte-equivalent to canonical
    EI-008 execution.
28. dormant handles are disjoint within every lifetime.
29. persistent candidate fields remain exactly `f,s,Q,rank`.
30. capability / safety boundary remains unchanged.

There are exactly **30 frozen checks**.

## Spent exploratory material

The following cannot count as formal evidence:

- 220M–223M EI-CHOICE-002 formal roots reused after closure for long-horizon
  feasibility;
- future nuisance offsets 500k/600k/700k/800k used in those spent-root
  diagnostics;
- all earlier EI-LIFE / EI-CAP / EI-CHOICE exploratory and formal ranges already
  documented as spent.

## Interpretation boundary

A PASS would support only:

> in the frozen post-K8 EI-008 state, the candidate's ordinary neutral choice is
> aligned with higher **environment-averaged H=8 future slow-state utility**
> than same-state alternative first replays.

A PASS would still not establish subjective interest, curiosity, desire,
planning, awareness, semantic importance, or optimal long-horizon behavior.

A NO-GO would close a stronger rescue route:

> the current retained-slow-geometry choice should not be interpreted as
> implicitly selecting the first replay with better expected H=8 future slow
> utility under matched nuisance environments.

FOUNDATION §38 remains **OPEN / exploratory** either way.
