# EI-008 Mechanistic Boundary Note

Status: **PASS — exact intrinsic compression and independently confirmed selective-retention effect**

Date: 2026-09-20

EI-008 resolves two problems left by EI-007 without changing the underlying
local operator-write learning law.

## 1. The 136D operator space was not the true accessible state geometry

EI-007 represented arbitrary symmetric 16x16 operators with 136 coordinates.

But the frozen candidate never writes arbitrary symmetric operators.

It writes only:

`phi(u) phi(u)^T`

where phi is the fixed real spherical-harmonic feature map through degree 3.

The accessible operator family is rank 49.

A deterministic static 136x49 basis generated from fixed integer sphere
directions spans it to floating-point precision.

This allows all dynamic fast state, slow state, and eligibility basis vectors to
live directly in 49D intrinsic coordinates.

Formal persistent state falls from:

- EI-007: 152,072 bytes
- EI-008: 20,000 bytes

while formal behavior remains numerically identical to EI-007.

This is a representation result, not a new learning-rule result.

## 2. The EI-007 collateral signal survives independent preregistration

EI-MEAS-001 showed that four-pair preference is too coarse to be the sole
small-effect collateral metric.

EI-008 therefore preregistered the independently validated continuous signed
pair margin before opening new formal seeds.

Across four new independent 64-world blocks, EI-008 relative to EI-005 gives:

- pooled continuous collateral advantage: +0.02512;
- 95% CI [+0.02124,+0.02908];
- 4/4 positive block means;
- 4/4 block-specific intervals above zero;
- 4/4 leave-one-block-out intervals above zero.

Revised-older cost remains small:

- -0.68pp pairwise;
- -0.00462 continuous margin.

This supports a genuine selective-retention effect under the upgraded
measurement protocol.

## Historical boundary

EI-007 remains a NO-GO under its own frozen criteria.

EI-008 is a new preregistered confirmation under a measurement protocol that
was itself independently validated before EI-008 was frozen.

The evidence chain is therefore:

1. EI-007 motivated the operator-write geometry but failed its historical
   pairwise primary claim;
2. EI-MEAS-001 independently showed that continuous margin is the more
   repeatable small-collateral diagnostic;
3. EI-008 froze that measurement protocol in advance and confirmed the effect
   on entirely new blocks.

## Active frontier

Do not interpret this as §38 closure.

The next scientific question should move beyond two-disposition selective
revision and test whether the same target-agnostic dynamics scale across:

- more than two independently acquired dispositions;
- longer sequences of revisions;
- varying recurrence and spacing;
- mixed partial completion;
- longer ecological histories.

The mechanism should remain generic and identity-free.

FOUNDATION §38 remains OPEN / exploratory.
