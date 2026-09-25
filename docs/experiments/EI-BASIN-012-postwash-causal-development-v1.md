# EI-BASIN-012 post-wash decision-time causal intervention — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-011 STATES ARE SPENT**

EI-BASIN-011 is formally closed as **NO-SUPPORT**.

A spent-state diagnostic showed that its pre-wash fast-context q50 treatment was
usually destroyed or reversed by the first shared future wash before the first
decision.

EI-BASIN-012 development therefore moves the intervention to **after the first
shared wash and immediately before the decision**.

No post-treatment future re-expression outcome is inspected during this
development phase.

## Fixed treatment family inherited from EI-BASIN-011

The intervention construction is intentionally not retuned after the
EI-BASIN-011 negative result.

Retain:

- canonical frozen ray family;
- selected ray = finite first-exposure radius closest to current q50;
- deterministic tie break by axis then + sign;
- symmetric dose:
      alpha = 0.25
- endpoint shared-owner preservation;
- q50 bracketing:
      q_low < q0 < q_high
- minimum relative q50 gap:
      (q_high - q_low) / q0 >= 0.05

Thus the only conceptual change is **treatment timing**.

## Development population

Use all naturally discovered q50-eligible EI-BASIN-011 states, not only states
that passed the old pre-wash causal gate.

Spent development population:

    **102 natural dormant states**

This avoids inheriting EI-BASIN-011's failed pre-wash intervention selection.

## Post-wash environment construction

For every state and each of its 16 frozen matched future environments:

1. start from the selected natural dormant shared midpoint;
2. apply the environment's first shared future wash to both branches;
3. verify the wash does not alter slow state;
4. require the post-wash baseline owners still agree;
5. compute the post-wash canonical q50 q0;
6. construct the same frozen symmetric +/-0.25*q0 intervention;
7. require both endpoints retain the post-wash baseline shared owner;
8. require finite q50 at both endpoints;
9. require q_low < q0 < q_high;
10. require relative q50 gap >= 0.05.

No future decision, chapter or later future outcome is inspected for
development selection.

## Geometry-only feasibility

Across:

- 102 spent natural states;
- 16 environments/state;
- **1632** post-wash environments total;

eligible decision-time intervention environments:

    **665 / 1632 = 40.75%**

Geometry-only failure reasons:

- post-wash baseline already re-expressed:
  **549**
- intervention changed shared owner:
  **162**
- intervention did not bracket q0:
  **229**
- intervention q50 gap <5%:
  **27**
- nonfinite post-wash/intervention q50:
  **0**

## Eligible environments per state

Across the 102 natural states:

- minimum: **0**
- q10: **1**
- q25: **3**
- median: **7**
- q75: **10**
- q90: **12**
- maximum: **15**

States with at least:

- 4 eligible environments: **72**
- 6 eligible environments: **58**
- 8 eligible environments: **44**
- 10 eligible environments: **31**
- 12 eligible environments: **16**

For the >=4 threshold, block counts are:

    **17 / 19 / 14 / 22**

For >=6:

    **9 / 17 / 12 / 20**

For >=8:

    **6 / 13 / 9 / 16**

## Frozen state eligibility choice

Freeze the future causal state requirement:

    at least 4 eligible post-wash intervention environments

Reason:

- retains 72 / 102 spent natural states;
- remains block-balanced;
- is the smallest threshold that provides repeated within-state paired
  intervention observations rather than a single fragile environment;
- higher thresholds sharply reduce block-0 yield.

For every eligible state, use exactly the **first four eligible environments by
environment index**.

This gives every state equal primary weight and prevents states with unusually
many feasible environments from dominating the causal statistic.

## Decision-time q50 separation

Among the 665 eligible post-wash environments, relative q50 gap:

- minimum: **0.05026**
- q10: **0.09530**
- median: **0.24187**
- q90: **0.62262**
- maximum: **1.34437**

Thus the post-wash treatment continues to create substantial q50 separation
at the actual decision-time context.

## Proposed treatment/outcome sequence

For each of the four frozen eligible environments in a future fresh state:

1. apply the environment's step-0 shared wash;
2. construct and label low/high-q50 treatment arms;
3. verify both treatment arms retain the same post-wash baseline owner;
4. **execute that common step-0 owner decision/chapter normally in each arm**;
5. the immediate decision itself cannot count as re-expression because the
   treatment gate requires both arms to remain dormant;
6. continue each low/high arm through matched environment steps 1..3:
   - same wash seed sequence across low/high arms;
   - shared wash within each branch pair;
   - re-expression = first owner divergence;
   - if owner remains common and non-None, execute the normal same-owner
     chapter.

Primary per-state rates:

    rate_low  = fraction of four eligible environments where the low-q50 arm
                re-expresses during steps 1..3

    rate_high = fraction of four eligible environments where the high-q50 arm
                re-expresses during steps 1..3

Primary state contrast:

    Delta = rate_low - rate_high

Expected direction:

    Delta > 0

## Causal interpretation

This design differs from EI-BASIN-011 in one crucial respect:

> q50 separation is verified **after the natural wash and immediately before
> the decision/chapter that can propagate treatment consequences**.

Therefore the dominant first-wash treatment washout identified after
EI-BASIN-011 cannot occur before treatment assignment.

The treatment still changes only shared fast context at assignment. The latent
slow pair and discovery history remain fixed.

Any later slow-state differences induced by the normal post-treatment chapter
are part of the total downstream causal effect of the decision-time context
intervention.

## Interpretation boundary

A future held-out SUPPORT result would show that this specific decision-time
q50-targeted fast-context treatment changes subsequent re-expression under the
frozen downstream dynamics.

It would not prove that q50 itself is the unique mediator or that all q50
changes are causally equivalent.

A NO-SUPPORT result would materially strengthen the predictive-marker /
slow-geometry interpretation because the major EI-BASIN-011 washout mechanism
would have been removed.

## File

- development runner:
  `experiments/ei_basin012_postwash_causal_dev.py`
