# EI-BASIN-005 controlled dormant-state generator — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-004 ROOTS ARE SPENT**

This development audit uses the already-spent EI-BASIN-004 fresh roots only to
redesign population generation after EI-BASIN-004 v1 ended INCONCLUSIVE from
population scarcity.

It does **not** read or analyze the eight EI-BASIN-004 primary X/Y association
records. No q50-to-probe-outcome association is computed.

## Scarcity decomposition from EI-BASIN-004 generation metadata

Among 128 EI-BASIN-004 worlds:

- 107 passed the frozen k=45 geometry;
- 93 / 107 had **no natural owner divergence at all** across 16 natural future
  environments;
- 14 / 107 had at least one natural owner divergence;
- 8 / 107 naturally yielded a geometrically dormant silent state;
- 1 / 107 yielded at least one fast-masked silent candidate.

Thus the dominant attrition occurs **before** silent-memory formation:
the natural future rarely triggers the first owner split.

The redesign therefore does not relax the dormant-state definition. It replaces
the rare natural first split with a controlled, state-only induction.

## Development generator

For each k=45-valid world:

1. reconstruct the same k=45 matched slow-state pair;
2. use the exact shared fast midpoint as the common context;
3. if the endpoint owners already differ, use that context directly;
4. otherwise compute the current-state local context susceptibility geometry and
   move the shared fast context across the nearest validated different-owner
   boundary;
5. require the exact endpoint owner decisions to differ;
6. apply one real owner-specific chapter to each branch with quiet consolidation;
7. keep the resulting two slow states fixed;
8. first test the exact shared midpoint of the two post-chapter fast states as a
   dormant context;
9. if the owners still differ, test up to 16 deterministic independent
   conditioning washes from that same shared midpoint and select the first
   context whose exact endpoint owners agree.

Conditioning washes never call quiet_tick and do not change slow state. They
serve only to select a shared context in which an already-created latent slow
difference is behaviorally dormant.

The development conditioning namespace is label-derived and spent:

    EI-BASIN-005-generator-dev-v1:conditioning
    namespace = 1803317885

It must not be reused for a held-out test.

## Development yield

On the 128 spent EI-BASIN-004 worlds:

- controlled dormant states produced: **76**;
- block distribution: **22 / 18 / 19 / 17**;
- d-norm gate: **20**;
- identity/numeric guard: **1**;
- no validated induction boundary: **8**;
- no dormant context within the fixed 16-wash bank: **23**.

Dormant-context source among the 76 successes:

- post-chapter shared fast midpoint: **61**;
- conditioning wash: **15**.

For the 15 conditioning-wash successes, the selected wash is always the first
eligible wash under the fixed ascending index rule.

## Slow-memory amplification

The controlled first split is followed by the actual owner-specific chapter
mechanism rather than a synthetic slow-state edit.

Across the 76 generated dormant states:

- median post/pre slow-separation gain: **20.37x**;
- range: **1.0x to 38.26x**;
- **68 / 76** exceed **10x**.

No amplification threshold is imposed. Slow amplification is a measured
property, not an eligibility criterion.

## Canonical observability profile eligibility

All 76 generated dormant states support the already-frozen canonical
shared-context profile:

- primary profile eligible: **76 / 76**;
- finite-ray fraction minimum: **0.90625**;
- median: **0.95833**;
- maximum: **1.0**;
- finite-ray q50 range: **0.01137 to 2.80070**;
- finite-ray q50 median: **1.14651**.

This check uses no independent shared-wash re-expression outcome.

## Development conclusion

The population scarcity in EI-BASIN-004 v1 is not evidence that dormant latent
memory is intrinsically too rare to study. It is primarily a consequence of
requiring a natural future trajectory to trigger the first owner split.

A controlled split induction followed by the same real owner-specific chapter
writes produces a much larger, block-balanced dormant-state population without
relaxing the dormant-state definition or directly editing slow memory.

The next held-out experiment may therefore test the same q50 observability
hypothesis on **controlled latent-memory states**, provided that:

- induction, conditioning, and outcome probes use separately frozen mechanisms
  and namespaces;
- the conditioning bank is fixed before fresh data;
- only one state per world is admitted;
- independent probes are not used during state selection;
- EI-BASIN-004 v1 remains closed and INCONCLUSIVE.

## File

- development runner:
  `experiments/ei_basin005_generator_dev.py`.
