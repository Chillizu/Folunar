# EI-BASIN-024 weighted adaptive B8 transfer design v1

Status: **DESIGN / NO FRESH WORLD INSTANTIATED**

## Motivation

EI-BASIN-021 established that the frozen full B16 owner-boundary predictor
transfers across N6 and N10, while EI-BASIN-019 showed that one fixed B8
compression does not transfer to N10.

Outcome-independent compression development then produced:

- EI-BASIN-022: state-adaptive 8-of-16 fast-geometry support selection;
- EI-BASIN-023: the same support plus convex fast-barycenter-preserving
  weights.

EI-BASIN-023 improved B16 coordinate and frozen-probability reconstruction
without using future outcomes.

Post-freeze spent sanity was promising but not formal. In particular, the old
spent EI-BASIN-019 N10 population could not clear q50 superiority even for the
full B16 oracle, so a new fresh confirmatory population is required.

## Research question

Does the frozen EI-BASIN-023 **weighted adaptive eight-boundary estimator**
transfer across N6, N8 and N10 while retaining:

1. predictive superiority over the frozen q50 baseline; and
2. predictive non-inferiority to the full B16 oracle?

The experiment tests one frozen candidate. It does not search a selector,
weight rule, context count, margin, or model.

## Frozen candidate

For each eligible natural dormant state:

1. construct the same 16 frozen calibration-fast proposals;
2. use the frozen EI-BASIN-022 rule to select exactly eight contexts:
   choose the lexicographically first 8-of-16 subset whose unweighted fast
   mean is closest in Euclidean distance to the full 16-fast mean;
3. on those selected eight fast vectors solve:

[
w^*=
\arg\min_{w_i\ge0,\sum_iw_i=1}
\left\|
\sum_iw_if_i-\bar f_{16}
\right\|_2^2;
]

4. evaluate owner-boundary distance on those eight selected contexts only;
5. compute:

[
B_{8w}=\sum_iw_iB(f_i).
]

Candidate prediction uses the frozen EI-BASIN-016 boundary model with B8w in
the boundary-feature slot.

No refitting is allowed.

## Oracle B16

The validator also computes full B16 on all sixteen calibration contexts, but
only as a **formal evaluation comparator**.

B16 must never enter:

- context selection;
- convex weight solving;
- B8w prediction;
- eligibility beyond requiring a finite oracle for the common comparison
  subset.

Thus the candidate retains an 8-boundary-evaluation inference budget even
though confirmatory evaluation pays the extra oracle cost.

## Regimes

Fresh validation covers all three tested pool sizes:

- N6: 6 owner worlds / 48 handles;
- N8: 8 owner worlds / 64 handles;
- N10: 10 owner worlds / 80 handles.

This makes the formal claim genuinely regime-robust rather than relying on the
historical N8 result for a different compressed estimator.

## Population

Each regime:

    64 worlds/block x 4 blocks = 256 worlds

Total:

    768 regime-worlds

No staged accrual and no extra roots.

Population sizing is based on prior primary-state observability/yield, not on
EI-BASIN-023 outcome effect size.

Recent observed primary yields were comfortably above the planned gate:

- fresh EI-BASIN-021 N6: 184 / 256;
- fresh EI-BASIN-021 N10: 213 / 256;
- EI-BASIN-018 N8: 216 / 288.

## Population gate

Per regime require:

- >=128 primary common-subset states total;
- >=24 primary states in every block.

A primary common-subset state requires:

- natural dormant state found;
- finite positive canonical q50;
- finite B8w;
- finite B16 oracle.

If any regime misses its population gate, overall EI-BASIN-024 is
**INCONCLUSIVE** and no relaxed gate or extra root may rescue it.

## Natural state and outcome semantics

Unchanged from EI-BASIN-021 / the established observational line:

- same acquisition lifetime semantics for each owner count;
- four candidate pairs;
- sixteen discovery steps;
- genuine prior owner-decision divergence;
- slow separation >1e-12;
- exact owner agreement at the shared fast midpoint;
- earliest candidate then lowest pair index;
- untreated future;
- 16 matched future environments;
- horizon 4;
- first exact owner divergence = re-expression.

## Frozen models

Use exactly:

`docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`

Relevant serialized models:

- q50;
- boundary.

No coefficient, intercept, transform, feature scale, feature mean, clipping
rule, or feature order may change.

## Formal scores

For state i and model m:

[
L_i(m)=
-[k_i\log p_{im}+(16-k_i)\log(1-p_{im})]/16.
]

### Primary A — superiority over q50

[
D_{8Q,i}=L_i(q50)-L_i(B8w).
]

A regime passes A iff:

- observed mean >0; and
- one-sided 95% block-stratified bootstrap lower bound >0.

### Primary B — non-inferiority to B16

[
D_{8,16,i}=L_i(B8w)-L_i(B16).
]

Frozen non-inferiority margin:

    delta = 0.01 log-loss units

A regime passes B iff:

- one-sided 95% block-stratified bootstrap upper bound <0.01.

The margin is inherited from EI-BASIN-018/019 and is not chosen from
EI-BASIN-023 spent outcomes.

## Verdict

Per regime:

- **WEIGHTED-B8-TRANSFER-SUPPORT** iff population gate + A + B all pass;
- **WEIGHTED-B8-TRANSFER-NO-SUPPORT** iff population gate passes and either A
  or B fails.

Overall:

- **SUPPORT** iff N6, N8 and N10 are all WEIGHTED-B8-TRANSFER-SUPPORT;
- **NO-SUPPORT** iff all population gates pass and at least one regime is
  WEIGHTED-B8-TRANSFER-NO-SUPPORT;
- **INCONCLUSIVE** iff any population gate fails.

No secondary diagnostic may rescue a formal NO-SUPPORT or INCONCLUSIVE result.

## Secondary diagnostics

Report only:

- coordinate RMSE / MAE of B8w to B16;
- frozen-probability RMSE to B16;
- Brier contrasts;
- Spearman(B8w, B16);
- Spearman(B8w, outcome);
- weight effective sample size;
- maximum weight;
- selected-subset diversity;
- per-block scores;
- proposal-generation time;
- subset-selection time;
- weight-solve time;
- eight-boundary candidate evaluation time;
- sixteen-boundary oracle evaluation time.

## Scientific boundary

SUPPORT would establish that, for this frozen architecture/process and tested
N6/N8/N10 range, a state-adaptive geometry-derived eight-boundary quadrature
can preserve the predictive utility of B16 under a fixed half-size boundary
budget.

It would not prove:

- universal sufficiency of eight contexts;
- transfer beyond the tested pool-size range;
- semantic interest, value, desire, curiosity, awareness or consciousness;
- that proposal-generation cost has been halved.

The candidate still generates 16 cheap calibration-fast proposals and reduces
only the expensive boundary evaluations from 16 to 8.
