# EI-MEAS-001 Measurement Boundary Note

Status: **PASS — measurement resolution repaired for future selective-revision work**

Date: 2026-09-20

The current selective-revision frontier exposed a benchmark issue before it
exposed another clear architectural issue.

With only four matched dormant pairs, pairwise preference is intrinsically
quantized:

- branch values move in increments of 0.25;
- AB/BA world averages move in increments of 0.125.

That statistic remains valid for behavioral correctness, but it is noisy for
small collateral differences between already-strong candidates.

EI-MEAS-001 formally confirms that mean signed OPEN-vs-CLOSED score margin is a
more repeatable collateral diagnostic while preserving the exact same evaluator
truth.

Across four independent 64-world blocks:

- both EI-005 and EI-007 show substantially lower normalized cross-block
  dispersion under continuous margin drop than pairwise drop;
- EI-007's reduced collateral relative to EI-005 is positive in all four margin
  blocks;
- every block-specific margin-effect bootstrap interval is above zero;
- every leave-one-block-out pooled margin interval is above zero.

This does not alter any earlier mechanism verdict.

It changes only the measurement protocol recommended for future preregistered
experiments.

The next mechanism study should therefore retain pairwise preference as a
behavioral guardrail but use same-world continuous margin loss as the primary
small-effect collateral measure.
