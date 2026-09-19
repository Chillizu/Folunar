# EI-006 Mechanistic Boundary Note

Status: **NO-GO — scalar coverage weighting reveals a stability-plasticity tradeoff**

Date: 2026-09-20

EI-006 targeted EI-005's only frozen failure: excessive collateral degradation
of an untouched second disposition during selective revision.

The repair works in one narrow sense:

- EI-005 same-world collateral drop: 10.55pp;
- EI-006 collateral drop: 9.28pp.

The old <=10pp bound is therefore satisfied.

But EI-006 weakens the revised disposition:

- EI-005 revised-older pairwise: 74.71%;
- EI-006 revised-older pairwise: 71.39%.

The frozen revised-older minimum is 72%.

The same-world collateral improvement is only 1.27pp and its paired bootstrap
95% CI crosses zero.

Therefore the formal result is a NO-GO.

## Boundary identified

EI-005 uses full local replacement in the current eligibility subspace.

EI-006 scales the local erase term by one scalar:

rho = ||PSP||F / ||S||F

This scalar can trade stability against plasticity, but it cannot identify
which directions inside an overlapping subspace belong to obsolete structure
and which directions support an untouched disposition.

The next repair must therefore operate **within** the shared local subspace,
not merely change one global erase magnitude.

This is a more specific mechanism problem than EI-005's generic overlap issue.

FOUNDATION §38 remains OPEN / exploratory.
