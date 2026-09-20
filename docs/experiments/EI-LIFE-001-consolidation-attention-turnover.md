# EI-LIFE-001 — Consolidation-Induced Attention Turnover preregistration

Status: **FROZEN v1 — lifetime-dynamics mechanism audit**

Freeze date: 2026-09-20

EI-LIFE-001 is not a new candidate model.

It audits a lifetime-level consequence of the already frozen EI-008 dynamics.

No EI-008 representation, state law, threshold, readout rule, or update law may
change.

## Scientific question

After an EI-008 agent has acquired several independent dispositions, a neutral
free-choice opportunity may reactivate one of them.

If that selected disposition is then genuinely re-experienced, which part of
the frozen EI-008 state update causes attention to turn over toward other
dispositions?

The narrow hypothesis is:

> slow consolidation improves within-disposition OPEN-vs-CLOSED competence
> while reducing the selected disposition's subsequent global attention
> advantage.

This is a mechanistic claim about shared state dynamics.

It is not a claim about subjective satiation, boredom, desire, curiosity, or
human-like motivation.

## Frozen lifetime setup

Each formal lifetime contains:

- K = 8 independent EI-BENCH-001 v2 worlds;
- one chapter-1 acquisition per world;
- one 4,096-event completed-work wash after every acquisition;
- one shared EI-008 state;
- no object/disposition IDs in candidate state;
- no explicit review schedule;
- no target-priority variable.

After all eight dispositions are acquired, the 64 dormant objects are presented
together in one neutral free-choice pool.

The EI-008 readout is unchanged.

## Frozen first-reactivation decomposition

From one byte-identical post-lifetime state:

1. let EI-008 choose one dormant object from the 64-object pool;
2. identify the evaluator disposition that owns that selected object;
3. construct four readout-equivalent branches from the exact same pre-state.

### Readonly branch

- no structured re-experience;
- proceed directly to the matched 4,096-event completed-work wash.

### Fast-only branch

- replay the selected disposition's frozen chapter-1 structured events;
- retain the resulting fast coordinates f;
- suppress the resulting slow consolidation by restoring the original slow
  coordinates s before the matched wash.

This is an evaluator counterfactual branch, not a deployable candidate.

### Slow-only branch

- replay the selected disposition's frozen chapter-1 structured events;
- execute the ordinary EI-008 quiet consolidation;
- retain the resulting slow coordinates s;
- restore the original fast coordinates f before the matched wash.

This is also an evaluator counterfactual branch.

### Full branch

- replay the selected disposition's frozen chapter-1 structured events;
- execute ordinary EI-008 quiet consolidation;
- retain both resulting f and s;
- continue through the matched wash.

All four branches receive the exact same completed-work wash seed.

## Frozen first-reactivation metrics

After the matched wash, for the disposition selected at the initial neutral
choice, report:

### Global attention metrics

- same-owner rate:
  probability that the next neutral 64-object choice belongs to the same
  disposition;
- same-handle rate;
- owner-vs-best-other score gap:
  best score among selected disposition's 8 dormant objects minus best score
  among the other 56 dormant objects.

### Internal competence metric

Mean signed OPEN-vs-CLOSED margin over that selected disposition's four matched
pairs:

M = mean_p [ score(OPEN_p) - score(CLOSED_p) ]

Larger positive M means stronger within-disposition structural preference.

## Primary causal contrasts

Define branch-minus-readonly paired effects.

For same-owner rate and owner-gap, negative values mean more turnover.

For competence margin, positive values mean stronger internal structure.

Primary claims:

### Slow-only effect

1. same-owner delta <= -0.12.
2. paired-bootstrap 95% upper bound for same-owner delta <0.
3. owner-gap delta <= -0.02.
4. paired-bootstrap 95% upper bound for owner-gap delta <0.
5. competence-margin delta >= +0.04.
6. paired-bootstrap 95% lower bound for competence-margin delta >0.

### Full effect

7. same-owner delta <= -0.12.
8. paired-bootstrap 95% upper bound <0.
9. owner-gap delta <= -0.015.
10. paired-bootstrap 95% upper bound <0.
11. competence-margin delta >= +0.05.
12. paired-bootstrap 95% lower bound >0.

### Slow-vs-fast causal localization

Define:

turnover_strength = readonly_same_owner - branch_same_owner

gap_reduction = readonly_owner_gap - branch_owner_gap

margin_gain = branch_margin - readonly_margin

Require:

13. slow-only turnover_strength exceeds fast-only by >=0.08.
14. paired-bootstrap 95% lower bound for that difference >0.
15. slow-only gap_reduction exceeds fast-only by >=0.015.
16. paired-bootstrap 95% lower bound >0.
17. slow-only margin_gain exceeds fast-only by >=0.025.
18. paired-bootstrap 95% lower bound >0.

The fast-only branch itself is reported without a required null-effect claim.

## Frozen multi-step turnover track

A second track starts from the same K=8 lifetime state and runs eight neutral
reactivation opportunities.

Three same-world branches are compared.

### Self-reactivation

At each step:

- EI-008 chooses from all 64 dormant objects;
- if it REOPENs, replay the selected disposition's ordinary chapter-1
  structured experience;
- execute ordinary quiet consolidation;
- apply the matched completed-work wash.

### Readonly

At each step:

- EI-008 chooses from the same 64-object pool;
- do not replay any disposition;
- apply the same matched completed-work wash.

### Random-reexperience control

At each step:

- EI-008 still makes and records its own neutral choice;
- independently sample one of the eight dispositions uniformly using the frozen
  control RNG;
- replay that random disposition;
- execute ordinary quiet consolidation;
- apply the same matched completed-work wash.

This branch controls for generic extra structured experience.

## Frozen sequence metrics

Across the eight neutral choices report per lifetime:

- number of unique dispositions selected;
- Shannon entropy of selected disposition IDs;
- maximum within-lifetime selection share;
- same-disposition transition rate;
- fraction of later choices equal to the first selected disposition;
- OPEN precision among non-IDLE choices;
- action rate.

Primary self-vs-readonly requirements:

19. unique-disposition delta >= +0.40.
20. paired-bootstrap 95% lower bound >0.
21. entropy delta >= +0.20 bits.
22. paired-bootstrap 95% lower bound >0.
23. max-share delta <= -0.06.
24. paired-bootstrap 95% upper bound <0.
25. same-transition delta <= -0.08.
26. paired-bootstrap 95% upper bound <0.

Behavioral guardrails:

27. self-reactivation action rate >=0.90.
28. self-reactivation OPEN precision >=0.80.

Random-reexperience metrics are reporting controls only.

No frozen criterion requires self-reactivation to be more diverse, more
accurate, or better-retaining than random reexperience.

## Formal populations

### Track A — first-reactivation causal decomposition

- 4 independent blocks;
- 64 lifetimes per block;
- 256 lifetimes total;
- K=8 dispositions per lifetime.

Root seeds:

- block 0: 90_000_839 + 200*seed_index
- block 1: 91_000_853 + 200*seed_index
- block 2: 92_000_857 + 200*seed_index
- block 3: 93_000_869 + 200*seed_index

### Track B — eight-step turnover

- 4 independent blocks;
- 32 lifetimes per block;
- 128 lifetimes total;
- K=8;
- 8 neutral opportunities per lifetime.

Root seeds:

- block 0: 94_000_877 + 200*seed_index
- block 1: 95_000_881 + 200*seed_index
- block 2: 96_000_889 + 200*seed_index
- block 3: 97_000_897 + 200*seed_index

## Frozen bootstrap

All uncertainty is paired at the lifetime level.

- 10,000 deterministic bootstrap resamples;
- Track-A pooled seed 20261070;
- Track-A block seeds 20261071..20261074;
- Track-B pooled seed 20261080;
- Track-B block seeds 20261081..20261084.

AB-style pseudoreplication is not used.

## Block robustness

For each primary Track-A slow-only contrast and each primary Track-B
self-vs-readonly contrast:

29. at least 3 of 4 block point estimates have the frozen expected sign.
30. pooled effect has the frozen expected sign and passes its CI criterion.

The full pooled frozen thresholds above remain authoritative.

## Integrity

31. EI-008 source is unchanged from implementation freeze 9e8ce7c.
32. EI-008 serialized state remains exactly 20,000 bytes.
33. all branches begin from byte-identical post-lifetime state.
34. all compared branches receive identical wash seeds at matched steps.
35. fast-only differs from readonly only by structured fast coordinates before
    the common wash.
36. slow-only differs from readonly only by consolidated slow coordinates
    before the common wash.
37. no branch writes disposition ID into candidate state.
38. neutral choice pool contains all 64 dormant objects.
39. candidate retrieval count remains zero.
40. capability/safety boundary unchanged.

## Spent feasibility ranges

All of the following are exploratory and may not be used as formal evidence:

- 69_000_719 — initial 8-step self/random/idle lifetime screen;
- 71_000_733 — active-vs-readonly turnover screen;
- 73_000_751 — first-reactivation stage decomposition;
- 79_000_787 — four-branch first-reactivation causal screen;
- 81_000_797 — independent slow/fast causal bootstrap screen;
- 83_000_809 — matched-random multi-step control screen;
- 85_000_821 — independent multi-step paired bootstrap screen.

Observed feasibility motivated the frozen thresholds but does not count toward
the formal result.

## Interpretation boundary

A PASS would support only:

> in the frozen EI-008 shared dynamics, slow consolidation following genuine
> re-experience causally increases within-disposition structural margin while
> reducing that disposition's short-horizon global attention advantage; across
> repeated neutral opportunities, the complete self-reactivation loop produces
> more attention turnover than a read-only lifetime.

A PASS would not establish:

- subjective satiation;
- boredom;
- desire satisfaction;
- emotional interest;
- conscious motivation;
- optimal review scheduling;
- superiority over random re-experience;
- improved global retention.

FOUNDATION §38 remains OPEN / exploratory either way.

Any failed frozen criterion is a valid NO-GO and must be preserved.
