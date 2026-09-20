# EI-CHOICE-002 — Slow-Score Capture Decomposition result v1

Status: **PASS — 37/37 frozen checks pass**

Result date: 2026-09-20

Preregistration freeze:

- commit: `05c77b5`
- file: `docs/experiments/EI-CHOICE-002-slow-score-capture.md`

Implementation freeze:

- commit: `975f399`

Raw formal artifacts:

- `runs/ei-choice002-confirmatory-v1/`

## Scope

EI-CHOICE-002 changes no candidate mechanism.

It keeps frozen EI-008 unchanged and tests the direct current-score null
strengthened by EI-CHOICE-001:

> at the post-K8 neutral choice point, is endogenous selection predominantly a
> readout of already-retained slow score geometry rather than residual fast
> state?

The score decomposition is exact:

`score_full(z)=<f+s,z>=<s,z>+<f,z>`.

The candidate receives no decomposition labels, evaluator gradients, or
counterfactual utility.

## Formal population

Four fresh independent blocks ×32 lifetimes:

**128 lifetimes**

Formal roots are exactly the preregistered 220M–223M population.

The manifest is bound to implementation freeze:

`975f399d51963d5a128678397a5b9ebcf2fe9f3f`.

## Gate verdict

Frozen checks:

**37 / 37 PASS**

Failed checks:

**none**

EI-CHOICE-002 v1 verdict:

**PASS.**

## Viability

The ordinary FULL candidate remains behaviorally active:

- pooled action rate: **100%**
- selected-handle evaluator-OPEN precision: **85.94%**

The decomposition result is therefore not caused by IDLE collapse.

## Choice identity: slow versus fast

FULL and SLOW-ONLY agree strongly:

- owner agreement: **87.50%**
- exact handle agreement: **85.94%**

FULL and FAST-ONLY do not:

- owner agreement: **0.00%**
- exact handle agreement: **0.00%**

Therefore the agreement gaps are:

- slow-minus-fast owner agreement: **+87.50pp**
- slow-minus-fast handle agreement: **+85.94pp**

All four blocks reproduce the slow-dominant pattern.

Per-block slow-owner agreement:

- block 0: **96.88%**
- block 1: **87.50%**
- block 2: **87.50%**
- block 3: **78.13%**

Per-block slow-handle agreement:

- block 0: **93.75%**
- block 1: **87.50%**
- block 2: **84.38%**
- block 3: **78.13%**

FAST-ONLY owner and handle agreement are exactly zero in every block.

## Selected-handle centered prominence decomposition

For the handle actually selected by FULL, define centered pool contributions:

`P_slow=score_slow(z*)-mean_pool(score_slow)`

`P_fast=score_fast(z*)-mean_pool(score_fast)`.

The selected FULL prominence satisfies exactly:

`P_full=P_slow+P_fast`.

Formal means:

- FULL top prominence: **0.62099**
- SLOW-ONLY top prominence: **0.60083**
- FAST-ONLY top prominence: **0.07942**
- selected-handle centered slow contribution: **+0.59626**
- selected-handle centered fast contribution: **+0.02472**

Selected `P_slow` is positive in:

**100% of lifetimes**

and its paired-bootstrap 95% CI is:

**[+0.57669,+0.61585]**

The mean absolute slow share of selected prominence is:

**95.18%**

All four blocks remain tightly slow-dominant:

- block 0: 95.58%
- block 1: 95.09%
- block 2: 94.90%
- block 3: 95.13%

## Rank evidence

The FULL-selected handle has mean rank under SLOW-ONLY scores:

**1.281 / 64**

and is the SLOW-ONLY top-1 object in:

**85.94%**

of lifetimes.

The same FULL-selected handle has mean rank under FAST-ONLY scores:

**22.37 / 64**.

This shows that the slow component is not merely contributing a large scalar
offset. It is largely determining which object wins the pooled ranking.

## Population relationship

Across formal lifetimes:

- correlation of FULL and SLOW-ONLY top prominence:
  **r = +0.95387**
- correlation of FULL and FAST-ONLY top prominence:
  **r = +0.23428**

Thus variation in ordinary neutral-choice prominence tracks slow retained
geometry far more closely than fast residue.

## Exactness and integrity

Maximum raw score decomposition error:

**1.78e-15**

Maximum selected prominence decomposition error:

**5.55e-16**

All frozen integrity checks pass:

- EI-008 source unchanged from `9e8ce7c`;
- implementation unchanged from `975f399`;
- candidate state exactly 20,000 bytes;
- retrieval count zero;
- every acquisition uses a complete canonical chapter-1 history;
- decomposition is evaluator-only;
- real candidate serialization remains byte-identical;
- SLOW-ONLY and FAST-ONLY start from the same frozen candidate bytes;
- no evaluator decomposition value is written into candidate state;
- candidate receives no evaluator OPEN/CLOSED truth;
- cached wash/chapter/lifetime execution remains canonical-equivalent;
- dormant handles remain disjoint;
- capability/safety boundary remains unchanged.

## Interpretation boundary

EI-CHOICE-002 formally supports the narrow mechanism claim:

> at the audited post-K8 state, frozen EI-008's ordinary neutral endogenous
> selection is predominantly a readout of retained slow score geometry rather
> than residual fast state.

Combined with EI-CHOICE-001, the current supported explanation is:

`retained slow geometry -> neutral selection -> reexperience -> generic
consolidation -> turnover`.

The currently unsupported stronger interpretation remains:

`neutral selection -> prospective consolidation utility`.

This PASS does not establish:

- semantic importance;
- subjective salience;
- interest;
- curiosity;
- boredom;
- desire;
- awareness;
- optimal review;
- long-horizon value.

FOUNDATION §38 remains **OPEN / exploratory**.
