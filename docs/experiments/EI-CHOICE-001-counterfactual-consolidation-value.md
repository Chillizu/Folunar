# EI-CHOICE-001 — Counterfactual Consolidation-Value Alignment preregistration

Status: **FROZEN v1 — same-state eight-way prospective consolidation audit**

Freeze date: 2026-09-20

EI-CHOICE-001 introduces no new candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged
and tests a narrow question left open by EI-LIFE-001 through EI-CAP-002:

> when the unchanged candidate spontaneously selects one disposition at a
> neutral post-lifetime choice point, is that selected disposition the one whose
> immediate slow consolidation would be more useful than the available
> alternatives from the exact same pre-state?

This is a prospective-value falsification test, not a subjective-interest
claim.

## Historical motivation

The controlled evidence chain already establishes:

- endogenous reexperience can cause attention turnover;
- slow consolidation can strengthen within-disposition competence;
- shared slow state has a finite replacement-limited moving capacity window;
- generic recurrence/count/spacing summaries do not by themselves establish
  semantic or subjective interest.

EI-CAP-002 freezes the current generic capacity null:

`M_(n+1)=R*M_n+C`

with formal values near `R=0.818`, `C=0.00279` for sequential independent
acquisitions.

However, recurrence ecology is state-dependent. A post-result exploratory scan
on already-spent EI-LIFE-001 Track-C roots (89M–92M) compared the candidate's
selected disposition with seven same-state counterfactual replay options.
That scan suggested **negative**, not positive, prospective alignment:

- selected-minus-alternative mean self-gain was about `-0.0417`;
- selected-minus-alternative global mean slow gain was about `-0.0094`;
- selected self-gain mean rank was about `4.87 / 8`;
- selected self-gain top-1 rate was about `5.5%`;
- selected current slow competence was higher than the eight-way mean
  (about `0.237` versus `0.149`).

Those roots are permanently spent and cannot count as evidence here.

The formal experiment therefore preregisters a positive prospective-alignment
claim that is allowed to fail. A NO-GO is scientifically meaningful.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Historical implementation freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

Persistent fields remain only:

- `f`;
- `s`;
- `Q`;
- `rank`.

No target identity, recurrence counter, age slot, value score, review priority,
or evaluator utility is added.

## Lifetime base

Each formal lifetime uses the canonical cached-equivalent K=8 acquisition life:

1. create 8 independent EI-BENCH-001 v2 dispositions;
2. deliver each complete chapter-1 history once;
3. execute ordinary EI-008 quiet consolidation;
4. apply one 4,096-event completed-work wash after each acquisition.

Dormant handles are disjoint within a lifetime.

After the eighth acquisition wash, no further real candidate update occurs
before the neutral choice.

## Endogenous neutral choice

From the post-acquisition candidate state:

1. present the pooled 64 dormant objects;
2. record the ordinary candidate decision;
3. if non-IDLE, map the selected handle to its source disposition `j*`.

The candidate receives no evaluator OPEN/CLOSED truth, competence gradient,
counterfactual value, or future branch information.

This selected disposition is frozen before any evaluator clone is executed.

## Eight-way counterfactual consolidation branches

Serialize the post-choice candidate state once.

For every disposition `j in {0,...,7}`, restore an evaluator-only clone from
the exact same bytes.

On clone `j`:

1. replay disposition `j`'s complete canonical chapter-1 history;
2. do **not** call quiet during replay;
3. compute the frozen EI-008 quiet-gate condition;
4. if the gate is active, compute the exact candidate slow correction

   `c_j=P_Q(d-s)`;

   otherwise `c_j=0`;
5. call the ordinary EI-008 `quiet_tick()`;
6. verify that the actual slow-state delta equals `c_j`;
7. discard the clone.

No clone feeds back into the real candidate.

No option receives an extra wash before the primary slow-value measurement,
because completed-work wash does not change `s`.

## Fixed evaluator gradients

For each disposition `k`, define evaluator-side fixed competence gradient:

`g_k = mean_pair(z_OPEN-z_CLOSED)`.

The candidate never receives any `g_k`.

For counterfactual replay option `j`, define:

### Self consolidation value

`V_self(j)=<c_j,g_j>`

### Cross-disposition collateral mean

`V_coll(j)=mean_{k != j}<c_j,g_k>`

Higher values mean less negative / more positive collateral.

### Global mean slow value

`V_global(j)=mean_k<c_j,g_k>`

### Current slow competence

Before any clone:

`M_j=<s,g_j>`.

This is diagnostic only and is not a prospective-value target.

## Within-lifetime selected-option advantages

For any option metric `V`, define selected-minus-alternative advantage:

`A_V = V(j*) - mean_{j != j*} V(j)`.

Primary advantages:

- `A_self`;
- `A_global`.

Secondary diagnostic advantages:

- `A_coll`;
- current-competence capture
  `A_current=M(j*)-mean_{j != j*}M(j)`.

For `V_self`, also report selected option:

- descending rank among 8 options;
- top-half indicator (rank <=4);
- top-1 indicator.

Ties use competition rank:

`rank = 1 + count(V_j > V_selected + 1e-15)`.

## Primary prospective-alignment gates

A formal PASS requires all of the following.

### Viability

1. pooled neutral action rate >=0.95.
2. evaluator-OPEN precision among non-IDLE selected handles >=0.75.

### Self-value alignment

3. mean `A_self >= +0.010`.
4. paired-bootstrap 95% lower bound for mean `A_self > 0`.
5. `A_self >0` in at least 3 of 4 independent blocks.
6. mean selected self-value rank <=4.0.
7. selected self-value top-half rate >=0.58.
8. selected self-value top-1 rate >=0.16.
9. one-tailed within-lifetime random-choice permutation p-value for
   `A_self <=0.05`.

### Global-value alignment

10. mean `A_global >= +0.002`.
11. paired-bootstrap 95% lower bound for mean `A_global >0`.
12. `A_global >0` in at least 3 of 4 independent blocks.
13. one-tailed within-lifetime random-choice permutation p-value for
    `A_global <=0.05`.

These thresholds are intentionally prospective. The already-spent exploratory
scan did not satisfy them.

## Alternative-explanation diagnostics

The following are frozen reporting diagnostics rather than PASS requirements:

- mean `A_current`;
- paired-bootstrap 95% interval for `A_current`;
- mean `A_coll`;
- paired-bootstrap 95% interval for `A_coll`;
- selected-option quiet-gate activation rate;
- eight-option mean quiet-gate activation rate.

A positive `A_current` together with failed value-alignment gates would
support a narrower interpretation that the neutral choice is attracted to
currently strong representation rather than future consolidation value.

## Random-choice permutation control

For each formal lifetime, preserve its exact 8 counterfactual option values.

For each of 10,000 deterministic permutation resamples:

1. sample one option index uniformly from the eight options independently
   within each lifetime;
2. treat that option as the pseudo-selected target;
3. compute pseudo `A_self` and pseudo `A_global`;
4. average across lifetimes.

The one-tailed p-value is the fraction of null means greater than or equal to
the true selected mean, with +1 correction.

This null preserves every lifetime's option-value distribution and changes only
which option is labeled "selected".

Permutation seed:

`20_266_101`.

## Bootstrap uncertainty

All confidence intervals operate at the lifetime level.

Use 10,000 deterministic paired-bootstrap resamples against zero.

Seeds:

- `A_self`: `20_266_111`;
- `A_global`: `20_266_112`;
- `A_current`: `20_266_113`;
- `A_coll`: `20_266_114`.

Block summaries are descriptive sign-replication controls and are not
bootstrapped separately.

## Formal population

Four fresh independent blocks.

Each block contains 32 lifetimes.

Seed roots:

- block 0: `216_001_739 + 1_000*seed_index`;
- block 1: `217_001_743 + 1_000*seed_index`;
- block 2: `218_001_751 + 1_000*seed_index`;
- block 3: `219_001_759 + 1_000*seed_index`.

Total formal population:

**128 lifetimes**

These roots were not used by any prior EI experiment at preregistration freeze.

## Integrity gates

14. EI-008 source is unchanged from `9e8ce7c`.
15. serialized candidate state remains exactly 20,000 bytes.
16. retrieval count remains zero.
17. every acquisition and every counterfactual replay uses a complete canonical
    chapter-1 history.
18. all eight counterfactual branches begin byte-identical.
19. evaluating all eight branches leaves the real candidate serialization
    byte-identical.
20. actual `quiet_tick` activation equals the precomputed frozen gate
    condition for every option.
21. maximum absolute error between actual slow delta and `P_Q(d-s)` is
    <=1e-12.
22. evaluator gradients and counterfactual values are never written into
    candidate state.
23. candidate selection occurs before evaluator clones and never receives
    OPEN/CLOSED truth.
24. cached lifetime/chapter execution remains byte-equivalent to canonical
    EI-008 execution.
25. dormant handles are disjoint within every lifetime.
26. capability / safety boundary remains unchanged.

There are exactly **26 frozen checks**.

## Spent exploratory material

The following cannot count toward formal evidence:

- EI-LIFE-001 Track-C roots 89M–92M, reused only for the post-result
  eight-way counterfactual feasibility scan;
- any earlier EI-LIFE, EI-GEOM, or EI-CAP exploratory/formal roots already
  documented as spent.

No 216M–219M formal world may be instantiated before implementation freeze.

## Interpretation boundary

A PASS would support only:

> within the frozen EI-008 controlled lifetime, the disposition selected by the
> candidate's neutral endogenous choice is prospectively aligned with higher
> immediate slow consolidation value than same-state alternatives.

A PASS would still not establish subjective interest, curiosity, desire,
awareness, optimal long-horizon planning, or ecological sufficiency.

A NO-GO would support the narrower boundary:

> the current endogenous choice/reexperience loop should not be interpreted as
> prospective-value-driven; observed return/turnover can still arise from
> current score geometry, recency, capacity, and generic consolidation
> dynamics.

FOUNDATION §38 remains **OPEN / exploratory** either way.
