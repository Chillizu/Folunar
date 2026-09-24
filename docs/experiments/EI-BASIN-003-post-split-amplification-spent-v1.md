# EI-BASIN-003 post-split amplification audit — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This audit follows the k=45 crossing-coordinate dynamics result. It reuses the
same spent 240M-243M roots and does not run fresh futures.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**.

## Why only 4 / 11 owner splits change capture

The previous wording that the other seven splits were "absorbed" was too
coarse. The formal capture metric counts only the initial consecutive run of
the selected owner:

    capture = number of leading future steps whose owner == selected_owner.

Therefore an owner split changes capture only if two conditions both hold:

1. every step before the first split is still selected-owner on both branches;
2. at the first split, exactly one branch remains selected-owner.

This rule matches the spent k=45 data exactly:

- owner-divergent futures: **11**;
- capture-residual futures: **4**;
- the gate above is true in **4 / 4** capture-residual futures;
- it is true in **0 / 7** capture-neutral owner-divergent futures;
- equivalence across all 11 cases: **11 / 11**.

So the 4-versus-7 split is primarily a property of the capture statistic, not
evidence for two distinct dynamical regimes.

The four capture-residual futures themselves span very different persistence:

- post-split owner-difference fractions:
  **1/6, 7/7, 1/8, 5/6**.

Conversely, capture-neutral cases include trajectories that remain different
for all remaining steps.

Therefore capture difference must not be used as a generic synonym for
post-split dynamical persistence.

## Latent-state amplification

At the first owner split, the two states still have the same fast state. The
different owner choices then apply different chapters. Because chapters end in
a quiet tick, the owner-specific fast update can write different content into
the slow state before the next decision.

Comparing slow-state separation at the first split with the next decision step:

- all 11 divergent futures have a next step available;
- median separation gain: **22.33x**;
- range: **1.11x to 31.57x**;
- **10 / 11** exceed **10x**.

Thus a first discrete owner split usually produces a large latent slow-state
amplification.

However, this amplification is not sufficient for immediate behavioral
persistence. The four cases that choose the same owner again on the very next
step have slow-separation gains:

- **18.22x**
- **1.11x**
- **10.20x**
- **27.17x**

while the seven immediately persistent cases range from roughly **10.65x to
31.57x**.

The ranges overlap strongly. A large internal separation can therefore remain
behaviorally silent under the next decision geometry.

## Behavioral persistence

Among the 11 first owner splits:

- **7** remain owner-divergent on the immediately following step;
- **4** immediately reconverge to the same owner.

At the next decision step:

- all **7 / 7** immediately persistent cases still have a full owner-changing
  boundary inside the pair endpoints (nearest |t| <= 1);
- all **4 / 4** immediately reconverged cases have that boundary outside the
  endpoints.

This boundary statement is contemporaneous, not prospective: it describes the
next-step decision geometry after the owner-specific chapter feedback and
matched future wash have already occurred.

Several trajectories can also reconverge and later diverge again. Therefore
behavioral persistence is not identical to monotone state separation.

## Three distinct layers

The spent-root results support separating three concepts:

1. **capture-metric impact** — a bookkeeping gate determined by whether the
   first split interrupts the initial selected-owner streak;
2. **latent-state amplification** — owner-specific chapter feedback usually
   increases slow-state separation by an order of magnitude or more;
3. **behavioral persistence** — whether the evolving full-state pair continues
   to straddle owner-changing boundaries on later decision steps.

These layers are related but not interchangeable.

A compact mechanism is now:

    broad matched slow landscape
        + persistent narrow susceptibility
        + shared midpoint motion
        -> first owner-boundary crossing
        -> different owner-specific chapter updates
        -> large latent slow-state separation
        -> later decision-envelope geometry
        -> persistent split, temporary reconvergence, or later re-splitting.

Capture duration reads out only one special case of this process: a split that
interrupts the initial selected-owner run asymmetrically.

## Interpretation boundary

This is a retrospective decomposition of spent outcomes. It does not identify
a prospective scalar that predicts persistence before the split.

In particular:

- next-step owner-boundary |t| <= 1 is a contemporaneous description of the
  next decision, not a preregistered predictor;
- large slow-state amplification is common but not sufficient for persistent
  owner divergence;
- the sample contains only 11 owner-divergent futures, so subgroup rates should
  not be promoted to general probabilistic laws.

Do not open a fresh formal persistence contract from these post-hoc quantities.

## Next question

The next useful spent-root diagnostic is to study the **owner-specific chapter
write geometry** at the first split.

The key question is whether the difference between the two chosen owners'
chapter-induced slow writes, projected onto the subsequent decision-envelope
normals, explains why some amplified latent separations stay behaviorally
active while others become silent or later reappear.

This should remain descriptive until a compact prospective quantity can be
specified without choosing it from the 11 residual outcomes.

## Files

- audit:
  `experiments/ei_basin003_post_split_amplification.py`;
- raw summary:
  `runs/ei-basin003-post-split-amplification-spent-v1/`.
