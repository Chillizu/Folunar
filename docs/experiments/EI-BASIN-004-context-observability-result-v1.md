# EI-BASIN-004 context-observability held-out result v1

Status: **INCONCLUSIVE**

This is the first fresh-root held-out run under the preregistered contract:

- preregistration:
  `docs/experiments/EI-BASIN-004-context-observability-preregister-v1.md`;
- preregistration commit:
  `ffc208b Preregister EI-BASIN-004 context observability`;
- canonical probe freeze:
  `0324fa4 Freeze shared-context observability probes`;
- runner:
  `experiments/ei_basin004_context_observability.py`.

The preregistration and probe contract were byte-identical to their frozen
versions immediately before the run. The EI-008 candidate remained unchanged
from `9e8ce7c`.

The prior EI-BASIN-003 result remains **38 / 40 NO-GO**. This fresh experiment
does not reopen or rescue it.

## Frozen population gate

The preregistration required both:

- at least **12** primary geometrically dormant states;
- at least **3 of 4** fresh blocks contributing at least one primary state.

If either condition failed, the result was required to be **INCONCLUSIVE
without interpretation**, with no additional roots, environments, or probes
added after observing the gate.

## Fresh population

The run instantiated exactly the frozen fresh population:

- 4 blocks;
- 32 worlds per block;
- **128 fresh worlds total**.

Geometry outcomes:

- `ok`: **107** worlds;
- `d_norm_gate`: **20** worlds;
- `identity_or_numeric_guard`: **1** world.

Among the 107 k=45-valid worlds:

- **8** produced a primary geometrically dormant silent state under the frozen
  one-state-per-world natural selection rule;
- **99** had no geometrically dormant state satisfying that rule;
- no primary state was excluded for insufficient finite canonical probe rays.

The 8 primary states span all four fresh blocks:

    contributing blocks = [0, 1, 2, 3]

Thus the block-coverage condition passed, but the minimum-state condition did
not:

    primary states = 8 < 12

Therefore:

# **EI-BASIN-004 = INCONCLUSIVE**

## Primary test

Per preregistration, the primary Spearman/permutation analysis was **not run**.

The output records:

    primary = null

No observed Spearman rho or permutation p-value is reported.

This is intentional, not a missing computation: the population gate is checked
before the primary association test.

## Secondary analyses

Per preregistration, secondary observability components cannot rescue a failed
population gate or primary result.

Accordingly:

    secondary_associations = {}

No post-hoc association, threshold, subgroup, alternative predictor, or
re-ranking of the eight primary states is interpreted.

The eight stored primary X/Y values remain raw held-out records only.

## Seed and namespace integrity

The run verified:

- fresh roots are disjoint from spent roots;
- fresh natural-future seeds are disjoint from fresh probe seeds;
- fresh natural and probe seeds are disjoint from the spent EI-BASIN-003 future
  namespaces.

Counts:

- fresh roots: **128**;
- natural seeds covered by the frozen plan: **18,432**;
- probe-seed envelope covered by the frozen plan: **188,416**.

All corresponding integrity flags are true.

## Frozen run parameters

The executed held-out plan remained:

- block bases:
  - `300890904`
  - `310378930`
  - `320366552`
  - `330296683`
- worlds/block: **32**;
- natural environments/world: **16**;
- natural namespace: `1661754591`;
- k: **45**;
- slow half-separation: **1%** of slow norm;
- independent shared-wash probes/state: **32**;
- probe namespace: `1641504695`;
- primary predictor: finite canonical exposure-radius **q50**;
- planned permutation count: **100,000**;
- planned permutation seed: `3422841946`;
- population minimum: **12 states from >=3 blocks**.

None of these parameters was changed after fresh data generation began.

## What can be concluded

Only the preregistered population statement is warranted:

> Under the frozen natural silent-state generator, this 128-world fresh
> population produced too few primary geometrically dormant states to execute
> the preregistered held-out association test.

The experiment therefore provides **no held-out support or no-support result**
for the q50 -> shared-wash re-expression hypothesis.

In particular, the eight observed primary records must not be used to:

- estimate the primary association;
- select a different observability component;
- define a new cutoff;
- justify adding more fresh roots;
- alter the dormant-state selection rule;
- relax the population gate.

Doing so would violate the preregistered stopping rule.

## Research implication

The failure mode is now specifically **population-generation scarcity** under
the frozen natural selection procedure, not a measured failure of the q50
association.

Any future experiment addressing this issue must be designed as a **new**
contract with a new namespace and sampling plan before its data are generated.
It cannot be treated as an extension or completion of EI-BASIN-004 v1.

The eight EI-BASIN-004 states remain held-out observations and should be
considered spent for any future design work.

## Files

- runner:
  `experiments/ei_basin004_context_observability.py`;
- preregistration:
  `docs/experiments/EI-BASIN-004-context-observability-preregister-v1.md`;
- result:
  `docs/experiments/EI-BASIN-004-context-observability-result-v1.md`;
- raw:
  `runs/ei-basin004-context-observability-heldout-v1/`.
