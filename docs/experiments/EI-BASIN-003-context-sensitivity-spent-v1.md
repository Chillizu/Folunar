# EI-BASIN-003 state-only context sensitivity — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This audit follows the silent-memory result. It reuses the same spent
240M-243M roots and the same 17 post-first-split owner-equal transitions.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**. No fresh
formal roots, threshold, or rescue criterion are introduced.

## Goal

The silent-memory result separates internal state persistence from current
behavioral expression. The next question is whether the current state alone can
quantify how easy it is for a preserved slow difference to become behaviorally
visible under a change in shared fast context.

The desired quantity must not inspect the future outcome.

## Definition: local shared-context susceptibility radius R_ctx

For a currently owner-equal pair:

1. hold the two slow states fixed;
2. replace the branch-specific fast states by their shared fast midpoint;
3. if the two endpoint owner decisions already differ, classify the state as
   **fast-masked** and set R_ctx = 0;
4. otherwise, search the current active decision cells for the smallest shared
   fast displacement that crosses a validated different-owner or prominence
   boundary and makes the endpoint owner decisions differ.

This gives a Euclidean fast-context displacement radius.

R_ctx is intentionally called a **susceptibility radius**, not a prediction.
It measures how close the current latent slow pair is to some context in which
its difference can be expressed.

## Population split

Among the 17 silent transitions:

- **1** is already fast-masked under the shared fast midpoint, so R_ctx = 0;
- **16** are geometrically dormant under the shared fast midpoint.

Among those 16 dormant states:

- **1** re-expresses as different owners on the next actual step;
- **15** remain owner-equal.

## R_ctx on the dormant states

Across all 16 dormant states:

- minimum: **0.00323757**;
- median: **0.0455063**;
- maximum: **0.102755**.

The single next-step re-expression state is:

- root **242023899**;
- environment **1**;
- step **4**;
- R_ctx = **0.00323757**;
- rank: **1 / 16** by smallest radius.

The 15 dormant states that remain silent have:

- minimum R_ctx: **0.0233407**;
- median: **0.0488657**;
- maximum: **0.102755**.

Thus the one observed re-expression state is separated from the next-smallest
dormant radius by roughly a factor of seven.

This is a rank observation from one positive event, not evidence for a
calibrated threshold.

## Robustness to a broader boundary search

A second calculation enumerates all different-owner handle-pair score-tie
slabs, not only boundaries adjacent to the current active handle, and validates
candidate shifts using the exact endpoint decisions.

Across the 16 dormant states, the maximum absolute difference between the
active-cell R_ctx and this broader all-pair slab radius is only:

**7.13e-10**.

The ordering and the re-expression minimum are unchanged.

This substantially reduces the concern that the result is an artifact of one
particular active-handle representation.

## Retrospective shared-context motion check

For validation only, the actual next shared fast-midpoint motion was compared
with the current-state R_ctx geometry.

In the re-expression case:

- shared fast-midpoint movement norm: **0.17167**;
- R_ctx: **0.00323757**;
- movement norm / radius: **53.0**;
- signed movement along the nearest validated dangerous direction:
  **0.005694**, about **1.76 R_ctx**;
- moving only the shared fast midpoint to its next value while freezing the
  current two slow states already produces different endpoint owners.

Across all 16 dormant states, this
"next shared fast midpoint + current slow states" reconstruction matches the
actual next-step owner-equal versus owner-different classification in
**16 / 16** cases.

This supports the earlier mechanism that shared context motion can expose a
preserved latent slow difference.

## Why R_ctx is not a threshold

One dormant state that remains behaviorally silent has signed progress along
its nearest local dangerous normal greater than its local R_ctx.

This is not a contradiction. The actual shared-context move is large enough to
traverse multiple cells in the piecewise decision arrangement. It can cross a
local disagreement boundary and later cross another boundary before reaching
the final endpoint, leaving both final endpoint owners equal.

Therefore:

- R_ctx measures **nearest susceptibility**;
- it does not encode the full future path through the decision arrangement;
- "movement > R_ctx" is not a sufficient re-expression rule.

Once context movement is large relative to local cell scale, endpoint decision
geometry or the full path is required.

## Two-axis silent-memory state description

The spent-root evidence now supports a compact descriptive pair:

1. **masking mode**
   - fast-masked: shared fast midpoint already exposes different owners;
   - geometrically dormant: shared fast midpoint still yields the same owner.

2. **context susceptibility radius R_ctx**
   - for dormant states, distance to the nearest validated shared-context
     exposure of the slow difference.

This is stronger than slow-separation magnitude alone. A large slow difference
can remain silent, while a smaller one can sit very close to a context-sensitive
decision boundary.

## Interpretation boundary

Only one dormant re-expression event exists in this population.

Consequently:

- do not define a formal cutoff from 0.00323757 or from the 0.02334 gap;
- do not interpret the rank separation as an estimated probability;
- do not use R_ctx alone to predict a large future context move.

The current evidence supports R_ctx as a **state-only susceptibility
coordinate**, not yet as a prospective predictor.

## Next question

The next useful step is no longer to invent another scalar from these 17
outcomes.

A stronger prospective route would specify, independently of the residual
cases, a distribution or deterministic family of **shared context probes** and
measure an observability profile of the latent slow pair, for example:

- minimum context radius;
- fraction of canonical probe directions that expose different owners by a
  fixed radius;
- owner-diversity reached under a fixed shared-context shell.

That could turn susceptibility into a pre-outcome observability object without
depending on the realized future trajectory.

Only after such a probe family is specified independently should fresh roots
be considered.

## Files

- audit:
  `experiments/ei_basin003_context_sensitivity.py`;
- raw:
  `runs/ei-basin003-context-sensitivity-spent-v1/`.
