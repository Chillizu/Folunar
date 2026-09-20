# EI-LIFE-003 — Mixed-Ecology Composition & Shared-Capacity Balance result v1

Status: **NO-GO — 55/57 frozen checks pass; positive long-run continuous competence gain is not statistically resolved**

Result date: 2026-09-20

Preregistration freeze:

- commit: `440d9ac`
- file: `docs/experiments/EI-LIFE-003-mixed-ecology-capacity.md`

Implementation freeze:

- commit: `d74e6da`

Raw formal artifacts:

- `runs/ei-life003-confirmatory-v1/`

## Scope

EI-LIFE-003 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests whether the already-established
local mechanism chain composes across a long mixed lifetime containing:

- 8 independent dispositions;
- heterogeneous recurrence counts `[5,4,3,3,2,1,1,1]`;
- 20 complete returns;
- 12 extra completed-work gap washes;
- one completed-work wash after every return;
- four final completed-work washes;
- mixed, clustered, noquiet, and readonly same-world branches.

Formal population:

- 4 independent blocks;
- 16 lifetimes per block;
- 64 lifetimes total.

## Gate verdict

Frozen checks:

**55 / 57 PASS**

Failed checks:

- `07_slow_margin_ci`
- `38_net_gain_ci`

EI-LIFE-003 v1 verdict:

**NO-GO.**

The failed thresholds are preserved unchanged.

## Final mixed-lifetime viability

MIXED-FULL remains behaviorally viable after the full mixed lifecycle:

- final pooled action rate: **100%**
- final pooled evaluator-OPEN precision: **76.56%**
- mean final continuous signed margin: **0.17655**
- mean final pairwise OPEN preference: **69.87%**
- mean retained dispositions: **4.86 / 8**

All five frozen viability guards pass.

The NO-GO is therefore not caused by global collapse or IDLE behavior.

## Slow-consolidation necessity

Same-world MIXED-FULL minus MIXED-NOQUIET:

### Continuous margin

Mean:

**+0.01352**

Frozen mean requirement:

>= +0.010

PASS on point estimate.

Paired-bootstrap 95% CI:

**[-0.00327,+0.03004]**

Frozen CI requirement:

lower bound >0

**FAIL**

This is frozen check 07.

### Pairwise preference

Mean:

**+0.02881**

or **+2.88 percentage points**

95% CI:

**[+0.00684,+0.05127]**

Both mean and CI checks pass.

### Retained-disposition count

Mean delta:

**+0.359 / 8**

95% CI:

**[+0.0469,+0.656]**

Both frozen retained-count checks pass.

Thus slow consolidation has a statistically resolved positive effect on the
discrete behavioral retention measures, but the higher-resolution continuous
margin benefit is not statistically resolved at the preregistered population.

## NOQUIET versus READONLY

After the four final completed-work washes, MIXED-NOQUIET is almost
indistinguishable from READONLY in final competence:

- margin delta: **+0.000024**
- pairwise delta: **+0.00049**
- retained-count delta: **0.0**
- NOQUIET final fast-anisotropy norm: **0.00331**

All equivalence/decay guards pass.

This supports the narrow causal reading that replay without slow consolidation
does not leave a substantial long-run competence advantage after continued
completed work.

## Allocation turnover

MIXED-FULL minus MIXED-NOQUIET:

- unique selected dispositions: **+2.00**
  - CI **[+1.672,+2.328]**
- selection entropy: **+1.070 bits**
  - CI **[+0.912,+1.226]**
- maximum owner share: **-0.324**
  - CI **[-0.373,-0.274]**

All frozen turnover checks pass.

Thus slow consolidation contributes strongly to long-lifetime allocation
turnover even though the continuous competence effect fails its CI gate.

## Interleaving versus clustering

MIXED-FULL minus CLUSTERED-FULL:

- unique selected dispositions: **+0.391**
  - CI **[+0.094,+0.688]**
- selection entropy: **+0.185 bits**
  - CI **[+0.043,+0.329]**

Both frozen interleaving-turnover claims pass.

No competence superiority was preregistered.

Reporting-only competence deltas are:

- margin: **+0.00489**
  - CI crosses zero
- pairwise: **+0.01611**
  - CI crosses zero
- retained dispositions: **+0.156**
  - CI crosses zero

All non-catastrophe guards pass.

Therefore interleaving reproducibly increases allocation diversity, but the
formal evidence does not support a claim that interleaving improves competence.

## Exact local-to-lifetime composition

For every MIXED-FULL return, the actual slow write was recorded as:

`c_t=P_Q(d_t-s_t)`.

The 8x8 source-to-target write matrix was accumulated over the lifetime.

The final slow competence vector obeys:

`<s_final,g_j>=<s_initial,g_j>+sum_i W[i,j]`.

Maximum formal composition error:

**7.77e-16**

The exact composition gate passes.

Thus the local EI-GEOM-004 bridge remains mechanically valid when repeatedly
composed over a long mixed lifetime.

## Shared-capacity balance

Across lifetimes:

### Self-write gain

Mean:

**+0.22186**

95% CI:

**[+0.18965,+0.25471]**

Both frozen positive-self checks pass.

### Incoming collateral

Mean:

**-0.20834**

95% CI:

**[-0.24107,-0.17613]**

Both frozen negative-collateral checks pass.

### Net slow gain

Mean:

**+0.01352**

Frozen mean requirement:

>= +0.005

PASS on point estimate.

95% CI:

**[-0.00371,+0.03025]**

Frozen CI requirement:

lower bound >0

**FAIL**

This is frozen check 38.

The formal population therefore supports strong self-write gain and strong
incoming collateral, but not a statistically resolved positive net balance.

## Target-specific gain/collateral coupling

Mean within-lifetime correlation between target self gain and incoming
collateral:

**-0.7816**

95% CI:

**[-0.8213,-0.7382]**

After normalization by fixed competence-gradient norm:

**-0.7723**

95% CI:

**[-0.8151,-0.7248]**

All frozen correlation checks pass.

Per-block pooled target-level correlations:

- block 0: **-0.8806**
- block 1: **-0.8212**
- block 2: **-0.7662**
- block 3: **-0.7895**

Normalized:

- block 0: **-0.8870**
- block 1: **-0.8311**
- block 2: **-0.7615**
- block 3: **-0.7871**

All block guards pass.

## Permutation specificity

True pooled target-level self/incoming correlation:

**-0.81698**

Within-lifetime target-label permutation null mean:

**-0.15371**

True minus null:

**-0.66326**

Frozen minimum separation:

<= -0.40

PASS.

One-tailed permutation p-value:

**0.00010**

Frozen requirement:

<=0.01

PASS.

Thus the self/incoming coupling is not explained by a global sum constraint
alone. It is target-specific under the mixed lifetime geometry.

## Block robustness

MIXED-FULL minus MIXED-NOQUIET final-margin block means:

- block 0: +0.01388
- block 1: +0.01562
- block 2: +0.02504
- block 3: -0.00046

The frozen 3-of-4 positive requirement passes exactly.

MIXED-FULL minus MIXED-NOQUIET entropy is positive in all four blocks.

MIXED-FULL minus CLUSTERED-FULL entropy is positive in three of four blocks.

Both frozen turnover robustness gates pass.

## Mechanistic interpretation

EI-LIFE-003 produces a sharper long-lifetime picture.

The local mechanism composes exactly:

`local P_Q(d-s) writes -> global slow-state change`.

But shared slow capacity produces two large opposing terms:

- self reinforcement: approximately +0.222;
- incoming collateral: approximately -0.208.

Their difference is small relative to either component.

Consequently:

- pairwise and retained-count improvements can be statistically resolved;
- allocation turnover is strongly slow-dependent;
- yet the continuous signed competence margin has insufficient evidence for a
  strictly positive long-run net gain under the frozen mixed ecology.

This is a stability-plasticity / shared-capacity limit, not evidence that the
fast-to-slow bridge is incorrect.

## Interpretation boundary

EI-LIFE-003 does not establish:

- optimal ecological scheduling;
- subjective interest;
- conscious attention;
- boredom or satiation;
- human-like individuality;
- unlimited lifelong capacity.

FOUNDATION §38 remains **OPEN / exploratory**.
