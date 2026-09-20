# EI-LIFE-001 — Autonomous Reactivation Turnover result v1

Status: **PASS — slow consolidation causally drives attention turnover while improving within-disposition structure**

Result date: 2026-09-20

Canonical preregistration:

- commit: `7d4c5da`
- file: `docs/experiments/EI-LIFE-001-autonomous-reactivation-turnover.md`

Canonical implementation freeze:

- commit: `1649fc7`

Raw formal artifacts:

- `runs/ei-life001-confirmatory-v1/`

A later duplicate preregistration was accidentally created and then explicitly
withdrawn before any formal run under that duplicate contract. It does not
control this result.

## Scope

EI-LIFE-001 introduces no new candidate mechanism.

It studies the already frozen EI-008 20,000-byte target-agnostic shared
dynamics under an eight-disposition lifetime with endogenous neutral
reactivation opportunities.

The experiment asks whether:

1. retained dispositions show a reproducible age gradient;
2. self-reactivation creates attention turnover relative to read-only choice;
3. that turnover is causally localized to slow consolidation rather than merely
   fast reexperience.

## Formal execution

Track B / age-gradient blocks:

- 4 blocks x32 lifetimes = **128 lifetimes**
- K=8 independent dispositions
- 8 neutral reactivation opportunities
- FULL / READONLY / RANDOM same-world branches

Track C causal blocks:

- 4 blocks x32 lifetimes = **128 lifetimes**
- READONLY / FAST-ONLY / SLOW-ONLY / FULL same-world branches

Every acquisition and opportunity uses the frozen 4,096-event completed-work
wash schedule.

The external command wrapper imposed a runtime limit, so formal worlds were
executed in deterministic independent block chunks and then aggregated once.
All world/block/seed sets were complete before aggregation.

Wall-clock timing was not preserved for all chunks and is therefore not used as
experimental evidence.

## Gate verdict

Frozen checks:

**52 / 52 PASS**

Failed checks:

**none**

EI-LIFE-001 v1 verdict:

**PASS.**

## Track A — pre-reactivation age gradient

Before any endogenous reactivation opportunity:

### Oldest disposition, age 7

- pairwise OPEN: **53.52%**
- signed pair margin: **0.04689**
- non-IDLE: **96.88%**
- OPEN action: **53.91%**

### Newest disposition, age 0

- pairwise OPEN: **81.64%**
- signed pair margin: **0.30855**
- non-IDLE: **97.66%**
- OPEN action: **84.38%**

Differences:

- newest minus oldest pairwise: **+28.13pp**
- newest minus oldest margin: **+0.26166**

Both frozen age-gradient checks pass comfortably.

The pooled 64-object neutral choice is:

- non-IDLE: **100%**
- evaluator-OPEN precision: **85.94%**

This establishes a lifetime recency/age gradient in the unchanged shared state,
not a subjective notion of interest strength.

## Track B — eight-step endogenous turnover

### FULL self-reactivation

- action rate: **100%**
- selected-handle OPEN precision: **92.29%**
- mean unique dispositions visited: **1.992**
- mean selection entropy: **0.582 bits**
- mean max-share: **0.839**
- mean same-owner transition rate: **0.800**
- mean first-owner repeat rate: **0.566**

### READONLY

- action rate: **100%**
- OPEN precision: **87.89%**
- mean unique dispositions: **1.172**
- mean entropy: **0.119 bits**
- mean max-share: **0.966**
- mean same-owner transition rate: **0.971**
- mean first-owner repeat rate: **0.857**

### FULL minus READONLY

Unique-disposition count:

- effect: **+0.820**
- paired-bootstrap 95% CI: **[+0.641,+1.008]**

Selection entropy:

- effect: **+0.463 bits**
- CI: **[+0.358,+0.571]**

Max-share:

- effect: **-0.127**
- CI: **[-0.159,-0.096]**

Same-owner transition:

- effect: **-0.171**
- CI: **[-0.212,-0.133]**

All four independent blocks have the expected sign for all four primary
turnover metrics.

Therefore self-reactivation produces reproducible attention turnover relative
to a read-only lifetime.

## Random-reexperience control

RANDOM receives the same number of extra structured experiences as FULL, but
the reexperienced disposition is sampled uniformly and independently of the
candidate's own choice.

RANDOM:

- unique dispositions: **2.656**
- entropy: **1.053 bits**
- max-share: **0.667**
- same-owner transition: **0.637**
- OPEN precision: **86.04%**

RANDOM produces **more** turnover than FULL.

Therefore EI-LIFE-001 does not support the claim that endogenous
self-reactivation is an optimal balancing or exploration process.

The supported claim is narrower:

> coupling neutral choice to genuine reexperience creates more turnover than a
> read-only process, while generic random reexperience can create still greater
> turnover.

## Track B — final retention guardrails

After eight opportunities and matched washes, FULL retains:

- mean pairwise OPEN across all 8 dispositions: **66.11%**
- mean signed pair margin: **0.14859**

Position-wise final pairwise values:

- position 0: 54.69%
- position 1: 64.84%
- position 2: 66.21%
- position 3: 64.65%
- position 4: 67.38%
- position 5: 68.55%
- position 6: 68.55%
- position 7: 74.02%

Seven of eight positions exceed 55%.

Turnover therefore does not pass merely by destroying retained structure.

## Track C — one-step causal state decomposition

From one byte-identical post-lifetime state, the first selected disposition is
replayed and evaluator-side counterfactuals isolate fast and slow state
contributions.

Initial pooled choice:

- non-IDLE: **100%**
- OPEN precision: **85.16%**

### READONLY

- same-owner next choice: **93.75%**
- same-handle: **93.75%**
- owner gap: **0.05816**
- selected-world margin: **0.23936**

### FAST-ONLY

- same-owner: **85.94%**
- owner gap: **0.06545**
- margin: **0.27701**

FAST-ONLY minus READONLY:

- same-owner: **-7.81pp**
- CI **[-13.28,-3.13]pp**
- owner-gap: **+0.00729**
- CI **[-0.00221,+0.01650]**
- margin: **+0.03765**
- CI **[+0.02870,+0.04748]**

Fast reexperience strengthens internal structure but does not produce the
negative owner-gap effect characteristic of the main turnover mechanism.

### SLOW-ONLY

- same-owner: **61.72%**
- same-handle: **53.91%**
- owner gap: **0.00323**
- selected-world margin: **0.31795**

SLOW-ONLY minus READONLY:

- same-owner: **-32.03pp**
- CI **[-40.63,-24.22]pp**
- owner gap: **-0.05493**
- CI **[-0.07707,-0.03445]**
- selected-world margin: **+0.07859**
- CI **[+0.04861,+0.10979]**

All frozen slow-consolidation causal requirements pass.

### SLOW-ONLY versus FAST-ONLY

SLOW minus FAST:

- same-owner: **-24.22pp**
- CI **[-33.59,-14.84]pp**
- owner-gap: **-0.06222**
- CI **[-0.08498,-0.04065]**
- margin gain difference: **+0.04094**
- CI **[+0.01123,+0.07099]**

Thus the turnover effect is not explained by fast reexperience alone.

### FULL

FULL minus READONLY:

- same-owner: **-32.81pp**
- CI **[-41.41,-24.22]pp**
- owner gap: **-0.04180**
- CI **[-0.06558,-0.01994]**
- selected-world margin: **+0.11624**
- CI **[+0.08413,+0.15058]**

The full frozen lifecycle shows both effects simultaneously:

- stronger within-disposition discrimination;
- lower short-horizon global dominance of the disposition just reexperienced.

## Mechanistic interpretation

EI-LIFE-001 supports a specific state-level account.

Structured reexperience by itself changes fast state and improves local
OPEN-vs-CLOSED margin.

Slow consolidation contributes a distinct effect:

- it further improves the selected disposition's internal structural margin;
- at the same time it reduces that disposition's relative global owner gap and
  the probability that the next neutral choice remains in the same
  disposition.

This produces a competence / attention separation inside one generic shared
state law.

It is not an explicit "satiation" variable.

No:

- interest score;
- boredom variable;
- review scheduler;
- age counter;
- disposition ID;
- owner-indexed memory slot

exists in candidate state.

## Interpretation boundary

The strongest defensible statement is:

> In the frozen EI-008 controlled lifetime, genuine reexperience followed by
> ordinary slow consolidation causally improves within-disposition structural
> preference while reducing continued short-horizon global dominance of that
> disposition. Repeated endogenous reactivation therefore creates more
> attention turnover than read-only choice.

This does **not** establish:

- subjective satiation;
- boredom;
- desire fulfillment;
- conscious curiosity;
- human-like motivation;
- optimal review behavior;
- superiority to random reexperience.

Random reexperience in fact creates more turnover in this formal experiment.

FOUNDATION §38 remains **OPEN / exploratory**.
