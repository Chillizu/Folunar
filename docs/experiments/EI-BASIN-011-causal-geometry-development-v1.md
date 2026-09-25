# EI-BASIN-011 causal q50 geometry intervention — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-010 STATES ARE SPENT**

This development phase defines a paired causal intervention on the current
shared fast-context geometry while preserving the latent slow-state pair
exactly.

No prospective future re-expression outcome is inspected during intervention
development.

## Causal target

Prior EI-BASIN experiments established that q50:

- predicts future re-expression prospectively;
- transfers across context intervention families;
- transfers across memory-generation mechanisms;
- adds information beyond slow-separation/history;
- improves frozen held-out probability scoring.

EI-BASIN-011 asks a different question:

> if current q50-relevant observability geometry is deliberately changed while
> the slow states, slow separation, discovery history and baseline shared owner
> are held fixed, does future re-expression move in the predicted direction?

## Intervention construction

Start from a naturally discovered dormant state with shared fast midpoint
`f0`, fixed slow states `s_old` and `s_new`, and baseline canonical q50
`q0`.

1. Compute all frozen canonical +/- decision-relevant rays.
2. Compute first-exposure radius on every finite ray.
3. Select the finite ray whose first-exposure radius is closest to q0.
4. Tie-break deterministically by:
   - lowest canonical axis index;
   - + sign before - sign.
5. Let its unit direction be `d`.
6. Construct symmetric fast-context endpoints:

       f_plus  = f0 + alpha * q0 * d
       f_minus = f0 - alpha * q0 * d

7. Slow states are not changed.

Thus both candidate arms have exactly the same context displacement norm from
baseline and exactly the same latent slow-state pair.

## Prelisted development alpha values

Before inspecting feasibility:

- 0.10
- 0.25
- 0.40
- 0.50

Development evaluates only:

- whether both endpoints remain dormant with the same shared owner as baseline;
- q50 at both endpoints;
- q50 separation;
- whether baseline q50 lies between endpoint q50 values.

No future outcome is generated or inspected.

## Spent EI-BASIN-010 feasibility

Population: 97 spent EI-BASIN-010 primary states.

### alpha = 0.10

- same-owner symmetric feasibility: **89 / 97**
- median relative q50 gap: **0.0963**
- q10-q90 relative gap: **0.0215 - 0.2000**
- baseline q50 bracketed: **68 / 89**

### alpha = 0.25

- same-owner symmetric feasibility: **84 / 97**
- median relative q50 gap: **0.2004**
- q10-q90 relative gap: **0.0400 - 0.5278**
- baseline q50 bracketed: **68 / 84**
- median absolute q50 gap: **0.2263**

### alpha = 0.40

- same-owner symmetric feasibility: **75 / 97**
- median relative q50 gap: **0.3095**
- baseline q50 bracketed: **60 / 75**

### alpha = 0.50

- same-owner symmetric feasibility: **66 / 97**
- median relative q50 gap: **0.3414**
- baseline q50 bracketed: **47 / 66**

## Frozen alpha choice

Freeze:

    alpha = 0.25

Reason:

- alpha 0.10 retains more states but produces substantially weaker geometry
  separation;
- alpha 0.40 and 0.50 lose materially more same-owner local feasibility;
- alpha 0.25 retains 84/97 same-owner states while producing approximately
  20% median q50 separation.

This choice uses geometry only.

## Frozen causal-state viability guard

For a fresh state to enter the causal paired comparison, both symmetric
endpoints must satisfy all of:

1. endpoint branch decisions agree with each other;
2. endpoint common owner equals the original baseline common owner;
3. endpoint q50 values are finite;
4. defining q_low = min(q_plus, q_minus) and q_high = max(...):

       q_low < q0 < q_high

5. relative geometry separation:

       (q_high - q_low) / q0 >= 0.05

The 5% guard excludes interventions whose measured q50 effect is nearly
numerical/no-op.

On spent EI-BASIN-010 states with alpha 0.25:

- bracketed + >=5% gap: **66 / 97**
- block counts: **15 / 16 / 19 / 16**

For comparison:

- bracketed without the 5% guard: 68 / 97;
- bracketed + >=10% gap: 57 / 97.

Therefore the 5% guard removes only two otherwise bracketed states and is a
minimal nontrivial-intervention guard rather than an aggressive effect-size
filter.

## Arm labeling

The two symmetric endpoints are labeled only after their pre-outcome q50 values
are computed:

- **low-q50 arm** = endpoint with smaller q50;
- **high-q50 arm** = endpoint with larger q50.

This label is based entirely on the intervention's measured geometry before
future outcomes.

Both arms:

- use identical slow states;
- have identical slow separation;
- share identical discovery history;
- start the same Euclidean fast-context distance from f0;
- retain the same exact baseline shared owner.

## Proposed held-out causal outcome

Reuse the already established prospective shared-natural future process:

- 16 independent future rollouts per arm;
- horizon 4;
- within each environment, low/high arms receive the exact same future wash
  seed sequence;
- within each arm, both branches receive the same wash;
- re-expression = first owner divergence.

Primary per-state causal contrast:

    Delta_i = rate_low_q50 - rate_high_q50

Expected causal direction:

    Delta_i > 0

A fresh contract should use a one-sided paired state-level sign-flip/randomized
label test on mean Delta.

## Interpretation boundary

This intervention changes the **current shared fast-context geometry**, not the
latent slow states.

Therefore a successful held-out result would support a causal role for current
observability geometry in re-expression susceptibility while slow-state
magnitude/history are held fixed.

It would not establish that q50 itself is a mechanistic mediator, nor that the
effect transfers outside this model/process.

## File

- development runner:
  `experiments/ei_basin011_causal_geometry_dev.py`
