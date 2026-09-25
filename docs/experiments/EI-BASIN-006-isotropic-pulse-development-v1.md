# EI-BASIN-006 isotropic shared-fast pulse family — development v1

Status: **DEVELOPMENT ONLY / EI-BASIN-005 ROOTS ARE SPENT**

This development audit uses the already-spent EI-BASIN-005 held-out roots only
to calibrate a genuinely different shared-context intervention family.

It does **not** use q50-to-outcome association during scale selection. Only the
marginal pulse-response distribution is inspected.

## Intervention family

For each spent EI-BASIN-005 primary state:

1. reconstruct the exact selected dormant state using the frozen
   EI-BASIN-005 generator;
2. compute the canonical decision-relevant SVD basis from centered handle
   coordinates;
3. sample a Gaussian coefficient vector in that basis using a deterministic
   label/root/index seed;
4. normalize the coefficient vector and map it back to state space;
5. add a fixed-norm shared fast pulse along that direction to the selected
   dormant fast context;
6. hold both slow states fixed;
7. evaluate the exact endpoint owner decisions.

This intervention does not call cached wash, chapter, or quiet tick. It is a
direct shared fast-state displacement in the decision-relevant subspace.

## Predeclared development radii

Before inspecting marginal responses, four absolute pulse norms were listed:

- 0.25
- 0.5
- 1.0
- 2.0

Each state receives 64 deterministic isotropic pulse directions at each radius.

Scale choice uses only floor/ceiling and broad outcome spread. It does not use
correlation with q50 or any other observability coordinate.

## Spent development population

The deterministic reconstruction recovers the same 95 primary-eligible
EI-BASIN-005 states:

- block counts: 27 / 21 / 26 / 21.

## Marginal response by radius

Radius 0.25:

- mean exposure: **0.1793**
- median: **0.0781**
- zero-exposure states: **29 / 95**
- fully exposed states: **0**
- q10-q90: **0.0-0.5**
- median distinct endpoint-owner pairs: **2**

Radius 0.5:

- mean exposure: **0.2536**
- median: **0.2031**
- zero-exposure states: **13 / 95**
- fully exposed states: **0**
- q10-q90: **0.0-0.5469**
- median distinct endpoint-owner pairs: **4**

Radius 1.0:

- mean exposure: **0.3201**
- median: **0.2969**
- zero-exposure states: **2 / 95**
- fully exposed states: **0**
- q10-q90: **0.125-0.5719**
- median distinct endpoint-owner pairs: **9**

Radius 2.0:

- mean exposure: **0.3041**
- median: **0.2813**
- zero-exposure states: **1 / 95**
- fully exposed states: **0**
- q10-q90: **0.125-0.5031**
- median distinct endpoint-owner pairs: **17**

## Development choice

Freeze pulse norm **1.0** for the held-out transfer test.

Reason:

- it largely removes the floor seen at 0.25 and 0.5;
- it does not approach a ceiling;
- it retains a broad response distribution;
- compared with 2.0 it crosses substantially fewer owner cells, so the
  intervention remains more local while still non-degenerate.

No q50 association was inspected or used to choose this radius.

## Transfer question

The held-out question becomes:

> Does the q50 observability coordinate validated against independent cached
> washes in EI-BASIN-005 transfer to a direct isotropic shared-fast pulse family
> that does not use the wash generator?

A fresh preregistration must freeze:

- new root family;
- fresh dormant-state generator namespace;
- isotropic pulse seed namespace;
- 64 pulses/state;
- fixed pulse norm 1.0;
- q50 as the sole primary predictor;
- block-stratified one-sided Spearman test;
- population gate;
- no secondary rescue.

## File

- development runner:
  `experiments/ei_basin006_isotropic_pulse_dev.py`
