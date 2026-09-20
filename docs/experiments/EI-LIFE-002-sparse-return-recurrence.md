# EI-LIFE-002 — Sparse Return and Recurrence Separation preregistration

Status: **FROZEN v1 — ecological lifetime robustness audit**

Freeze date: 2026-09-20

EI-LIFE-002 introduces no new candidate mechanism.

It keeps the frozen EI-008 intrinsic operator-consolidation dynamics unchanged
and tests two ecological lifetime questions that remain open after EI-LIFE-001:

1. does the competence / attention separation survive long completed-work gaps
   and partial reexperience?
2. does heterogeneous recurrence frequency accumulate mainly as competence,
   rather than producing a proportional increase in global attention salience?

No EI-008 representation, state law, threshold, readout rule, or update law may
change.

## Track A — partial coverage after long completed-work gaps

### Motivation

A naive exploratory definition of "partial reexperience" truncated the first
25/50/75% of the original 128-event chapter.

That definition was rejected before formalization because the frozen
OPEN/CLOSED evaluator truth belongs to the complete 16-event per-object causal
history. Temporal prefixes can temporarily point in a different causal
direction, so scoring prefix state against final truth confounds coverage with
causal phase.

EI-LIFE-002 therefore defines partial reexperience by **coverage**, not by raw
temporal truncation.

### Frozen lifetime setup

Each lifetime contains:

- K = 8 independent EI-BENCH-001 v2 dispositions;
- one complete chapter-1 acquisition per disposition;
- one frozen 4,096-event completed-work wash after each acquisition;
- one shared 20,000-byte EI-008 state.

After acquisition, unrelated completed-work life continues.

Formal gap values:

- 0 additional washes;
- 4 additional washes;
- 16 additional washes.

At each gap checkpoint, the unchanged EI-008 candidate makes one neutral choice
from all 64 dormant objects.

The currently selected disposition is then used only to define evaluator-side
same-world reexperience branches.

### Frozen coverage definition

Coverage levels:

- 25%
- 50%
- 75%
- 100%

A disposition contains four matched OPEN/CLOSED object pairs.

Coverage therefore replays complete causal histories for:

- 1 of 4 pairs;
- 2 of 4 pairs;
- 3 of 4 pairs;
- 4 of 4 pairs.

Which pairs are replayed is determined without OPEN/CLOSED truth:

1. collect the two object handles belonging to each pair;
2. sort the two handles within each pair;
3. hash the joined pair-handle string with SHA-256;
4. sort the four pairs by that hash;
5. replay the first 1/2/3/4 pairs according to the requested coverage.

The original chapter event order is preserved while events belonging to
non-selected pairs are filtered out.

Every replayed object therefore receives its complete frozen 16-event causal
history, including terminal neutral SEAL events.

No evaluator OPEN/CLOSED label enters pair selection.

### Track-A branches

At each gap checkpoint:

- READONLY:
  no reexperience;
- C25:
  25% pair coverage;
- C50:
  50% pair coverage;
- C75:
  75% pair coverage;
- C100:
  100% pair coverage.

All five branches begin from byte-identical checkpoint state.

After the branch-specific operation, all branches receive the exact same final
4,096-event completed-work wash.

### Track-A metrics

For the disposition selected at that gap checkpoint:

- same-owner next-choice rate;
- same-handle next-choice rate;
- owner-vs-best-other score gap;
- mean signed OPEN-vs-CLOSED margin;
- quiet-consolidation activation rate;
- action rate.

Define branch-minus-READONLY deltas:

- Δsame_owner
- Δowner_gap
- Δmargin

Negative Δsame_owner / Δowner_gap means more attention turnover.

Positive Δmargin means stronger within-disposition structural competence.

### Primary coverage-dose claims

Pooled over all three gap checkpoints:

1. mean Δmargin is strictly ordered:
   C25 < C50 < C75 < C100.
2. mean quiet-gate activation is strictly ordered:
   C25 < C50 < C75 < C100.
3. mean high-coverage margin gain,
   average(C75,C100), is >= +0.06.
4. paired-bootstrap 95% lower bound for pooled high-coverage margin gain >0.
5. mean high-coverage owner-gap delta is <= -0.035.
6. paired-bootstrap 95% upper bound for pooled high-coverage owner-gap delta <0.
7. mean high-coverage same-owner delta is <= -0.18.
8. paired-bootstrap 95% upper bound for pooled high-coverage same-owner delta <0.
9. high-coverage mean margin gain exceeds low-coverage mean margin gain,
   average(C25,C50), by >= +0.05.
10. paired-bootstrap 95% lower bound for that high-minus-low margin difference >0.

### Gap persistence claims

At each of gap 0, gap 4, and gap 16 separately:

11. average(C75,C100) Δmargin >0.
12. average(C75,C100) Δowner_gap <0.

No claim of exact numerical invariance across gap length is preregistered.

The claim is only that the competence/attention separation remains present
after long completed-work gaps.

### Track-A formal population

Four independent blocks.

Each block:

- 32 lifetimes;
- all three gap checkpoints;
- all four coverage branches;
- same-world paired READONLY controls.

Seed roots:

- block 0: 110_000_937 + 500*seed_index
- block 1: 111_000_941 + 500*seed_index
- block 2: 112_000_947 + 500*seed_index
- block 3: 113_000_953 + 500*seed_index

Total Track-A lifetimes:

**128**

All uncertainty operates at the lifetime level.

## Track B — heterogeneous recurrence frequency

### Scientific question

After all eight dispositions have been acquired once, real environments do not
re-present them equally often.

Does repeated recurrence primarily accumulate within-disposition competence,
or does it also create a proportional global-attention hierarchy?

### Frozen recurrence profiles

Each branch receives exactly 16 complete reexperience episodes.

Two non-uniform recurrence profiles are tested.

#### Mild skew

Multiset of recurrence counts:

[4, 3, 3, 2, 2, 1, 1, 0]

#### Heavy skew

[8, 4, 2, 1, 1, 0, 0, 0]

For every lifetime and profile:

1. start from the same post-acquisition EI-008 bytes;
2. randomly permute disposition indices with a frozen control RNG;
3. assign the profile counts to those permuted disposition indices;
4. construct the corresponding 16-episode recurrence multiset;
5. shuffle recurrence episode order with the same frozen RNG stream;
6. for each recurrence:
   - replay the selected disposition's complete chapter-1 history;
   - execute ordinary quiet consolidation;
   - apply one 4,096-event completed-work wash;
7. after all 16 recurrence episodes, apply four additional completed-work
   washes before final measurement.

The random permutation ensures recurrence frequency is not deterministically
confounded with original acquisition age.

### Track-B metrics

For every disposition:

- assigned recurrence count;
- final mean signed OPEN-vs-CLOSED margin;
- final pairwise OPEN preference;
- best centered salience:
  best score among that disposition's eight dormant objects minus global mean
  score across all 64 dormant objects;
- mean centered salience:
  mean score of that disposition's eight dormant objects minus global mean.

Per lifetime report Spearman correlations:

- ρ(count, margin)
- ρ(count, pairwise)
- ρ(count, best centered salience)
- ρ(count, mean centered salience)

Also report:

- pooled neutral action rate;
- pooled neutral OPEN precision;
- recurrence count of the final globally selected owner;
- per-count group means;
- per-count per-disposition selection rate.

### Primary competence accumulation claims

13. mild mean ρ(count, margin) >= +0.12.
14. heavy mean ρ(count, margin) >= +0.20.
15. mild highest-count minus zero-count margin >= +0.08.
16. paired-bootstrap 95% lower bound for mild high-minus-zero margin >0.
17. heavy highest-count minus zero-count margin >= +0.10.
18. paired-bootstrap 95% lower bound for heavy high-minus-zero margin >0.

### Salience non-domination claims

The hypothesis is not that recurrence has exactly zero salience effect.

The preregistered claim is that no corresponding large salience hierarchy is
required for the competence hierarchy.

For both mild and heavy profiles:

19. |mean ρ(count, best centered salience)| <=0.15.
20. |mean ρ(count, mean centered salience)| <=0.15.
21. the paired-bootstrap 95% interval for highest-count minus zero-count best
    centered salience is entirely within [-0.10,+0.10].
22. the paired-bootstrap 95% interval for highest-count minus zero-count mean
    centered salience is entirely within [-0.10,+0.10].

### Behavioral guardrails

For both profiles:

23. final pooled neutral action rate >=0.90.
24. final pooled neutral OPEN precision >=0.70.
25. highest-count group pairwise OPEN >=0.68.
26. zero-count group pairwise OPEN >=0.50.

These guards prevent a trivial "no salience hierarchy" result caused by global
collapse.

### Track-B formal population

Four independent blocks.

Each lifetime runs both mild and heavy branches from the same byte-identical
post-acquisition state.

Each block:

- 32 lifetimes.

Seed roots:

- block 0: 114_000_959 + 1_000*seed_index
- block 1: 115_000_963 + 1_000*seed_index
- block 2: 116_000_969 + 1_000*seed_index
- block 3: 117_000_971 + 1_000*seed_index

Total Track-B lifetimes:

**128**

## Block robustness

For Track A:

27. at least 3 of 4 block estimates for high-coverage Δmargin are positive.
28. at least 3 of 4 block estimates for high-coverage Δowner_gap are negative.

For Track B:

29. at least 3 of 4 mild blocks have positive ρ(count, margin).
30. at least 3 of 4 heavy blocks have positive ρ(count, margin).

## Frozen bootstrap

All bootstrap resampling is paired at the lifetime level.

- 10,000 deterministic resamples.

Track A:

- pooled seed 20261120;
- block seeds 20261121..20261124.

Track B mild:

- pooled seed 20261130;
- block seeds 20261131..20261134.

Track B heavy:

- pooled seed 20261140;
- block seeds 20261141..20261144.

## Integrity

31. EI-008 source unchanged from implementation freeze `9e8ce7c`.
32. EI-008 serialized state remains exactly 20,000 bytes.
33. candidate retrieval count remains zero.
34. Track-A compared branches begin byte-identical at every gap checkpoint.
35. Track-A compared branches receive identical matched final wash seeds.
36. Track-A coverage pair selection never reads OPEN/CLOSED truth.
37. Track-A replay preserves original event order.
38. Track-A replayed objects receive complete 16-event histories.
39. Track-B mild/heavy branches begin byte-identical.
40. Track-B recurrence-count assignment is permuted independently of acquisition age.
41. Track-B episode order is shuffled after count assignment.
42. every recurrence is followed by one completed-work wash.
43. four final completed-work washes are applied before Track-B measurement.
44. no recurrence count or schedule is written into candidate state.
45. capability/safety boundary unchanged.

## Spent exploratory ranges

The following ranges are exploratory only and may not count toward formal
evidence:

- 99_000_911 — failed initial partial-gap plumbing attempt;
- 101_000_929 — raw temporal-prefix partial replay diagnostic;
- 103_000_947 — pair-coverage x gap coarse landscape;
- 105_000_967 — initial recurrence-skew landscape;
- 107_000_983 — focused mild/heavy competence-salience screens.

The temporal-prefix experiment is explicitly excluded as an invalid neutral
partial-coverage test because it confounds replay fraction with causal phase.

## Interpretation boundary

A PASS would support only:

> within the frozen EI-008 synthetic lifetime, competence/attention separation
> survives long completed-work gaps when enough of a disposition is genuinely
> reexperienced, and heterogeneous recurrence frequency accumulates primarily
> as within-disposition competence without requiring a similarly large global
> salience hierarchy.

A PASS would not establish:

- subjective memory strength;
- emotional attachment;
- boredom or satiation;
- optimal recurrence scheduling;
- semantic importance;
- human forgetting curves;
- real-world autobiographical memory.

FOUNDATION §38 remains OPEN / exploratory either way.

Any failed frozen check is a valid NO-GO and must be preserved.
