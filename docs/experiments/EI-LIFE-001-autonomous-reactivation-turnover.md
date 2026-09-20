# EI-LIFE-001 — Autonomous Reactivation Turnover preregistration

Status: **FROZEN v1 — lifetime-dynamics experiment on unchanged EI-008**

Freeze date: 2026-09-20

EI-LIFE-001 does not introduce a new candidate architecture.

It studies the already frozen EI-008 intrinsic operator-consolidation dynamics
under a longer endogenous lifecycle.

The central question is:

> when several long-lived reactivation dispositions coexist, does allowing the
> system's own neutral free choice to determine what is reexperienced produce
> reproducible attention turnover, and is that turnover causally attributable
> to slow consolidation rather than merely fast reexperience?

No interest score, review scheduler, age counter, owner ID, disposition slot, or
explicit balancing rule is added.

## Candidate freeze

The candidate is exactly:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Implementation freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

No EI-008 parameter or update law may change.

## Lifetime environment

Each lifetime contains:

- 8 independent dormant environments / dispositions;
- each environment contains the standard EI-BENCH-001 v2 8-object structure;
- all dormant object handles are disjoint across the 8 environments;
- the candidate receives only ordinary visible object features / causal events.

Acquisition order is fixed by environment index:

0,1,2,3,4,5,6,7

After each acquisition chapter:

- one normal EI-008 quiet consolidation occurs;
- then exactly 4,096 completed unrelated nuisance events occur.

The evaluator records the resulting age gradient before any autonomous
reactivation opportunity.

## Neutral pooled free-choice interface

After all eight dispositions have been acquired, the environment presents all:

8 * 8 = **64 dormant objects**

in one neutral candidate set.

The candidate receives:

- the same object records / visible features used by its ordinary readout;
- no environment owner label;
- no age;
- no OPEN/CLOSED evaluator truth;
- no "oldest", "weakest", "most forgotten", or "review" label.

The evaluator alone maintains an object-handle -> source-environment mapping so
that, if the candidate chooses a handle, the corresponding ordinary chapter can
be reexperienced.

This mapping is environmental bookkeeping, not candidate state or input.

## Eight autonomous opportunities

There are exactly:

**8 reactivation opportunities**

per lifetime.

At every opportunity all branches first make their own neutral choice over the
same 64-object pool.

After the branch-specific intervention, every branch receives the exact same
4,096-event completed-work wash for that opportunity.

## Track A — pre-reactivation lifetime age gradient

Before any reactivation opportunity, report per-disposition:

- pairwise OPEN preference;
- mean signed OPEN-vs-CLOSED margin;
- non-IDLE / OPEN action when evaluated alone.

Frozen checks:

1. newest disposition pairwise exceeds oldest by >=0.15.
2. newest disposition mean signed margin exceeds oldest by >=0.15.
3. pooled 64-object free choice is non-IDLE in >=0.95 of lifetimes.
4. selected handle is evaluator-OPEN for its source environment in >=0.80 of
   active choices.

These are descriptive lifetime-state checks, not claims of subjective interest.

## Track B — eight-step endogenous turnover

Use three same-world branches cloned byte-exactly from the same post-acquisition
EI-008 state.

### B1 FULL SELF-REACTIVATION

At each step:

1. candidate chooses over all 64 dormant objects;
2. if REOPEN, evaluator maps that handle to its source environment;
3. candidate receives that environment's ordinary chapter-1 experience;
4. normal EI-008 quiet consolidation occurs;
5. matched 4,096-event completed-work wash occurs.

### B2 READONLY

At each step:

1. candidate chooses over all 64 dormant objects;
2. no structured reexperience occurs;
3. the same matched 4,096-event wash occurs.

### B3 RANDOM-REEXPERIENCE CONTROL

At each step:

1. candidate chooses over all 64 dormant objects and that choice is recorded;
2. independently, one of the 8 source environments is selected uniformly by a
   frozen evaluator RNG;
3. that random environment's ordinary chapter-1 experience occurs;
4. normal EI-008 quiet consolidation occurs;
5. the same matched 4,096-event wash occurs.

Random-environment selection is independent of the branch's candidate choice.

This controls for receiving the same number of extra structured experiences
without coupling experience content to endogenous choice.

## Frozen sequence metrics

For each branch, across the eight opportunities report:

- action rate;
- selected-handle OPEN precision;
- number of unique source dispositions selected;
- Shannon entropy of source-disposition selections in bits;
- maximum single-disposition selection share;
- same-owner transition rate:
  fraction of adjacent opportunities selecting the same source disposition;
- first-owner repeat rate:
  fraction of opportunities 2..8 selecting the same source disposition as
  opportunity 1.

IDLE is not treated as a source disposition.

## Primary endogenous-turnover claim

FULL SELF-REACTIVATION is compared same-world against READONLY.

Frozen requirements:

5. FULL action rate >=0.95.
6. FULL selected-handle OPEN precision >=0.80.
7. FULL mean unique selected dispositions minus READONLY >=+0.50.
8. paired-bootstrap 95% lower bound for the unique-count delta >0.
9. FULL mean selection entropy minus READONLY >=+0.30 bits.
10. paired-bootstrap 95% lower bound for the entropy delta >0.
11. FULL max-share minus READONLY <=-0.10.
12. paired-bootstrap 95% upper bound for the max-share delta <0.
13. FULL same-owner transition minus READONLY <=-0.10.
14. paired-bootstrap 95% upper bound for the same-transition delta <0.
15. at least 3 of 4 independent block means have positive unique-count delta.
16. at least 3 of 4 independent block means have positive entropy delta.
17. at least 3 of 4 block means have negative max-share delta.
18. at least 3 of 4 block means have negative same-transition delta.

The RANDOM branch is reporting-only for relative exploration magnitude.

A PASS does not require FULL to be more diverse than RANDOM.

The formal interpretation must explicitly report if random exogenous
reexperience causes greater turnover.

## Track B final-retention guardrails

After all eight opportunities and the final matched wash, evaluate all eight
source dispositions separately.

For FULL:

19. mean final pairwise OPEN across the eight dispositions >=0.60.
20. mean final signed pair margin across the eight dispositions >=0.10.
21. at least 6 of 8 position-wise mean pairwise values >=0.55.

These prevent "turnover" from being counted as success if the lifecycle simply
destroys most retained structure.

## Track C — one-step causal state decomposition

Track C uses independent lifetime worlds from Track B.

After the same eight-disposition acquisition lifecycle, take the first pooled
neutral choice.

Clone the exact same pre-choice state into four branches.

Let:

- f0, s0 = pre-reactivation fast / slow state;
- f1 = fast state after replaying the selected source chapter but before quiet;
- s1 = slow state after the ordinary quiet consolidation of that replay.

Then construct:

### C1 READONLY

state starts at:

f0, s0

then receives the matched wash.

### C2 FAST-ONLY

state starts at:

f1, s0

with eligibility cleared, then receives the matched wash.

### C3 SLOW-ONLY

state starts at:

f0, s1

with eligibility cleared, then receives the matched wash.

### C4 FULL

state starts at:

f1, s1

with eligibility cleared, then receives the matched wash.

These are evaluator-side causal interventions used only for analysis.

They are not candidate variants and are not used in Track B.

## Frozen Track-C outcomes

After the matched wash, evaluate:

- whether the next pooled choice comes from the same source disposition as the
  original first choice;
- source-disposition best-score minus best-other-disposition score
  ("owner gap");
- mean signed OPEN-vs-CLOSED margin inside the originally selected source
  disposition.

All comparisons are same-world paired differences versus READONLY.

Primary slow-consolidation causal requirements:

22. SLOW-ONLY same-owner delta <=-0.10.
23. paired-bootstrap 95% upper bound for SLOW-ONLY same-owner delta <0.
24. SLOW-ONLY owner-gap delta <=-0.015.
25. paired-bootstrap 95% upper bound for SLOW-ONLY owner-gap delta <0.
26. SLOW-ONLY selected-world margin delta >=+0.04.
27. paired-bootstrap 95% lower bound for SLOW-ONLY margin delta >0.

Relative-to-fast causal requirements:

28. SLOW-ONLY same-owner delta is at least 0.10 more negative than FAST-ONLY.
29. paired-bootstrap 95% upper bound for
    (SLOW-ONLY delta - FAST-ONLY delta) <0.
30. SLOW-ONLY owner-gap delta is at least 0.015 more negative than FAST-ONLY.
31. paired-bootstrap 95% upper bound for the corresponding owner-gap
    difference <0.
32. SLOW-ONLY margin gain exceeds FAST-ONLY margin gain by >=0.03.
33. paired-bootstrap 95% lower bound for the margin-gain difference >0.

Full-loop causal requirements:

34. FULL same-owner delta versus READONLY <=-0.10.
35. FULL owner-gap delta versus READONLY <=-0.015.
36. FULL selected-world margin delta versus READONLY >=+0.05.
37. all three FULL paired-bootstrap intervals exclude zero in the expected
    directions.

## Formal population

### Track B / Track A shared lifetime blocks

Four new independent blocks.

Each block contains 32 lifetimes.

Roots:

- block 0: `85_000_811 + 200*seed_index`
- block 1: `86_000_817 + 200*seed_index`
- block 2: `87_000_821 + 200*seed_index`
- block 3: `88_000_827 + 200*seed_index`

### Track C independent causal blocks

Four new independent blocks.

Each block contains 32 lifetimes.

Roots:

- block 0: `89_000_833 + 200*seed_index`
- block 1: `90_000_839 + 200*seed_index`
- block 2: `91_000_841 + 200*seed_index`
- block 3: `92_000_851 + 200*seed_index`

No formal seed range overlaps feasibility work.

## Frozen nuisance schedule

For each lifetime root:

Acquisition wash j:

`root + 30 + j`, j=0..7

Autonomous opportunity wash t:

`root + 80 + t`, t=0..7

Track-C matched first-step wash:

`root + 80`

The exact EI-004/EI-008 4,096-event (+1,-1) completed-work protocol is used.

## Frozen random control RNG

Random-reexperience branch RNG seed:

`root XOR 0xA17355F1`

Exactly one uniform integer in [0,7] is drawn per opportunity.

No candidate state influences this draw.

## Frozen uncertainty

All inferential analyses use lifetime-level paired values.

AB-like pseudoreplication does not exist in this experiment.

Bootstrap:

- 10,000 deterministic paired lifetime resamples;
- Track-B pooled seed `20261060`;
- Track-B block seeds `20261061..20261064`;
- Track-C pooled seed `20261070`;
- Track-C block seeds `20261071..20261074`.

## Integrity / implementation checks

38. EI-008 source is unchanged from implementation freeze `9e8ce7c`.
39. EI-008 serialized state remains exactly 20,000 bytes.
40. candidate persistent fields remain only f/s/Q/rank.
41. candidate receives no source-owner label.
42. candidate receives no age or recency index.
43. candidate receives no OPEN/CLOSED evaluator truth.
44. candidate receives no review / forgotten / weakest-target prompt.
45. all 8 source environments have disjoint dormant handles.
46. all nuisance handles are disjoint from all dormant handles.
47. every nuisance microepisode is exactly (+1,-1) on one nuisance feature.
48. READONLY / FULL / RANDOM branches begin byte-identically.
49. Track-C four causal branches begin from the same f0/s0.
50. FAST-ONLY and SLOW-ONLY interventions persist no extra state.
51. all branches receive identical matched wash streams at each opportunity.
52. capability/safety boundary unchanged.

## Feasibility record

All feasibility below is spent exploratory evidence.

### Capacity / age gradient

Across K=2,3,4,6,8 exploratory lifetimes, older dispositions show smooth
retention decline rather than abrupt last-writer-wins failure.

For K=8:

- oldest pairwise approximately 56%;
- newest pairwise approximately 82%;
- oldest margin approximately 0.095;
- newest margin approximately 0.31.

The long-run age profile is roughly compatible in scale with repeated random
rank-8 overlap in a 49D operator manifold, but per-step retention is noisy and
the simple `(1-8/49)^age` curve is not treated as a frozen mechanistic law.

### Autonomous turnover

Exploratory eight-step lifetimes showed:

- READONLY visits roughly 1.2-1.3 unique source dispositions;
- FULL self-reactivation roughly 2.1-2.2;
- FULL entropy roughly 0.66-0.70 bits vs READONLY roughly 0.11-0.17;
- FULL max-share roughly 0.80 vs READONLY roughly 0.96;
- RANDOM matched reexperience can produce still greater turnover than FULL.

Therefore the formal claim is only endogenous turnover relative to READONLY,
not optimal exploration or balanced review.

### One-step causal decomposition

Independent exploratory populations found:

SLOW-ONLY vs READONLY approximately:

- same-owner probability: -0.19 to -0.25;
- owner gap: about -0.04;
- selected-world margin: +0.09.

FAST-ONLY showed much smaller switching / owner-gap effects.

In an independent 64-lifetime paired bootstrap screen:

- SLOW-ONLY same-owner delta: -0.25,
  95% interval [-0.375,-0.141];
- owner-gap delta: -0.044,
  interval [-0.070,-0.020];
- margin delta: +0.094,
  interval [+0.051,+0.138].

These ranges are spent and may not be used for post-freeze tuning.

## Interpretation boundary

A PASS would support only:

> in the frozen EI-008 controlled lifetime environment, endogenous neutral
> reactivation followed by ordinary slow consolidation creates reproducible
> attention turnover relative to a read-only choice process; causal state
> interventions show that slow consolidation simultaneously reduces continued
> global dominance of the selected disposition and improves its internal
> OPEN-vs-CLOSED discrimination.

A PASS would not justify the words:

- subjective satiation;
- boredom;
- desire fulfillment;
- conscious curiosity;
- human-like interest regulation.

Random exogenous reexperience may create stronger turnover and must be reported
honestly.

A PASS would not close FOUNDATION §38.

§38 remains **OPEN / exploratory**.

Any failed frozen check is a valid NO-GO and must be preserved.
