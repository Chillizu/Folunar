# WHOLE-005 local-v1 reporting-only development power diagnostic

Status: **REPORTING-ONLY / NO NEW STUDY WORLD**

Date: 2026-09-29.

This diagnostic was performed only after preserving the formal WHOLE-005 v1
development verdict as **DEVELOPMENT-NO-GO**.

It does not read any study-world artifact and cannot alter the v1 verdict.

## Structural model

The frozen v1 E-unavailable probe removes the relevant E artifact and permits
exactly one effectful action.

In the PHI_ONLY mechanism-positive idealization, retained phi chooses the
learned target tool with probability approximately 1.

In E_ONLY:

- phi is reset;
- the relevant E artifact is removed;
- generic help is mapping-free;
- the fixed candidate has no target-dependent evidence before its one-shot RUN;
- it therefore chooses the lexicographically first of three independently keyed
  opaque native tool names.

Across independently keyed worlds, exactly one of the three tools is correct
for the target, so the structural first-choice success probability is:

`p(E_ONLY) = 1/3`

This is a property of the frozen generator/candidate ordering, not an estimate
fit from the eight observed worlds.

The expected mechanism-positive paired contrast is therefore approximately:

`PHI_ONLY - E_ONLY = 1 - 1/3 = 2/3`

## Frozen criterion examined

The v1 criterion required:

- E_ONLY success <=0.50;
- paired world-bootstrap 95% lower bound for
  `PHI_ONLY - E_ONLY > +0.20`.

For the power calculation, the percentile-bootstrap lower bound is computed
exactly from the empirical Bernoulli paired-difference distribution for each
possible E_ONLY success count.

## Pass probability under the structural positive model

| development worlds | probability frozen causal criterion passes |
|---:|---:|
| 8 | **0.74135** |
| 12 | **0.93355** |
| 16 | **0.95004** |
| 20 | **0.96236** |
| 24 | **0.97156** |
| 32 | **0.98361** |

At n=8, the criterion passes only when E_ONLY succeeds in at most 3/8 worlds.

The observed v1 development happened to have:

- E_ONLY E-unavailable success = **4/8**;
- PHI_ONLY success = **8/8**;
- mean contrast = **+0.50**;
- exact paired-bootstrap lower95 = **+0.125**.

This is a preregistered failure.

Under the frozen structural positive model, obtaining a passing development
screen at n=8 has only about 74% probability. Thus the 8-world stage has a
nontrivial approximately 26% false-negative probability even when the intended
causal structure holds perfectly on the phi side.

## Design implication

A fresh v2 can address this without outcome-tuning the candidate:

- candidate code unchanged;
- raw protocol unchanged;
- target/tool generator unchanged;
- one-shot probe unchanged;
- all aggregate thresholds unchanged;
- confirmation size/threshold unchanged;
- only development world count changes from **8 to 16**.

Using 16 fresh development worlds raises the structural pass probability for
the same frozen causal criterion to approximately **95%**.

To preserve the v1 world-level pass fraction exactly:

- v1: >=7/8 = 87.5%;
- proposed v2: >=14/16 = 87.5%.

This is a power correction, not a relaxation of the mechanism or causal
threshold.

The v1 #23 conditional confirmation remains unopened and must not be reused.
A v2 requires new independent development and confirmation manifests and fresh
global iteration reservations.
