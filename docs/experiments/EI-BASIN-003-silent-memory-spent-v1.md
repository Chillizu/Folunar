# EI-BASIN-003 silent-memory regime — spent-root v1

Status: **EXPLORATORY / SPENT FORMAL ROOTS ONLY**

This audit follows the owner-specific chapter-write geometry result. It reuses
the same spent 240M-243M roots and focuses only on transitions after a first
owner split where the two branches have subsequently returned to the same
current owner.

The frozen EI-BASIN-003 formal result remains **38 / 40 NO-GO**. No fresh
formal roots, success threshold, or rescue criterion are introduced.

## Population

Across the 11 residual futures that ever show owner divergence, there are
**17** post-first-split transitions whose current owner decisions are equal.

These are the silent-memory transitions: behavior is currently the same even
though the internal states may still differ.

Of the 17:

- **16** remain owner-equal at the next decision;
- **1** re-expresses as an owner split at the next decision.

## Latent slow-state retention during behavioral equality

Behavioral reconvergence does not imply slow-state convergence.

Across the 17 silent transitions:

- median pre-transition slow separation: **0.54010**;
- range: **0.03872 to 0.89335**.

The shared same-owner chapter usually preserves that latent difference rather
than erasing it:

- median post-chapter / pre-chapter slow-separation ratio:
  **0.999993**;
- **14 / 17** retain at least 90% of the previous slow separation;
- **12 / 17** retain at least 99%.

There are exceptions: some same-owner chapters can substantially contract or
expand the latent separation. The observed retention-ratio range is
approximately **0.102 to 1.838**.

The matched wash is even cleaner in this spent set:

- slow-separation change due to the wash is numerically zero in
  **17 / 17** silent transitions.

Thus, in this regime, matched wash acts on fast state while leaving the slow
memory separation unchanged.

## Direct re-expression case

There is one next-step re-expression among the 17 silent transitions.

World/environment:

- root **242023899**, environment **1**;
- current silent step: **4**;
- current owners: **[7, 7]**;
- next owners: **[7, 3]**.

The slow-state separation is exactly preserved throughout the transition:

- before shared chapter: **0.3460408**;
- after shared chapter: **0.3460408**;
- after matched wash: **0.3460408**.

The shared chapter also produces zero differential slow write:

- chapter slow-write difference norm: **0.0**.

So the re-expression is not caused by writing a new branch difference.

### Boundary motion

At the current silent decision, nearest owner-boundary distance is:

- **|t| = 1.0971** — just outside the pair.

After the shared same-owner chapter:

- **|t| = 1.6104** — the chapter moves the decision geometry farther away.

After the matched wash:

- **|t| = 0.8484** — the boundary moves inside the pair and the branches
  re-express different owners.

The matched wash itself does not change slow separation.

### Fast-difference control

At the next decision, replacing the two branch fast states by their shared
fast midpoint while retaining their two slow states still yields different
owners:

- no-fast-difference owners: **[7, 3]**.

Therefore branch-specific fast separation is not required for the re-split.

The clean interpretation is:

> a previously amplified latent slow difference remains silent while the full
> decision geometry is unfavorable; a later **shared** wash moves the common
> fast-state midpoint so that an owner boundary crosses the preserved slow
> separation, making the old difference behaviorally visible again.

This is a direct spent-root example of **latent memory -> behavioral silence ->
shared-context re-expression**.

## Silent memory can also be fast-masked

A different silent transition shows another mechanism.

Root **243003907**, environment **2**, step **6**:

- actual current owners: **[4, 4]**;
- slow separation: **0.87959**;
- fast separation: **0.42250**;
- with branch-specific fast difference removed, owners become **[2, 4]**.

So in this case the slow states alone, under a shared fast midpoint, would
already express different owners, while the actual branch-specific fast states
make the endpoint decisions coincide.

This is a different kind of behavioral silence:

> the latent slow difference is already decision-relevant, but transient fast
> state masks it.

The shared subsequent chapter and wash leave the actual branches owner-equal
through the observed horizon.

## Two forms of silence

The spent evidence therefore supports at least two descriptive silent-memory
modes:

1. **geometric dormancy** — the preserved slow difference lies within one
   owner-decision cell under the current shared context; later shared context
   motion can move a boundary across it and re-express the memory;
2. **fast masking** — the slow-state difference would be behaviorally visible
   under a shared fast midpoint, but branch-specific fast state cancels or
   overrides that expression at the actual decision.

These are observations from a very small residual set, not a complete taxonomy.

## Updated mechanism

The current mechanism can now be refined to:

    small residual susceptibility
      + shared midpoint motion
      -> first owner split
      -> different owner-specific experiences
      -> amplified slow-state re-encoding
      -> behavior may diverge or reconverge
      -> latent slow difference often survives reconvergence
      -> shared context or fast-state geometry can mask/unmask it
      -> later behavioral re-expression is possible.

The important conceptual separation is:

- **state persistence**: the internal difference remains;
- **behavioral expression**: the current decision geometry exposes it.

These are not equivalent.

## Interpretation boundary

This is a retrospective spent-root audit.

Only one direct re-expression event is available in this residual population,
so no frequency, hazard rate, or prospective threshold should be inferred.

The exact re-expression mechanism in that case is unusually clean, but it
should be treated as a mechanistic example, not yet a general law.

## Next question

The next high-information direction is to move from isolated silent examples to
a prospective-style **context sensitivity** quantity on spent roots.

A useful candidate would characterize, for an owner-equal pair with fixed slow
separation, how much shared fast-midpoint motion is required to reach a
different-owner endpoint configuration.

Before any fresh formal run, this quantity should be defined geometrically from
the current state alone and tested retrospectively across all silent
transitions without tuning to the single re-expression outcome.

## Files

- audit:
  `experiments/ei_basin003_silent_memory.py`;
- raw:
  `runs/ei-basin003-silent-memory-spent-v1/`.
