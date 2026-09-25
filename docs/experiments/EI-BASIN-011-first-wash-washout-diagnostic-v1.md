# EI-BASIN-011 first-wash geometry washout diagnostic v1

Status: **SPENT-STATE DIAGNOSTIC / EI-BASIN-011 VERDICT UNCHANGED**

EI-BASIN-011 is formally closed as **NO-SUPPORT**.

This diagnostic uses only the 68 spent causal-eligible EI-BASIN-011 states to
understand why the preregistered fast-context intervention failed to change
future re-expression in the expected direction.

It does not alter, rescue, or reopen the EI-BASIN-011 verdict.

## Question

The causal intervention successfully created a substantial pre-future q50
contrast:

    q_low < q0 < q_high

However, the frozen prospective future begins with a shared natural wash before
the first future decision.

The diagnostic asks:

> how much of the imposed low/high q50 geometry survives that first shared wash?

## Procedure

For every spent causal state and each of its 16 matched future environments:

1. reconstruct the exact low-q50 and high-q50 intervention arms;
2. keep the fixed slow states unchanged;
3. apply the exact first shared future wash used by EI-BASIN-011 to both
   branches within each arm;
4. before any future owner decision or chapter:
   - recompute q50 in the low arm;
   - recompute q50 in the high arm;
   - measure whether the original ordering remains;
   - measure signed and absolute q50-gap retention;
   - measure Euclidean fast-context arm separation retention.

No future re-expression outcome is used in this diagnostic.

Population:

- causal states: **68**
- matched environment pairs: **1088**

## Ordering survival

Before the future wash, every causal state satisfies by construction:

    q_low < q_high

After the first matched future wash, this ordering is preserved in only:

    **386 / 1088 = 35.48%**

Per-state ordering-preservation fraction:

- median: **0.34375**
- minimum: **0.0**
- maximum: **0.875**

Thus the low/high q50 treatment ordering is not stable under the very first
shared natural future update.

## Signed q50-gap retention

Define:

    gap0 = q_high_pre - q_low_pre > 0
    gap1 = q_high_postwash - q_low_postwash

Signed retention:

    gap1 / gap0

Across all 1088 matched environments:

- median: **0.0000**
- q10: **-0.7513**
- q90: **+0.7737**

Per-state mean signed retention:

- median: **+0.0041**
- q10: **-0.2606**
- q90: **+0.4034**

A median near zero means the imposed q50 ordering and separation are, on
average, almost entirely erased as a signed quantity before the first future
decision.

Negative values indicate ordering reversal.

## Absolute q50-gap retention

Using:

    |gap1| / gap0

the post-wash absolute geometry difference retains:

- median: **0.1474**
- q10: **0.0000**
- q90: **1.3659**

The broad q90 tail shows that some environments can regenerate or amplify a
large q50 difference, but the typical environment strongly contracts the
original intervention gap.

The key fact is therefore not simple deterministic shrinkage; the shared wash
both contracts and rotates/reorders the local observability geometry.

## Fast-context arm separation

The intervention begins with a symmetric nonzero fast-context separation
between the low/high arms.

After the first shared wash, Euclidean arm separation retention is:

- median: **0.2960**
- q10: **0.1554**
- q90: **0.4628**

So the underlying shared-fast treatment contrast itself is also strongly
contracted before the first prospective decision.

This is consistent with the q50 washout rather than q50 alone becoming unstable
while the raw treatment separation remains unchanged.

## Interpretation

The diagnostic strongly supports **intervention washout / coordinate
instability** as an explanation for EI-BASIN-011 NO-SUPPORT.

EI-BASIN-011 successfully changed q50 at treatment assignment, but the frozen
future process immediately applies a shared wash. By the time the first future
decision is actually made:

- the original low/high q50 ordering survives in only about one third of
  matched environments;
- the median signed q50 gap is approximately zero;
- the median absolute q50 gap is only about 15% of the imposed gap;
- the median raw fast-context arm separation is only about 30% of its initial
  value.

Therefore EI-BASIN-011 should not be interpreted as showing that a stable,
decision-time lower q50 has no causal effect.

The stronger and more precise conclusion is:

> a one-time pre-wash fast-context manipulation that lowers q50 is not a stable
> causal treatment under this prospective process, because the first natural
> wash usually destroys or reverses the treatment geometry before the first
> decision.

This explains why a predictive q50 measured on naturally arising states can be
useful while a transient fast-context intervention on q50 fails to alter
downstream behavior.

## What remains unresolved

This diagnostic does not prove that q50 itself is a causal mediator.

It leaves at least three possibilities:

1. **washout-only explanation**:
   stable decision-time q50 manipulation could still be causal if maintained
   through the future context update;
2. **slow-geometry explanation**:
   q50 mainly reports a latent slow-state relationship and changing only fast
   context cannot reproduce that causal structure;
3. **predictive-marker explanation**:
   q50 is useful for prediction but is not itself a manipulable mediator.

A future causal experiment must distinguish these possibilities prospectively.

It must not be framed as rescuing EI-BASIN-011.

## Best next causal design

A higher-information follow-up would intervene **after** the future shared wash
and immediately before the decision, or use a matched intervention that
prospectively restores/maintains the target q50 geometry at decision time.

Such a test should:

- retain the same fixed slow-state pair;
- keep intervention displacement/matching rules frozen;
- measure and gate decision-time q50 before outcomes;
- avoid selecting the intervention from observed future behavior;
- use new fresh roots and namespaces;
- preregister a causal estimand distinct from EI-BASIN-011.

That would test whether **decision-time observability geometry** has a causal
effect without the dominant first-wash treatment washout identified here.

## Files

- diagnostic runner:
  `experiments/ei_basin011_washout_diagnostic.py`
- diagnostic summary:
  `runs/ei-basin011-causal-geometry-heldout-v1/washout_diagnostic.json`
