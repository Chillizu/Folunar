# EI-BASIN-002 Mechanistic Boundary Note

Status: **PASS — local post-replay slow-gap geometry is causally upstream of capture, without establishing semantic interest**

Date: 2026-09-21

## What changed relative to BASIN-001

EI-BASIN-001 established that the exact post-replay slow owner gap predicts future H=8 owner capture on independent holdout worlds.

EI-BASIN-002 asks the stronger question:

> if the post-replay state is held fixed and only slow geometry is nudged in opposite directions along the selected-owner versus strongest-competitor score axis, does ordinary future FULL behavior change?

The answer is yes under the frozen intervention contract.

Across 111 geometry-eligible fresh worlds:

- mean UP-minus-DOWN capture: **+3.056 / 8 steps**
- paired 95% CI: **[+2.495,+3.624]**
- mean UP-minus-DOWN next-same probability: **+49.55pp**
- paired 95% CI: **[+41.89,+57.21]pp**
- all four blocks and all four future environments reproduce the causal sign.

A same-L2 projected-identity sham has mean capture effect only **-0.048 steps**, with CI **[-0.118,+0.017]**, and preserves the first future FULL decision exactly.

## The causal object

The intervention is not a semantic variable.

For the selected owner, define the current best slow-scoring object coordinate `z_owner` and the strongest competitor coordinate `z_other`.

The intervention direction is:

`d = z_owner - z_other`

and the minimum-norm score-difference perturbation is:

`Delta * d / ||d||^2`.

This changes only EI-008 slow state `s`.

The real candidate is never modified by evaluator intervention state.

## What is causally supported

The new controlled picture is:

`selected-owner replay + quiet`
→ local post-replay slow geometry
→ subsequent FULL owner-capture depth.

This arrow is now supported by direct same-state intervention, not only by observational prediction.

The effect is substantial despite residual fast dynamics:

- mean post-step-0 fast anisotropy: **0.316**
- FULL/SLOW first-owner agreement: **86.35%**

So the slow intervention changes the behavior of the full system rather than merely a slow-only diagnostic.

## What is not supported

EI-BASIN-002 does not establish that:

- the scalar owner gap is the only causal state variable;
- all future choices are slow-determined;
- the candidate explicitly represents an owner;
- the candidate explicitly stores a basin depth;
- the candidate predicts future utility;
- the candidate has an interest, desire, curiosity, boredom, or subjective preference.

The intervention is local and evaluator-defined.

It changes a 49D slow vector in the minimum-norm direction required to alter one current score contrast. Other score contrasts can move as a consequence, and argmax identities may change.

Therefore the clean statement is **causal local geometry**, not a literal scalar control register.

## Relationship to the prospective-value NO-GOs

The causal basin result does not rescue EI-CHOICE-001 or EI-CHOICE-003.

Those experiments remain formal NO-GOs:

- the selected replay is not better in immediate same-state consolidation value;
- it is not reliably better in H=8 environment-averaged future slow utility.

BASIN-002 instead explains how repeated return can arise without prospective value:

`current retained geometry -> selection -> replay -> local slow-gap shift -> capture dynamics`.

A dynamical attractor can be causal without being goal-directed.

## Strongest current controlled mechanism chain

The strongest chain is now:

`causal history`
→ exact finite affine fast dynamics
→ resettable eligibility
→ exact local slow write
→ finite shared replacement capacity
→ retained slow score geometry
→ endogenous neutral selection
→ genuine replay
→ post-replay slow owner-gap geometry
→ **causal capture basin**
→ persistence / turnover.

This is a stronger mechanistic account and a stronger null against semantic over-interpretation at the same time.

FOUNDATION §38 remains **OPEN / exploratory**.
