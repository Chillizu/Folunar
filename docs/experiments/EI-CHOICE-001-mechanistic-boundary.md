# EI-CHOICE-001 Mechanistic Boundary Note

Status: **NO-GO — endogenous choice favors currently strong dispositions, not higher immediate counterfactual consolidation value**

Date: 2026-09-20

## What was tested

From one frozen post-K8 EI-008 state, the candidate first makes its ordinary
neutral pooled choice.

Only after that choice is frozen, the evaluator restores eight byte-identical
clones and asks:

> what exact slow write would occur if each of the eight dispositions were the
> one reexperienced now?

This removes differences in:

- candidate state;
- capacity;
- acquisition history up to the choice;
- current fast state;
- current slow state;
- current eligibility state;
- evaluator timing.

The only counterfactual difference is which disposition receives one complete
replay before ordinary quiet consolidation.

## Result

The selected target is **not** prospectively favored by the exact slow-write
consequence.

Self-value advantage:

**-0.05249**

95% CI:

**[-0.08548,-0.01785]**

All four blocks are negative.

Mean self-value rank:

**4.99 / 8**

Top-1 rate:

**7.0%**

Global slow-value advantage is also negative in all four blocks, although the
pooled CI crosses zero:

**-0.00213**, CI **[-0.00763,+0.00317]**.

By contrast, current slow competence of the selected disposition is strongly
higher than alternatives:

**+0.09129**, CI **[+0.04738,+0.13281]**.

## Updated mechanism picture

The strongest current controlled picture is now:

`causal history`
→ fast affine dynamics
→ threshold history
→ resettable eligibility `Q`
→ exact slow write `P_Q(d-s)`
→ finite affine replacement capacity
→ current retained score geometry
→ endogenous selection
→ reexperience
→ consolidation-driven turnover.

The new result blocks one tempting extra arrow:

`endogenous selection -> prospective consolidation utility`

That arrow is not supported.

## Why this matters for §38

Earlier EI-LIFE experiments showed behavior that can look superficially
interest-like:

- repeated return;
- self-reactivation;
- attention turnover;
- heterogeneous recurrence;
- persistent competence.

EI-CAP-002 then showed that finite shared capacity and recency already explain a
large part of persistence/forgetting.

EI-CHOICE-001 now shows that the candidate's spontaneous choice is not choosing
the replay with better immediate future slow-state value.

Therefore one cannot rescue §38 by saying:

> perhaps the system is implicitly interested in what would be most useful to
> revisit.

At least for this frozen one-step consolidation definition, it is not.

## What remains open

This NO-GO does not prove that every possible long-horizon endogenous value is
absent.

A future study could still ask whether the selected target has a beneficial
consequence only after a longer sequence of future opportunities.

But that would need a newly preregistered same-state counterfactual horizon and
must beat:

- current-score capture;
- recency;
- affine shared-capacity replacement;
- immediate consolidation-value failure;
- random or matched reexperience controls.

No new target-specific state, interest score, age counter, recurrence counter,
or review scheduler should be introduced merely to rescue the claim.

FOUNDATION §38 remains **OPEN / exploratory**.
