# EI-BASIN-033 large-pool adaptive weighted k=8 transfer result v1

Status: **SUPPORT**

Per-regime:

- N12: **WEIGHTED-B8-TRANSFER-SUPPORT**
- N16: **WEIGHTED-B8-TRANSFER-SUPPORT**

Overall:

# **EI-BASIN-033 = SUPPORT**

## Purpose

EI-BASIN-033 prospectively tested whether the frozen adaptive weighted k=8
boundary compressor established by EI-BASIN-024 transfers beyond the previous
N6/N8/N10 owner-pool range, without retuning.

Fresh regimes:

- N12 owners;
- N16 owners.

The scientific candidate remained unchanged:

1. 16 calibration-fast proposals;
2. exact full-16 fast barycenter target;
3. exhaustive 8-of-16 support search;
4. lexicographically first minimum;
5. nonnegative sum-to-one convex weights;
6. exactly 8 owner-boundary evaluations;
7. weighted coordinate B8w;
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

Frozen upstream SHA-256 guards:

- EI-BASIN-016 model:
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`
- EI-BASIN-022 selector:
  `72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc`
- EI-BASIN-023 weight rule:
  `90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885`
- EI-BASIN-031 calibration fastpath:
  `06395d67f4f6e783933ac15ac76900af58269d6330c29ca102345ca4d5ae70f4`
- EI-BASIN-031 equivalence result:
  `ef2d56d2a40664d0481310c20f39984e851528d5a075ee25b93610fc64d21006`

Before formal roots:

- EI-008 historical freeze diff: **empty**
- focused EI-BASIN-033 formal tests: **7 / 7 PASS**
- arithmetic seed audit: **PASS**
- tracked deterministic regression: **338 / 338 PASS**
- fresh generated seed band:
  **111,201,510,440 .. 112,532,125,909**
- frozen conservative prior generated-seed upper band:
  **100,000,000,000**
- within-regime seed overlap: **0**
- cross-regime seed overlap: **0**

## EI-BASIN-031 implementation equivalence

EI-BASIN-033 used the verified calibration-only fast-vector helper.

This changed no scientific estimator.

EI-BASIN-031 had previously audited:

- 591 spent states;
- 9456 proposal vectors;
- 0 proposal-vector mismatches;
- maximum absolute element difference 0.0;
- 0 fast-matrix mismatches;
- 0 support mismatches;
- 0 convex-weight mismatches.

EI-BASIN-033 records:

`scientific_algorithm_changed = false`

## Fresh population

Each regime used exactly:

- 64 worlds/block;
- 4 blocks;
- 256 worlds total;
- no staged accrual;
- no replacement roots;
- no post-gate extra worlds.

Frozen population gate:

- >=128 primary states total;
- >=24 primary states in every block.

### N12

- worlds: **256**
- primary states: **217**
- blocks: **56 / 52 / 54 / 55**
- exclusions: **39** no natural dormant state
- population gate: **PASS**

### N16

- worlds: **256**
- primary states: **222**
- blocks: **53 / 56 / 56 / 57**
- exclusions: **34** no natural dormant state
- population gate: **PASS**

No q50 or nonfinite-boundary exclusion was required among the natural states.

Canonical eligibility SHA-256:

`22d015badb75b7a71fd7e1eb831db987308cbdf400bd8f07807b5921dcbc45d9`

Batch eligibility SHA-256:

- N12:
  `bc3116343f345f9c759c3c8f6c4510ccc187be3639d4c53dec22d6d225d4656f`
- N16:
  `3c2e4b79f9db96710afd9ef17be767906fe5a419d7a2cb5b0e8d3e238c4d9782`

Both regimes' eligibility was frozen before either outcome bank was opened.

## Primary contract

### Primary A — B8w superiority over q50

Per state:

`D_8Q = logloss(q50) - logloss(B8w)`

PASS iff:

- mean > 0;
- one-sided lower95 > 0.

### Primary B — B8w non-inferiority to B16

Per state:

`D_816 = logloss(B8w) - logloss(B16)`

Frozen margin:

`delta = 0.01`

PASS iff:

- one-sided upper95 < 0.01.

Each contrast uses:

- 100000 paired state-level bootstrap replicates;
- within-block resampling preserving observed block sizes;
- preregistered regime-specific bootstrap seed.

## N12 result

Mean log loss:

- q50: **0.517154**
- B8w: **0.454916**
- B16: **0.455351**

Primary A:

- mean advantage: **+0.062238**
- one-sided lower95: **+0.038812**
- one-sided upper95: **+0.085880**
- two-sided95: **[+0.034364, +0.090437]**
- **PASS**

Primary B:

- mean B8w-minus-B16: **-0.000435**
- one-sided upper95: **+0.003061 < 0.01**
- two-sided95: **[-0.004589, +0.003738]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.005546**
- normalized RMSE: **0.110284**
- MAE: **0.003886**
- bias: **+0.000095**
- Spearman(B8w,B16): **0.990375**

Frozen-probability reconstruction:

- RMSE: **0.026439**
- MAE: **0.015793**
- bias: **-0.000348**

Weight behavior:

- mean ESS: **7.637**
- minimum ESS: **6.780**
- mean max weight: **0.1700**
- maximum single weight: **0.2590**
- unique selected subsets: **214 / 217**

Therefore:

# **N12 = WEIGHTED-B8-TRANSFER-SUPPORT**

## N16 result

Mean log loss:

- q50: **0.483285**
- B8w: **0.409106**
- B16: **0.408475**

Primary A:

- mean advantage: **+0.074179**
- one-sided lower95: **+0.032634**
- one-sided upper95: **+0.115293**
- two-sided95: **[+0.024677, +0.122853]**
- **PASS**

Primary B:

- mean B8w-minus-B16: **+0.000632**
- one-sided upper95: **+0.003826 < 0.01**
- two-sided95: **[-0.003050, +0.004459]**
- **PASS**

Coordinate reconstruction:

- RMSE: **0.006141**
- normalized RMSE: **0.096717**
- MAE: **0.004203**
- bias: **+0.000228**
- Spearman(B8w,B16): **0.994811**

Frozen-probability reconstruction:

- RMSE: **0.023038**
- MAE: **0.013387**
- bias: **-0.001229**

Weight behavior:

- mean ESS: **7.615**
- minimum ESS: **6.762**
- mean max weight: **0.1731**
- maximum single weight: **0.2575**
- unique selected subsets: **222 / 222**

Therefore:

# **N16 = WEIGHTED-B8-TRANSFER-SUPPORT**

## Overall verdict

Both population gates passed.

Both regimes passed Primary A.

Both regimes passed Primary B with substantial room inside the frozen
non-inferiority margin.

Therefore:

# **EI-BASIN-033 = SUPPORT**

## Expanded formal transfer range

The formal adaptive weighted k8 transfer evidence is now:

```text
N6   -> SUPPORT
N8   -> SUPPORT
N10  -> SUPPORT
N12  -> SUPPORT
N16  -> SUPPORT
```

The same frozen scientific mechanism was used throughout.

This materially strengthens the claim that state-adaptive weighted
eight-context quadrature is not narrowly tuned to the original N6/N8/N10
owner-pool range.

## Scientific interpretation

The strongest defensible interpretation is:

> The owner-boundary coordinate remains compressible to eight state-adaptively
> selected and convex-weighted boundary evaluations across fresh owner pools
> from N6 through N16 under the tested generator and outcome contract.

The N16 result is particularly useful because increasing owner count did not
produce an obvious fidelity collapse:

- coordinate Spearman remains **0.9948**;
- normalized coordinate RMSE is **0.0967**;
- B8w is prospectively non-inferior to B16 with upper95 **0.00383**, far inside
  the frozen 0.01 margin.

Support remains highly state-dependent rather than converging to one fixed
subset.

Thus the earlier EI-BASIN-019 failure continues to be best explained by the
lack of state-adaptive quadrature, not by a requirement to evaluate all 16
boundary contexts.

## What this does not prove

EI-BASIN-033 does not prove:

- universal transfer to arbitrary owner counts;
- transfer to a different world generator;
- that eight boundary evaluations are globally minimal;
- that 16 calibration proposals are globally minimal;
- that the boundary coordinate is a universal sufficient statistic;
- prospective utility;
- semantic interest, curiosity, desire, or awareness.

§38 remains open/exploratory.

## Execution / recovery note

Formal execution was batched by regime.

Eligibility:

1. N12 eligibility frozen;
2. N16 eligibility frozen;
3. canonical eligibility frozen;
4. only then were future outcome banks opened.

Outcomes:

1. N12 outcome batch frozen;
2. N16 outcome batch frozen.

Batch outcome SHA-256:

- N12:
  `a913ac8cd81f65727885c26f008643cb2755872c44fbf82cf8d77306179cad26`
- N16:
  `429ce94a8d27b6267192ec08f2ff529aec609d9ad0d1ace42d8187419371b9e6`

Canonical outcome SHA-256:

`92fba7ec59b0b6f64d0c1b18db976aef7089c563bc53708b2efb676068062234`

During finalization, two finalize invocations overlapped at the orchestration
layer. One completed successfully and wrote the canonical outcome plus summary;
the other subsequently hit the pre-existing canonical-file guard and exited
before scoring.

Read-only recovery verification established:

- canonical outcome row count: **439 = 217 + 222**;
- canonical outcome SHA-256 exactly equals the byte-for-byte concatenation of
  the frozen N12 and N16 outcome batches;
- summary's recorded canonical outcome hash matches that file;
- summary's recorded eligibility hash matches the frozen canonical eligibility;
- no scientific data, threshold, bootstrap seed, or score was changed;
- no bootstrap rerun was needed after verification.

This was an execution-concurrency artifact only.

## Timing diagnostics

Calibration fastpath proposal generation mean:

- N12: **0.358 s/state**
- N16: **0.282 s/state**

Median:

- N12: **0.253 s/state**
- N16: **0.257 s/state**

Support selection + weighting mean:

- N12: **0.0268 s/state**
- N16: **0.0180 s/state**

Candidate eight-boundary evaluation mean:

- N12: **0.0059 s/state**
- N16: **0.0061 s/state**

These timings are implementation diagnostics only and are not part of the
formal verdict.

## Next research boundary

Do not retune adaptive k8 from EI-BASIN-033 outcomes.

Owner-count extrapolation has now been extended substantially under the current
generator.

The next high-information question should no longer be another nearby owner
count. More useful frontiers include:

1. **generator shift** — test whether the frozen boundary mechanism survives a
   materially different environment/world distribution;
2. **causal boundary intervention** — intervene on the compressed boundary
   coordinate or its local geometry under matched states, rather than only
   predict future capture;
3. **long mixed-lifetime composition** — reconnect the local basin mechanism to
   §38's ecological lifetime question;
4. revisit sub-k8 budget only with a materially different surrogate, not from
   EI-BASIN-026/027/028 outcome tuning.

Raw formal artifacts:

`runs/ei-basin033-large-pool-k8-transfer-v1/`
