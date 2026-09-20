# EMERGENT-INTEREST EVIDENCE AUDIT v11

Status: **OPEN — EI-GEOM-001 is a 38/39 NO-GO that explains the geometry behind lifetime competence/attention separation**

Audit date: 2026-09-20

## Preserved verdict chain

Historical verdicts remain unchanged.

Most recent:

- EI-008: intrinsic operator consolidation PASS.
- EI-LIFE-001: autonomous attention-turnover audit PASS.
- EI-LIFE-002: sparse return / recurrence audit **44/45 NO-GO**.
- EI-GEOM-001: piecewise attention geometry audit **38/39 NO-GO**.

No historical failed threshold is revised.

## Geometric result

The frozen EI-008 slow update is:

`Δs = Q Q^T(d-s)`.

### Competence readout

For fixed signed pair margin:

`M=<state,g_M>`.

Therefore:

`ΔM=<Δs,g_M>`.

Formal maximum error:

**1.1e-15**

Predicted slow competence also strongly predicts the final competence effect
after matched completed-work life:

**Pearson r = 0.968**

### Owner-gap readout

Owner-gap is:

`G=max_owner score - max_other score`.

Within a fixed argmax region:

`ΔG=<Δs,g_G>`.

Formal no-switch maximum error:

**1.1e-15**

No-switch branches:

**71.9%**

Argmax-switch branches:

**28.1%**

Switch-branch mean local prediction error:

**0.184**

Thus owner-gap is piecewise linear with discrete competitor-boundary changes.

## Mixed attention sign

Among gate-active C75/C100 branches:

- negative owner-gap projection: **60.8%**
- positive owner-gap projection: **39.2%**

Pooled local geometry is negative on average, but both directions are common.

The local prediction remains associated with the final owner-gap effect after
the matched completed-work wash:

- Pearson **+0.509**
- Spearman **+0.507**

This supports the interpretation that attention turnover magnitude is governed
substantially by state/readout geometry.

## Gate boundary

EI-GEOM-001 fails one preregistered assumption.

Required:

- >=90% of gate-active branches positive in competence projection.

Observed:

- **65.6%**.

Therefore the quiet gate cannot be interpreted as a semantic or quality filter.

It is only a dynamical write condition.

Aggregate competence remains positive because the distribution of projected
slow writes has positive mean, not because every consolidation event is
beneficial under the competence evaluator.

## Current defensible mechanism picture

The controlled evidence now supports:

- target-agnostic shared slow state;
- finite-capacity age/interference structure;
- coverage-dependent consolidation;
- recurrence-dependent competence accumulation;
- competence/global-salience separation;
- exact linear dependence of competence readout on slow correction;
- piecewise-linear dependence of owner-gap on the same correction;
- mixed-sign local attention effects arising from geometry rather than an
  explicit turnover variable.

This remains a synthetic mechanism result.

It is not evidence of subjective interest, curiosity, satiation, boredom,
attention experience, or motivation.

## Current §38 verdict

FOUNDATION §38 remains:

**OPEN / exploratory.**

The next useful frontier is no longer "does consolidation cause turnover?"

More precise questions are:

- what determines the distribution of slow-correction alignment with current
  owner/competitor gradients?
- can environmental recurrence statistics shape that alignment distribution
  without explicit target identity?
- can longer lifetimes develop stable competence while maintaining useful
  turnover rather than accidental competitor switching?
- how do partial / incomplete causal histories alter the readout geometry?

Future work should preserve both EI-LIFE-002 and EI-GEOM-001 NO-GO verdicts.
