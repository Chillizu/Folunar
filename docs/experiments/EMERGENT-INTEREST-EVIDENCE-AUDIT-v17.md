# EMERGENT-INTEREST EVIDENCE AUDIT v17

Status: **OPEN — EI-CAP-002 passes 62/62 and establishes a slow-state affine capacity law, but §38 emergent interest remains unclosed**

Audit date: 2026-09-20

## Preserved recent chain

- EI-GEOM-004 v2: **35/35 PASS**.
- EI-LIFE-003: **55/57 NO-GO**.
- EI-CAP-001: **53/54 NO-GO**.
- EI-CAP-002: **62/62 PASS**.

No historical threshold is weakened.

EI-CAP-001 remains a NO-GO because its behavioral checkpoint was not
slow-clean. EI-CAP-002 is a separate, freshly seeded confirmatory repair.

## EI-CAP-002 calibration result

Independent Track A contains 64 lifetimes and 25,439 gate-active prior-target
records.

It gives:

- gate fraction **0.80696**;
- mean eligibility rank **8.671**;
- mean prior-gradient coverage **0.21954**;
- target slope **-0.000915**;
- erase slope **-0.22505**;
- total replacement slope **-0.22596**;
- total replacement intercept **+0.003460**.

Derived without holdout fitting:

- survival factor **R=0.81766**;
- affine input **C=0.002792**;
- fixed point **0.01531**;
- acquisition half-life **3.44 later dispositions**.

All calibration and block-replication guards pass.

## Independent slow-capacity prediction

Track B uses 64 disjoint lifetimes and cannot refit the law.

Using only its K=4 starting slow amplitude, the Track-A affine law predicts
first-four slow competence over K=6..32 with:

- RMSE **0.01599**;
- R² **0.92609**.

First-four slow competence falls:

- K4 **0.2141**;
- K8 **0.1183**;
- K12 **0.0575**;
- K16 **0.0246**;
- K20 **-0.0015**;
- K32 **-0.0012**.

Latest-four slow competence remains:

- K8 **0.1996**;
- K16 **0.1948**;
- K24 **0.1970**;
- K32 **0.1937**.

The all-disposition mean falls from **0.2141** at K4 to **0.0488** at K32.

This formally supports a moving replacement-limited capacity window.

## Washed behavior closes the CAP-001 measurement gap

After four evaluator-only clone washes:

- every checkpoint mean fast anisotropy is <=0.00651;
- max first-four behavior/slow mismatch is 0.000068;
- max latest-four behavior/slow mismatch is 0.000107;
- K32 latest-four washed margin is 0.19369;
- K32 latest-four pairwise OPEN is 69.63%.

Thus the slow projection is not merely an evaluator abstraction: once fast
residue is explicitly reduced, it closely matches the behavioral margin.

## Updated integrated mechanism picture

The controlled evidence chain now supports:

1. fast causal dynamics can be written as finite affine history;
2. threshold history builds/reset eligibility as an operator span;
3. quiet consolidation writes exactly `P_Q(d-s)`;
4. local writes compose exactly into long-lifetime slow state;
5. independent acquisitions create proportional old-competence erase;
6. the resulting cohort dynamics are well approximated by
   `M_(n+1)=R*M_n+C`;
7. finite shared state therefore yields a moving recent-disposition slow
   capacity window;
8. washed behavior closely reflects that slow capacity.

This is a substantially stronger mechanistic account of the capacity effects
seen in EI-LIFE-003.

## What is still missing for §38

None of the above establishes a semantic or subjective notion of interest.

A finite moving window can itself create apparent recency, persistence, return,
and displacement effects.

Therefore future §38 evidence must distinguish genuine history-selective
allocation from the following nulls:

- exposure count;
- recency and spacing;
- generic affine replacement;
- finite moving-window capacity;
- current fast residue;
- evaluator/retrieval artifacts.

Repeated reactivation alone is no longer sufficient evidence.

## Current §38 verdict

FOUNDATION §38 remains:

**OPEN / exploratory.**

The next confirmatory step should use the CAP-002 affine law as a frozen
capacity null and ask whether mixed recurrence histories produce selective
reactivation/retention residuals that remain after generic replacement dynamics
are accounted for.

Any such study must be preregistered before opening new formal seeds and must
not add target identity, semantic `interest_score`, age slots, recurrence
counters, explicit review priorities, or retrieval tricks to the candidate.
