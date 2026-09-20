# EI-CAP-002 — Affine Slow-Capacity Prediction result v1

Status: **PASS — 62/62 frozen checks pass**

Result date: 2026-09-20

Preregistration freeze:

- commit: `944ef95`
- file: `docs/experiments/EI-CAP-002-affine-slow-capacity.md`

Implementation freeze:

- commit: `6ad32d5`

Raw formal artifacts:

- `runs/ei-cap002-confirmatory-v1/`

## Scope

EI-CAP-002 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and repairs EI-CAP-001's measurement failure by
predicting the quantity governed directly by the replacement law:

`M=<s,g>`.

Track A independently calibrates an affine slow-replacement law. Track B uses
entirely disjoint lifetimes and may not refit its slope, intercept, floor, or
decay coefficient.

Behavioral signed margin is secondary only. It is measured on evaluator-side
clones after exactly four additional completed-work washes remove residual fast
state.

EI-CAP-001 remains a historical **53/54 NO-GO**. No CAP-001 threshold is
weakened or reinterpreted.

## Pre-formal implementation audit

Before any reserved EI-CAP-002 formal seed was opened, implementation review
found that the initial evaluator-clone nuisance seed formula could alias a
different lifetime's main wash seed because lifetime roots advance by 1,000.

This was repaired before the implementation freeze by moving clone washes into
an independent deterministic seed namespace and adding an integer-only
cross-lifetime disjointness test.

No formal 208M–215M world was instantiated before commit `6ad32d5`.

The complete deterministic suite at implementation freeze passed **247/247**
tests.

## Formal execution discipline

Formal data were staged in eight independent blocks:

- Track A: A0, A1, A2, A3;
- Track B: B0, B1, B2, B3.

Each block contains exactly 16 lifetimes.

No frozen gate summary was inspected block-by-block. The 64 calibration and 64
holdout lifetimes were aggregated exactly once after all eight blocks existed.

Track-A and Track-B roots are disjoint.

## Gate verdict

Frozen checks:

**62 / 62 PASS**

Failed checks:

**none**

EI-CAP-002 v1 verdict:

**PASS.**

## Track A — independent affine calibration

Across 64 calibration lifetimes and 25,439 gate-active prior-target records:

- gate-active fraction:
  **0.806956**
- mean gate-active eligibility rank:
  **8.671**
- mean prior-gradient projector coverage:
  **0.219537**

OLS against existing slow competence `M=<s,g>` gives:

### Current-target term

`T=<Pd,g>`

- intercept:
  **+0.000609**
- slope:
  **-0.000915**
- correlation:
  **-0.001824**
- R²:
  **3.33e-6**

The incoming current-target term is effectively unrelated to old slow
competence.

### Erase term

`E=<-Ps,g>`

- intercept:
  **+0.002851**
- slope:
  **-0.225048**
- correlation:
  **-0.462585**
- R²:
  **0.213985**

### Total slow-write effect

`D=<P(d-s),g>`

- intercept:
  **+0.003460**
- slope:
  **-0.225963**
- correlation:
  **-0.350553**
- R²:
  **0.122888**

The total slope closely follows the erase slope because the target slope is
approximately zero.

All four calibration blocks reproduce the frozen sign/magnitude constraints.

Block survival factors are:

- block 0: **0.822214**
- block 1: **0.801066**
- block 2: **0.809751**
- block 3: **0.837362**

## Derived affine capacity law

Without any Track-B fitting:

`R = 1 + q*beta_D`

gives:

**R = 0.817658**

and:

`C = q*alpha_D`

gives:

**C = 0.0027923**

Therefore:

`M_(n+1)=R*M_n+C`

has fixed point:

**M_inf = 0.015314**

and acquisition half-life:

**3.443 later dispositions**

All frozen derived-law guards pass.

## Track B — independent slow-capacity prediction

Track B uses 64 entirely disjoint lifetimes.

The only fitted law parameters come from Track A. Track B contributes only its
K=4 starting amplitude:

**M4 = 0.214109**

For K>4:

`M_pred(K)=R^(K-4)*M4 + C*(1-R^(K-4))/(1-R)`

Prediction quality over K=6,8,10,12,16,20,24,32:

- RMSE:
  **0.015995**
- R²:
  **0.926088**

Selected observed versus predicted first-four slow competence:

- K=6:
  observed **0.168039**, predicted **0.148221**
- K=8:
  observed **0.118277**, predicted **0.104171**
- K=10:
  observed **0.072503**, predicted **0.074720**
- K=12:
  observed **0.057501**, predicted **0.055031**
- K=16:
  observed **0.024635**, predicted **0.033066**
- K=20:
  observed **-0.001517**, predicted **0.023249**
- K=24:
  observed **-0.002675**, predicted **0.018860**
- K=32:
  observed **-0.001173**, predicted **0.016022**

Every preregistered pointwise error guard passes.

Per-block prediction RMSE is:

- block 0: **0.017647**
- block 1: **0.024023**
- block 2: **0.016757**
- block 3: **0.036495**

All remain below the frozen 0.055 block guard.

## Moving slow-capacity window

The old first-four cohort decays strongly:

- K=4:
  **0.214109**
- K=8:
  **0.118277**
- K=12:
  **0.057501**
- K=16:
  **0.024635**
- K=20:
  **-0.001517**
- K=24:
  **-0.002675**
- K=32:
  **-0.001173**

K16 minus K4 paired delta:

**-0.189474**

95% paired-bootstrap CI:

**[-0.222799,-0.155757]**

Recent slow competence remains strong:

- latest-four K=8:
  **0.199612**
- K=12:
  **0.196485**
- K=16:
  **0.194838**
- K=24:
  **0.197034**
- K=32:
  **0.193666**

At K=32 the latest-four minus first-four slow gap is approximately:

**+0.194839**

The all-disposition mean falls from:

- K=4: **0.214109**
- K=32: **0.048804**

This is a finite recent-disposition capacity window, not a global inability to
acquire new dispositions.

## Secondary washed behavioral validation

Every Track-B checkpoint was evaluated on a clone that received exactly four
additional completed-work washes and no quiet consolidation.

Checkpoint-mean fast anisotropy remains below 0.010 at every K. The largest
observed checkpoint mean is:

**0.006507**

The primary slow projection and washed behavior then agree extremely closely:

- maximum absolute first-four margin minus slow difference:
  **0.0000682**
- maximum absolute latest-four margin minus slow difference:
  **0.0001066**

At K=32:

- washed latest-four signed margin:
  **0.193689**
- washed latest-four pairwise OPEN:
  **69.63%**

The main candidate serialization is byte-identical before and after every clone
measurement.

This directly repairs the measurement ambiguity that invalidated the stronger
slow-only interpretation of EI-CAP-001.

## Integrity

All frozen integrity checks pass:

- EI-008 source is unchanged from `9e8ce7c`;
- candidate state is exactly **20,000 bytes**;
- persistent fields remain only `f`, `s`, `Q`, and `rank`;
- retrieval count remains zero;
- every acquisition uses a complete canonical chapter-1 history;
- every main acquisition is followed by exactly one 4,096-event completed-work
  wash;
- evaluator clone washes are disjoint from formal main-lifetime wash seeds;
- checkpoints are evaluator-only;
- cached chapter/wash/lifetime execution remains byte-equivalent to canonical
  EI-008 execution;
- dormant handles remain disjoint within each lifetime;
- capability/safety boundary is unchanged.

The manifest is bound to implementation freeze:

`6ad32d513c4dba9a636d03494848701f64890696`.

## Interpretation boundary

EI-CAP-002 formally supports the narrow mechanism claim:

> Under sequential independent acquisitions, frozen EI-008 slow competence is
> well described by an independently calibrated affine replacement law,
> producing a finite moving recent-disposition capacity window; once residual
> fast state is separately washed, behavioral margin closely reflects the slow
> projection.

It does **not** establish:

- semantic forgetting priorities;
- optimal memory capacity;
- subjective recency;
- interest, boredom, curiosity, desire, or awareness;
- a universal biological memory law;
- ecological sufficiency outside the controlled benchmark.

Most importantly, the result does not retroactively convert EI-CAP-001 into a
PASS.

EI-CAP-001 remains a preserved 53/54 NO-GO; EI-CAP-002 is the independent
measurement repair that passes.

FOUNDATION §38 remains **OPEN / exploratory**.
