# EI-BASIN-001 — Calibration Freeze Before Holdout

Status: **FROZEN — Track-A predictor parameters fixed before any Track-B world is instantiated**

Date: 2026-09-21

Preregistration freeze:

- `957d05c`
- `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`

Implementation freeze:

- `6c57170e184901e8f9aaad81b39b9f88c5b07b62`

## Track A population

Only the preregistered calibration roots were instantiated:

- 228M block
- 229M block
- 230M block
- 231M block

Total:

**64 calibration lifetimes**

No 232M–235M holdout world had been instantiated when this freeze was written.

## Frozen predictor parameters

The preregistered ordinary least-squares capture law is:

`C_hat(G)=clip(alpha + beta*G, 0, 8)`

Frozen coefficients:

- `alpha = 3.83935419875841`
- `beta = 30.160150894190057`

The preregistered next-same threshold is:

- `tau = 0.008065953799713185`

These values may not be refit or changed after Track-B evaluation begins.

## Calibration-only diagnostics

Track-A action rate:

**1.0000**

Track-A selected-handle evaluator-OPEN precision:

**0.84375**

Gap/capture Pearson correlation:

**+0.7299823975**

Clipped-law prediction correlation:

**+0.7923782787**

Clipped-law R²:

**0.5825147090**

Clipped-law RMSE:

**2.3321072865 capture steps**

Next-same threshold calibration:

- accuracy: **0.90625**
- balanced accuracy: **0.9166666667**
- sensitivity: **0.8958333333**
- specificity: **0.9375**

Reporting-only slow/full diagnostic:

- FULL/SLOW next-owner agreement: **0.921875**
- mean post-wash fast anisotropy: **0.2824891737**
- maximum post-wash fast anisotropy: **0.6561435783**

## Calibration artifact binding

Raw calibration artifact:

- `runs/ei-basin001-confirmatory-v1/calibration.jsonl`

Frozen fit artifact:

- `runs/ei-basin001-confirmatory-v1/calibration_fit.json`

SHA-256 of `calibration_fit.json` at freeze:

`d5b7da7b69e7e9e7892c24f81e2bb16c30ac3a3e3131d8da6d915a0c98d9a3bf`

## Boundary

This freeze records calibration only.

It is not a PASS result.

The scientific test remains the preregistered independent Track-B prediction on untouched 232M–235M roots using these frozen coefficients and threshold without refitting.
