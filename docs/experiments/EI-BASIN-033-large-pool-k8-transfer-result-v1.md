# EI-BASIN-033 large-pool adaptive weighted k=8 transfer result v1

Status: **SUPPORT**

Per-regime status:

- N12: **WEIGHTED-B8-TRANSFER-SUPPORT**
- N16: **WEIGHTED-B8-TRANSFER-SUPPORT**

Overall:

# **EI-BASIN-033 = SUPPORT**

## Purpose

EI-BASIN-033 tested whether the unchanged adaptive weighted k=8 boundary
compressor, formally supported in EI-BASIN-024 on fresh N6/N8/N10 populations,
continues to transfer when owner-pool size is increased to N12 and N16.

No scientific parameter was retuned.

The frozen candidate remained:

1. 16 calibration-fast proposals;
2. exact full-16 fast-barycenter target;
3. exhaustive 8-of-16 support search;
4. lexicographically first minimum;
5. nonnegative sum-to-one convex weights;
6. exactly 8 owner-boundary evaluations;
7. weighted boundary coordinate B8w;
8. unchanged EI-BASIN-016 boundary model.

Full B16 remained evaluation-only.

## Frozen lineage

Design:

`5a8561e Design EI-BASIN-033 large pool k8 transfer`

Preregistration:

`6b0cb6d Preregister EI-BASIN-033 large pool k8 transfer`

Implementation freeze:

`d19e741 Implement EI-BASIN-033 large pool k8 transfer`

Frozen preregistration SHA-256:

`a6acc95b7826940e847745533c4faf7051fb7a61b2853ec2cf0dea274246cfc1`

Frozen upstream guards:

- EI-BASIN-016 model:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`
- EI-BASIN-022 selector:
  `72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc`
- EI-BASIN-023 weight rule:
  `90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885`

EI-BASIN-031 calibration fastpath:

- helper SHA-256:
  `06395d67f4f6e783933ac15ac76900af58269d6330c29ca102345ca4d5ae70f4`
- equivalence-result SHA-256:
  `ef2d56d2a40664d0481310c20f39984e851528d5a075ee25b93610fc64d21006`

The fastpath was used only as the previously audited bitwise-equivalent
calibration implementation layer.

## Pre-opening integrity

Before formal roots were opened:

- design committed;
- preregistration committed;
- implementation committed;
- formal EI-BASIN-033 tests: **7 / 7 PASS**;
- tracked deterministic regression: **338 / 338 PASS**;
- seed arithmetic audit: **PASS**;
- internal seed overlap: **0**;
- cross-regime seed overlap: **0**;
- fresh generated seed band:
  **111,201,510,440 .. 112,532,125,909**;
- conservative prior generated-seed upper band:
  **100,000,000,000**.

Therefore the fresh seed band was numerically separated from prior formal
spaces before execution.

## Phase separation

Execution respected the preregistered order:

1. freeze N12 eligibility;
2. freeze N16 eligibility;
3. finalize and hash canonical eligibility;
4. verify both population gates pass;
5. open N12 outcome bank;
6. open N16 outcome bank;
7. finalize outcomes and run frozen bootstrap inference.

Canonical eligibility SHA-256:

`22d015badb75b7a71fd7e1eb831db987308cbdf400bd8f07807b5921dcbc45d9`

Outcome batch SHA-256:

- N12:
  `a913ac8cd81f65727885c26f008643cb2755872c44fbf82cf8d77306179cad26`
- N16:
  `429ce94a8d27b6267192ec08f2ff529aec609d9ad0d1ace42d8187419371b9e6`

Canonical outcome SHA-256:

`92fba7ec59b0b6f64d0c1b18db976aef7089c563bc53708b2efb676068062234`

Scientific algorithm changed during execution:

`false`

## Population

Each regime used exactly:

- 64 worlds/block;
- 4 blocks;
- 256 worlds total;
- no staged accrual;
- no replacement roots;
- no extra rescue worlds.

Frozen population gate:

- primary total >=128;
- every block >=24.

### N12

- worlds: **256**
- primary eligible: **217**
- blocks: **56 / 52 / 54 / 55**
- exclusions: **39** no natural dormant state
- gate: **PASS**

### N16

- worlds: **256**
- primary eligible: **222**
- blocks: **53 / 56 / 56 / 57**
- exclusions: **34** no natural dormant state
- gate: **PASS**

## Primary A — B8w superiority over q50

Per state:

`D_8Q = logloss(q50) - logloss(B8w)`

Inference:

- 100000 paired state-level bootstrap replicates;
- resampling within block;
- frozen regime-specific seeds.

### N12

- mean D_8Q: **+0.062238**
- one-sided lower95: **+0.038812**
- two-sided95: **[+0.034364, +0.090437]**
- **PASS**

Mean log loss:

- q50: **0.517154**
- B8w: **0.454916**
- B16: **0.455351**

### N16

- mean D_8Q: **+0.074179**
- one-sided lower95: **+0.032634**
- two-sided95: **[+0.024677, +0.122853]**
- **PASS**

Mean log loss:

- q50: **0.483285**
- B8w: **0.409106**
- B16: **0.408475**

Thus adaptive weighted B8 remains prospectively more informative than frozen
q50 in both larger owner-pool regimes.

## Primary B — B8w non-inferiority to B16

Per state:

`D_816 = logloss(B8w) - logloss(B16)`

Frozen margin:

`delta = 0.01`

PASS iff one-sided upper95 < 0.01.

### N12

- mean degradation: **-0.000435**
- one-sided upper95: **+0.003061**
- two-sided95: **[-0.004589, +0.003738]**
- **PASS**

B8w is slightly better than B16 in mean log loss on this sample, but the
formal claim remains non-inferiority rather than superiority.

### N16

- mean degradation: **+0.000632**
- one-sided upper95: **+0.003826**
- two-sided95: **[-0.003050, +0.004459]**
- **PASS**

Both upper bounds are comfortably below the frozen 0.01 margin.

## Coordinate reconstruction

### N12

- RMSE: **0.005546**
- normalized RMSE: **0.110284**
- MAE: **0.003886**
- bias: **+0.000095**
- Spearman(B8w,B16): **0.990375**

### N16

- RMSE: **0.006141**
- normalized RMSE: **0.096717**
- MAE: **0.004203**
- bias: **+0.000228**
- Spearman(B8w,B16): **0.994811**

## Probability reconstruction

### N12

- RMSE: **0.026439**
- MAE: **0.015793**
- bias: **-0.000348**

### N16

- RMSE: **0.023038**
- MAE: **0.013387**
- bias: **-0.001229**

## Weight / support diagnostics

### N12

- mean ESS: **7.637**
- minimum ESS: **6.780**
- mean max weight: **0.1700**
- maximum single weight: **0.2590**
- unique selected subsets: **214 / 217**

### N16

- mean ESS: **7.615**
- minimum ESS: **6.762**
- mean max weight: **0.1731**
- maximum single weight: **0.2575**
- unique selected subsets: **222 / 222**

The weighted supports remain non-degenerate and strongly state-dependent.

## Calibration fastpath timing

Observed proposal-generation timing under EI-BASIN-033:

### N12

- mean: **0.358 s/state**
- median: **0.253 s/state**

### N16

- mean: **0.282 s/state**
- median: **0.257 s/state**

These timings are implementation diagnostics only and are not part of the
formal scientific verdict.

They are consistent with EI-BASIN-031's conclusion that calibration fastpath
can materially reduce proposal-generation cost while preserving bitwise
scientific outputs.

## Formal verdict

Both regimes satisfy:

- population gate PASS;
- Primary A PASS;
- Primary B PASS.

Therefore:

# **EI-BASIN-033 = SUPPORT**

The frozen adaptive weighted k=8 compressor now has prospective transfer
support across the tested owner-pool regimes:

`N6 / N8 / N10 / N12 / N16`

under their respective fresh confirmatory experiments.

## Scientific interpretation

The strongest defensible conclusion is:

> The adaptive weighted eight-boundary coordinate is not merely tuned to the
> N6/N8/N10 range. Without refitting or regime-specific tuning, it continues to
> preserve the full-B16 predictive signal within the preregistered 0.01
> non-inferiority margin at fresh N12 and N16 owner pools, while remaining
> superior to the frozen q50 baseline.

This materially strengthens the interpretation of B8w as a transferable
compressed reaction coordinate for the tested basin-capture dynamics.

It does not make the mechanism semantic or intentional.

## What this does not prove

EI-BASIN-033 does **not** prove:

- universal transfer to arbitrary owner counts;
- asymptotic owner-count invariance;
- transfer to a different world generator;
- that 8 boundary evaluations are globally minimal;
- that 16 proposals are globally minimal;
- that the boundary coordinate represents subjective interest, curiosity, or
  value;
- prospective utility of self-reactivation;
- that B8w alone determines future behavior.

The supported interpretation remains mechanistic:

`retained slow geometry + local fast context -> compressed boundary coordinate
-> predictive capture/turnover dynamics`

within the tested experimental family.

## Next scientific frontier

The current evidence no longer makes another nearby owner-count point the most
informative immediate experiment.

Higher-information next questions include:

1. characterize how reconstruction error scales with owner count across the
   now-supported N6/N8/N10/N12/N16 range;
2. test whether a materially different world generator preserves the same
   reaction coordinate;
3. connect B8w back to longer mixed-lifetime allocation dynamics rather than
   only the local basin-capture protocol;
4. preserve current negative evidence on fixed k6/k7 and avoid using this
   positive result to retune those failed candidates.

Raw formal execution:

`runs/ei-basin033-large-pool-k8-transfer-v1/`
