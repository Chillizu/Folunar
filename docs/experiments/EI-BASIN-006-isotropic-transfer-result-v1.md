# EI-BASIN-006 isotropic shared-fast transfer held-out result v1

Status: **SUPPORT**

This is the fresh transfer test preregistered in:

- `docs/experiments/EI-BASIN-006-isotropic-transfer-preregister-v1.md`
- preregistration commit:
  `b39316f Preregister EI-BASIN-006 isotropic transfer`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

The intervention-family development audit is:

- `docs/experiments/EI-BASIN-006-isotropic-pulse-development-v1.md`
- commit:
  `a35b1d7 Develop isotropic context pulse family`

EI-BASIN-003 remains **38 / 40 NO-GO**.
EI-BASIN-004 remains **INCONCLUSIVE**.
EI-BASIN-005 remains **SUPPORT** for the independent cached-wash outcome family.

## Transfer question

Does the state-only canonical finite-ray q50 observability coordinate transfer
from cached-wash shared contexts to a genuinely different intervention family:
direct, fixed-norm, isotropic shared fast-state pulses in the
decision-relevant subspace?

Primary predictor:

    X = finite canonical first-exposure radius q50

Primary outcome:

    Y = fraction of 64 direct isotropic shared-fast pulses that produce
        different endpoint owners

Pulse norm:

    1.0

No cached wash, chapter, quiet tick, or slow-state edit is used during outcome
probing.

## Fresh population

Exactly 128 fresh worlds were instantiated under the frozen root family:

- 500355622
- 510335717
- 520407801
- 530228387

Geometry:

- k=45 geometry valid: **113**
- d-norm gated: **15**

Primary exclusions:

- d-norm gate: **15**
- no validated induction boundary: **7**
- no dormant context in the frozen conditioning bank: **15**
- insufficient finite canonical probe rays: **1**

Primary-eligible controlled dormant states:

    **90**

Block counts:

- block 0: **22**
- block 1: **24**
- block 2: **21**
- block 3: **23**

The preregistered population gate required:

- at least 48 primary states total;
- at least 8 primary states in every block.

Both conditions passed.

Dormant-context source among selected states before the final profile exclusion:

- post-chapter shared midpoint: **63**
- conditioning wash: **28**

## Primary transfer result

The preregistered Spearman association is:

    rho = -0.6540325079

The preregistered one-sided block-stratified permutation test used:

- **100,000** permutations;
- RNG seed **662245329**;
- Y shuffled only within block.

Permutations at least as negative as observed:

    **0 / 100,000**

With the preregistered +1 correction:

    p = 9.99990000099999e-06

Frozen support rule:

- rho < 0
- one-sided p <= 0.05

Both conditions pass.

Therefore:

# **EI-BASIN-006 = SUPPORT**

## Outcome distribution

The isotropic-pulse re-expression outcome is non-degenerate:

- minimum: **0.0**
- median: **0.296875**
- mean: **0.29913**
- maximum: **0.6875**

Each state receives 64 independent direct pulse directions.

Endpoint-owner-pair diversity across those pulses is also broad:

- minimum distinct ordered owner pairs: **1**
- median: **11**
- mean: **10.96**
- maximum: **28**

Thus the transfer result is not produced by a trivial binary or saturated
pulse regime.

## Primary interpretation

The held-out result supports the transfer claim:

> states with smaller canonical q50 are more likely to re-express their latent
> slow-state difference under a direct isotropic shared-fast intervention,
> even though q50 was originally validated against a different cached-wash
> context family.

The observed rank association is stronger than in EI-BASIN-005:

- EI-BASIN-005 cached-wash outcome:
  rho approximately **-0.458**
- EI-BASIN-006 direct isotropic pulse outcome:
  rho approximately **-0.654**

These are different held-out populations and should not be treated as a formal
effect-size comparison. The relevant point is that the preregistered direction
and significance transfer across intervention families.

## Secondary descriptive results

Secondary analyses are descriptive only and do not affect the SUPPORT verdict.

Selected associations with isotropic-pulse re-expression rate:

- R_axis: **-0.5689**
- R_ctx: **-0.5544**
- finite-ray q10: **-0.6038**
- finite-ray q25: **-0.6395**
- finite-ray q75: **-0.6577**
- finite-ray q90: **-0.5575**
- induction radius: **-0.3786**
- slow-separation gain: **+0.3378**
- finite-ray fraction: **+0.2187**
- R_axis / R_ctx: **+0.0742**
- pulse endpoint-pair diversity: **+0.6528**

Large relative shell exposure is not a substitute for the radial predictor.
For example, the 16x R_ctx shell exposure fraction has a positive association
with the isotropic pulse outcome, while q50 and the radial quantiles are
negative.

This again supports a distinction between:

- radial distance to behavioral exposure;
- angular/context diversity once a sufficiently large intervention is applied.

## Implementation incident before the completed held-out run

The first attempt to execute the frozen EI-BASIN-006 fresh roots terminated
before producing any output summary or primary statistic.

Cause:

- the runner inherited an EI-BASIN-005 implementation assertion requiring the
  local secondary quantity R_ctx to be positive and finite;
- one fresh selected dormant state had no valid positive local R_ctx under that
  helper;
- the preregistered primary eligibility rule, however, depends on canonical
  finite-ray fraction and q50, not on R_ctx.

No root, pulse outcome, q50 association, population summary, or permutation
result had been emitted when the process terminated.

The implementation was corrected, without changing the preregistration, to:

- compute canonical rays and q50 independently of local R_ctx;
- leave R_ctx-dependent secondary shells undefined when R_ctx is unavailable;
- retain the frozen primary eligibility rule.

The fix was validated on spent roots and with an artificial infinite-R_ctx
smoke before rerunning the same frozen fresh root family.

Fix commit:

    0bb5bfa Handle undefined local R_ctx in EI-BASIN-006

In the completed fresh result, exactly one selected state has invalid local
R_ctx:

- root **530229387**
- finite-ray fraction **0.34375**
- primary eligibility: false
- frozen exclusion:
  `insufficient_finite_probe_rays`

Therefore that implementation edge case does not enter the 90-state primary
analysis.

The preregistration file remained unchanged throughout.

## Integrity

Post-run integrity checks are green:

- EI-008 diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-006 preregistration diff from `b39316f`: empty;
- fresh roots disjoint from prior EI-BASIN root families;
- conditioning and pulse seed spaces disjoint;
- EI-BASIN-006 fresh seed spaces disjoint from EI-BASIN-005 spent spaces;
- direct pulse direction norm verified numerically as 1 before the fixed
  radius multiplier;
- pulses modify only the shared fast context;
- canonical rank derived rather than hard-coded;
- deterministic regression suite:
  **294 / 294 PASS**.

Frozen seed-space counts:

- fresh roots: **128**
- conditioning seeds: **2048**
- pulse direction seeds: **8192**

## Mechanistic implication

The combined EI-BASIN-005 and EI-BASIN-006 evidence now supports a stronger
mechanism-level statement than either experiment alone.

A controlled owner-specific experience creates a persistent latent slow-state
difference. That difference can be behaviorally dormant under the current
shared context. Before any later intervention, the state's canonical
observability geometry contains information about how likely the latent
difference is to become behaviorally visible.

This predictiveness now holds under two distinct shared-context families:

1. cached-wash contexts;
2. direct isotropic decision-subspace fast pulses.

Therefore q50 is not merely a coordinate tuned to one particular wash
generator. It transfers across a materially different fast-context
intervention.

## Interpretation boundary

SUPPORT applies to controlled dormant-memory states.

The experiment does not estimate how frequently such states arise naturally,
because first split and dormant-context selection are controlled.

It does not rescue EI-BASIN-003's formal NO-GO result.

It does not change EI-BASIN-004 from INCONCLUSIVE.

It does not establish curiosity, boredom, desire, awareness, consciousness,
selfhood, or any anthropomorphic property.

The defensible result is:

> in fresh controlled dormant latent-memory states, the preregistered canonical
> q50 observability coordinate predicts re-expression probability under a
> direct isotropic shared-fast context family, validating cross-intervention
> transfer of the observability geometry.

## Next research question

The strongest next step is no longer another context-family transfer using the
same memory generator.

A higher-information test is **memory-generation transfer**:

- preserve an independently defined observability measurement and outcome
  intervention;
- change how the latent slow-state difference itself is created;
- preregister the new memory-generation family before fresh roots;
- test whether q50 remains predictive.

That would separate generalization of the observability geometry from the
specific owner-boundary/chapter induction mechanism used in EI-BASIN-005/006.

## Files

- development:
  `experiments/ei_basin006_isotropic_pulse_dev.py`
- development result:
  `docs/experiments/EI-BASIN-006-isotropic-pulse-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-006-isotropic-transfer-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin006_isotropic_transfer.py`
- raw held-out result:
  `runs/ei-basin006-isotropic-transfer-heldout-v1/`
