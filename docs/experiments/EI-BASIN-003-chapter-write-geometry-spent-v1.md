# EI-BASIN-003 owner-specific chapter-write geometry — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This audit follows the k=45 crossing-coordinate and post-split amplification
results. It reuses the same spent 240M-243M roots and the same 11 futures with
an owner divergence.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**. No fresh
formal roots, success threshold, or rescue criterion are introduced here.

## Question

At the first owner split, the two branches still have the same fast state but
choose different owners. Each branch then receives that owner's chapter,
followed by a quiet tick that can write different content into the slow state.

This audit isolates those owner-specific slow writes and asks whether they
explain the geometry of the immediately following decision.

## Slow-write amplification at the first split

Let

- pre_sep be the slow-state separation immediately before the first split;
- write_old / write_new be the slow increments produced by the two selected
  owner chapters;
- induced_write_diff = write_new - write_old.

At the next decision, projected onto the nearest owner-decision boundary
normal:

- median |pre_sep projection|: **0.000710**;
- median |induced write-difference projection|: **0.14745**;
- median |next slow-separation projection|: **0.14758**.

For most cases, the induced write-difference projection accounts for almost
all of the next slow boundary projection. The median write/next-slow projection
ratio is close to 1.

Thus the original narrow susceptibility direction triggers the first discrete
split, but the owner-specific chapter feedback then writes a much larger
slow-state difference aligned with the next decision geometry.

## Immediate persistence versus reconvergence

Of the 11 first owner splits:

- **7** remain owner-divergent at the next decision;
- **4** immediately choose the same owner again.

The persistent group has larger typical induced slow-write geometry:

- median induced write-difference norm: **0.854** versus **0.515**;
- median |write projection onto next boundary normal|:
  **0.2055** versus **0.0332**;
- median write/boundary cosine: **0.241** versus **0.0859**.

However, magnitude alone does not separate the groups. One immediately
reconverged case has |write projection| approximately **0.457**, larger than
most persistent cases. Persistence depends on the position of the pair
relative to the full decision envelope, not merely write magnitude.

## Counterfactual geometry

Several exact geometric counterfactuals were evaluated at the next decision.

### Remove fast branch difference

Replace both branch fast states with their shared fast midpoint while keeping
the actual post-chapter slow states.

Result:

- persistent cases still owner-divergent: **7 / 7**;
- reconverged cases still owner-same: **4 / 4**.

The branch-specific fast difference is therefore not required for the
immediate next-step classification in these 11 spent cases.

### Remove the pre-split slow residual

Replace the pre-split slow pair by its common midpoint, then add the actual two
owner-specific slow writes.

With the actual next fast states:

- persistent: **7 / 7** remain owner-divergent;
- reconverged: **4 / 4** remain owner-same.

So the tiny original residual that triggered the first split is no longer
required to reproduce immediate persistence after the owner-specific write.

### Remove both pre-split residual and fast branch difference

Keep only:

- the shared pre-split slow midpoint;
- the shared next-step fast midpoint;
- the two owner-specific chapter slow writes.

This write-only reconstruction still reproduces the exact next endpoint
decision-divergence pattern:

- persistent: **7 / 7** owner-divergent;
- reconverged: **4 / 4** owner-same.

The corresponding write-only owner-boundary distances are separated on these
spent cases:

- persistent: **0.00023 to 0.720**;
- reconverged: **1.093 to 241.80**.

This is retrospective evidence, not a prospective threshold.

## Common versus differential write components

Decompose the two owner-specific writes into:

- common write = their average, which shifts the pair midpoint;
- differential write = half their difference, which changes pair separation.

Neither component alone reproduces the full pattern:

- common-only boundary entry: **5 / 7** persistent, **0 / 4** reconverged;
- differential-only boundary entry: **6 / 7** persistent, **2 / 4**
  reconverged;
- both components together: **7 / 7** persistent, **0 / 4** reconverged.

In two reconverged cases the differential component alone would place a
boundary between the pair, but the common component moves the pair so that the
full owner-specific write no longer leaves different endpoint owners.

Therefore owner-specific chapter feedback has two coupled geometric roles:
it changes both the branch separation and the shared midpoint.

## The mechanism does not reset every step

A second audit tested whether the same write-only reconstruction can be
recursively applied at every later transition after the first split.

Across **56** post-first-split transitions with a next decision:

- direct recomputation of the actual endpoint decisions matches **56 / 56**;
- removing fast branch difference still matches **51 / 56**;
- replacing accumulated history by only the current step's chapter writes
  matches **38 / 56**.

For the 39 transitions whose current owners are already different,
current-write-only matches only **23 / 39**.

Thus the first split is a special state-reencoding event, but later dynamics
are path-dependent: accumulated slow and sometimes fast history matters.
The system cannot be reduced to a memoryless
"current owner pair -> current writes -> next decision" rule.

The nearest-boundary-inside-pair test also ceases to be an exact endpoint
criterion once the pair becomes wide. It matches 55 / 56 later transitions
rather than 56 / 56 because a wide line segment can cross multiple owner cells
and end with the same owner after crossing out and back. Exact endpoint
decisions must be used in that regime.

## Silent latent memory

Behavioral reconvergence does not necessarily erase the latent state
difference.

One spent future provides a direct example:

- first split at step 3;
- branches choose the same owner again at step 4;
- slow-state separation at step 4 remains approximately **0.346**;
- the branches split again at step 5 without first collapsing that latent
  separation.

Across the recursive audit there is exactly one such next-step re-split among
17 post-first-split transitions whose current owners are equal.

This is descriptive evidence for a behaviorally silent internal difference
that can later re-enter the decision geometry.

## Updated mechanism

The most compact current mechanism is:

    broad local slow-score landscape
      + narrow residual susceptibility
      + shared future midpoint motion
      -> first owner-boundary split
      -> different owner-specific chapters
      -> coupled common + differential slow writes
      -> large slow-state re-encoding
      -> immediate persistence or reconvergence from decision geometry
      -> accumulated path-dependent state
      -> later persistence, silence, or re-expression.

This sharpens the earlier hybrid-dynamics interpretation. The first split
acts less like a one-off observation and more like a branching write event:
a small pre-existing difference selects different experiences, and those
different experiences are then consolidated into a much larger slow-state
difference.

## Interpretation boundary

All results here are retrospective and use only spent formal roots.

The exact 7/7 versus 4/4 write-only reconstruction is striking but comes from
only 11 owner-divergent futures. It must not be converted into a fresh formal
success threshold or general probability claim.

The recursive audit also shows why such a conversion would be premature:
after the first write event, accumulated state history matters and the
write-only reduction stops being globally sufficient.

## Next question

The next high-information direction is to characterize the **silent-memory
regime** more directly:

- when behavior reconverges after a split, how much of the amplified slow
  difference survives;
- which parts of that difference remain aligned with future owner-decision
  normals;
- under what future shared inputs it becomes behaviorally expressed again.

A prospective contract should only be considered after a compact
pre-outcome quantity can be specified independently of these residual cases.

## Files

- first-split write geometry:
  `experiments/ei_basin003_chapter_write_geometry.py`;
- recursive audit:
  `experiments/ei_basin003_recursive_write_boundary.py`;
- raw first-split geometry:
  `runs/ei-basin003-chapter-write-geometry-spent-v1/`;
- raw recursive audit:
  `runs/ei-basin003-recursive-write-boundary-spent-v1/`.
