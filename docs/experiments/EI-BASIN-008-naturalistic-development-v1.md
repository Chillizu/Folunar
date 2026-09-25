# EI-BASIN-008 naturalistic occurrence and prospective future — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-007 ROOTS ARE SPENT**

This development phase prepares a prospective naturalistic validation after
controlled transfer was established in EI-BASIN-005/006/007.

No q50-to-future-outcome association is computed during development.

## Naturalistic discovery process

For each spent EI-BASIN-007 root:

1. start four independent branch pairs from the same cached lifetime state;
2. within each pair, both branches start byte-identical;
3. at each discovery step, each branch receives an independent non-targeted
   wash context;
4. each branch then follows the ordinary exact decision;
5. if an owner is selected, that branch receives the corresponding real chapter
   with quiet=True;
6. no owner is assigned externally and no decision boundary is targeted.

A branch pair becomes eligible for dormant-state discovery only after it has
naturally produced at least one owner-decision divergence.

After each natural decision/chapter step:

- require slow separation > 1e-12;
- replace the two branch fast states by their shared fast midpoint for
  observation only;
- require exact endpoint owners under that common context to agree.

Such a checkpoint is a **natural dormant candidate**.

Each world contributes at most one state: the earliest candidate by
(step, pair_index).

## Prelisted discovery horizons

Development compared fixed discovery horizons:

- 8
- 16
- 24
- 32

Only occurrence yield, block balance, candidate time, and canonical-profile
eligibility were inspected.

Results:

### Horizon 8

- found: **86 / 128**
- block counts: **21 / 22 / 21 / 22**
- canonical primary eligible: **86 / 86**
- candidate-step median: **2**
- q90 step: **4.5**
- maximum step: **7**

### Horizon 16

- found: **94 / 128**
- block counts: **24 / 22 / 24 / 24**
- canonical primary eligible: **94 / 94**
- candidate-step median: **2**
- q90 step: **7**
- maximum step: **15**

### Horizon 24

- found: **97 / 128**
- block counts: **24 / 24 / 25 / 24**
- canonical primary eligible: **97 / 97**
- candidate-step q90: **8**

### Horizon 32

- found: **100 / 128**
- block counts: **26 / 25 / 25 / 24**
- canonical primary eligible: **100 / 100**
- candidate-step q90: **10.1**

## Discovery-horizon choice

Freeze discovery horizon **16**.

Reason:

- H16 adds a meaningful eight states over H8;
- beyond H16, H24 adds only three more and H32 adds only six more;
- H16 remains block-balanced;
- 90% of selected candidates already appear by step 7.

The choice uses occurrence/yield only, not q50-to-outcome association.

At H16:

- all 94 discovered states are canonical q50 eligible;
- finite-ray fraction minimum: **0.875**
- median: **0.95833**
- q50 range: **0.00863 to 2.64337**

## Prospective shared-natural future

For every selected dormant candidate, prospective evaluation begins from the
shared dormant fast midpoint while retaining the two naturally generated slow
states.

Each future rollout:

1. starts from copies of the selected pair;
2. sets both fast states to the selected common midpoint;
3. applies the same non-targeted wash to both branches;
4. evaluates exact owners;
5. if owners differ, behavioral re-expression has occurred;
6. if owners agree and are non-None, both branches receive that same selected
   owner chapter with quiet=True;
7. continue until the fixed future horizon.

Thus the future is a shared natural context process with recurrent ordinary
decision/chapter dynamics, not a one-shot targeted probe.

## Prelisted future horizons

Development uses exactly 16 independent shared-natural future rollouts per
state and compares future windows:

- 4 steps
- 8 steps
- 12 steps

Only the marginal re-expression-rate distribution is inspected. No q50
association is computed.

### Future horizon 4

- mean rollout re-expression rate: **0.5153**
- median: **0.5625**
- zero-rate states: **17 / 94**
- full-rate states: **16 / 94**
- nondegenerate states with 0 < rate < 1: **61 / 94**

### Future horizon 8

- mean: **0.5765**
- median: **0.625**
- zero-rate states: **15 / 94**
- full-rate states: **23 / 94**
- nondegenerate: **56 / 94**

### Future horizon 12

- mean: **0.5924**
- median: **0.6875**
- zero-rate states: **15 / 94**
- full-rate states: **25 / 94**
- nondegenerate: **54 / 94**

## Future-window choice

Freeze prospective future horizon **4** with **16** independent future
rollouts/state.

Reason:

- H4 has the largest nondegenerate population;
- longer windows increasingly saturate to re-expression probability 1;
- H4 is the most local prospective test while still producing broad outcomes.

Primary future outcome for held-out validation should be:

    Y = fraction of 16 shared-natural futures with at least one owner divergence
        within 4 steps

## Development conclusion

A naturalistic process with no targeted boundary induction and no exogenous
owner assignment can generate a large, block-balanced dormant-memory
population under a fixed sampling plan.

The proposed held-out design is therefore:

- four independent natural branch pairs per world;
- discovery horizon 16;
- one earliest candidate maximum per world;
- canonical q50 measured at the selected dormant state;
- 16 independent shared-natural future rollouts;
- future horizon 4;
- prospective re-expression rate as primary outcome.

A fresh preregistration must freeze all discovery/future seed namespaces,
selection order, population gate, q50 primary predictor, and primary
association test before fresh roots are opened.

## Files

- occurrence development:
  `experiments/ei_basin008_naturalistic_occurrence_dev.py`
- outcome development:
  `experiments/ei_basin008_naturalistic_outcome_dev.py`
