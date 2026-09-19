# EI-005 Mechanistic Boundary Note

Status: **NO-GO — multi-disposition superposition achieved, revision locality still insufficient**

Date: 2026-09-19

EI-005 changes the §38 frontier again.

EI-004 showed a global last-writer-wins failure:

- newest consolidated disposition strong;
- older disposition at chance;
- revising the older erased the newer.

EI-005 removes most of that pathology.

Under the frozen formal capacity track:

- older coexistence pairwise = 73.34%;
- newer coexistence pairwise = 84.96%;
- revised older pairwise = 74.22%;
- untouched newer pairwise = 72.95%.

Slow-only probes remain above chance for all four roles.

Therefore the active failure is no longer basic coexistence.

It is **collateral revision interference**.

The untouched newer disposition drops:

84.96% -> 72.95%

for a loss of:

12.01 percentage points.

The frozen limit was 10pp.

## Mechanistic boundary

The eligibility projector P is generic and target-agnostic, but independent
disposition subspaces still overlap.

The slow update:

S <- S + P[A(F)-S]P

therefore modifies every slow component that lies inside the current
eligibility range, including components partially supporting another
disposition.

EI-005 has transformed the problem from:

> one global slow latch overwrites everything

into:

> overlapping local shared subspaces still cause collateral write interference.

That is a meaningful reduction in failure scope.

## What must stay frozen conceptually

A next repair should not add:

- per-interest slots;
- semantic topic IDs;
- object-indexed slow stores;
- target-specific consolidation routing;
- episodic replay keyed by disposition identity.

The next repair should remain a generic shared dynamical law.

## Most direct next directions

Mechanistically plausible directions include:

- overlap-aware consolidation gain based only on eligibility geometry;
- conservative residual writes that preserve already-explained slow structure;
- soft rather than hard projectors;
- orthogonalization or whitening derived from shared eligibility statistics;
- bounded interference-aware updates in the shared harmonic basis.

The next candidate should preserve EI-005's representation and attack only the
collateral 12.01pp drop.

FOUNDATION §38 remains OPEN / exploratory.
