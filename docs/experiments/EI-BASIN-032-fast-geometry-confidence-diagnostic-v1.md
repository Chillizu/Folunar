# EI-BASIN-032 fast-geometry k=6 confidence feasibility diagnostic v1

Status: **REPORTING-ONLY / NO STRONG SIGNAL**

This is not a preregistered transfer experiment and does not open fresh roots.

## Question

After fixed k=6 failed fresh transfer while k=8 remained supported, can
runtime-accessible **calibration-fast geometry only** identify states where k=6
is likely to reconstruct B16 safely enough for an adaptive 6-or-8 boundary
budget?

A positive answer could motivate a materially different variable-budget
mechanism rather than another fixed-k selector.

## Inputs

Only already-spent outcome-independent development rows are read:

- EI-BASIN-025 adaptive weighted k=6;
- EI-BASIN-023 adaptive weighted k=8.

No EI-BASIN-024 or EI-BASIN-026 future outcome artifact is read.

Population: **591** spent states.

Runtime-available features tested include:

- k6 weighted/uniform fast residual;
- k6 effective sample size;
- k6 max weight;
- k6/k8 support overlap;
- whether the k6 support is contained in k8;
- k6-vs-k8 fast-residual delta/ratio;
- ESS/max-weight deltas;
- 16-coordinate weight-vector L1 distance and cosine similarity.

Evaluator-only targets:

- `|B6w-B16|`;
- `|p(B6w)-p(B16)|`.

## Result

The single-feature signals are weak.

Strongest Spearman association with absolute boundary error:

- weighted-fast residual delta vs k8:
  approximately **rho = +0.152**

Strongest association with absolute probability error:

- k6 weighted-fast residual:
  approximately **rho = +0.110**

Other support/weight structural features are weaker.

Notably, support nesting is not a safety indicator:

- k6 support fully contained in k8: **90 / 591** states;
- those contained states do **not** have lower mean probability reconstruction
  error than non-contained states.

Observed mean absolute probability error:

- not-contained states: approximately **0.0190**;
- contained states: approximately **0.0219**.

This is not interpreted as evidence that containment is harmful; only that it
is not a useful monotonic confidence proxy here.

## Interpretation

The available simple calibration-fast diagnostics do not separate safe from
unsafe k=6 states strongly enough to justify building a learned or thresholded
6-or-8 runtime gate from this evidence.

That matters because a complex gate could easily overfit 591 spent states and
reintroduce exactly the kind of hidden outcome-tuned controller the §38
program is trying to avoid.

Therefore:

> **Do not advance a k6/k8 adaptive-budget gate from the currently stored basic
> fast-geometry diagnostics.**

A future revisit would require a materially different, independently motivated
uncertainty representation and a new development contract.

## Next scientific frontier

The fixed adaptive weighted k8 mechanism remains the supported boundary
compressor under N6/N8/N10.

The next clean question is generalization:

> does the same frozen k8 mechanism transfer to larger owner pools without
> retuning?

That question requires a new preregistered fresh-root experiment rather than
more spent-data tuning.

Reproducible diagnostic:

`experiments/ei_basin032_fast_geometry_confidence_diagnostic.py`

Raw output:

`runs/ei-basin032-fast-geometry-confidence-diagnostic-v1.json`
