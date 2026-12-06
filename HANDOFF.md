# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-29
Working directory: `/home/chillizu/Projects/Folunar`
Branch: `main`
Latest formal integrated result commit: `6865722 Record WHOLE-005 v3 integrated lifecycle support`
Latest longitudinal preregistration: `322aaf9 Preregister LONG-001 seven-day lifetime`
Latest formal basin result commit: `90443d2 Record EI-BASIN-033 large pool k8 transfer support`
Latest reporting-only diagnostic: `abab027 Record EI-BASIN-032 fast geometry confidence no-signal`
Latest development result: `3152180 Record EI-BASIN-029 proposal budget no-go`
Latest search-approximation result: `fabafd7 Record EI-BASIN-030 search approximation no-go`
Latest implementation-equivalence result: `c407a1b Record EI-BASIN-031 calibration fastpath equivalence`
EI-BASIN-032 status: **REPORTING-ONLY / NO STRONG SIGNAL**
EI-BASIN-033 status: **SUPPORT**
WHOLE-005 v1 status: **DEVELOPMENT-NO-GO**
WHOLE-005 v2 status: **INVALID / instrumentation race**
WHOLE-005 v3 status: **SUPPORT**
LONG-001 status: **PAUSED BY USER / #26 SPENT / SUPPORT UNREACHABLE**

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **LONG-001 v1 live execution after WHOLE-005 v3 held-out SUPPORT. Formal T0 already exists, ordinary window 0 is complete, #26 is spent, and all frozen candidate/protocol/runner/verifier/manifest sources must remain unchanged until the longitudinal verdict. Execute only due six-hour windows; final causal probes remain illegal before T0+604800 real seconds.**

Current formal edge:

- EI-BASIN-016: full-context `B_nat` observational model **SUPPORT**;
- EI-BASIN-017: fixed 4-context compression **NO-SUPPORT**;
- EI-BASIN-018: fixed 8-context compression **SUPPORT** in N8;
- EI-BASIN-019: fixed B8 pool-size transfer **NO-SUPPORT** because N10 failed;
- EI-BASIN-021: full B16 transfer across fresh N6/N10 **SUPPORT**;
- EI-BASIN-022: state-adaptive 8-context fast-mean quadrature, development only;
- EI-BASIN-023: geometry-only convex weighted adaptive B8, development only;
- EI-BASIN-024 N6: weighted adaptive B8 **TRANSFER-SUPPORT**;
- EI-BASIN-024 N8: weighted adaptive B8 **TRANSFER-SUPPORT**;
- EI-BASIN-024 N10: weighted adaptive B8 **TRANSFER-SUPPORT**;
- EI-BASIN-024 overall: **SUPPORT**;
- EI-BASIN-025: outcome-independent adaptive weighted k=6 budget development **GO-CANDIDATE / DEVELOPMENT ONLY**;
- EI-BASIN-026 N6: adaptive weighted B6 **TRANSFER-NO-SUPPORT** (Primary B failed);
- EI-BASIN-026 N8: adaptive weighted B6 **TRANSFER-SUPPORT**;
- EI-BASIN-026 N10: adaptive weighted B6 **TRANSFER-NO-SUPPORT** (Primary B failed by a very narrow margin);
- EI-BASIN-026 overall: **NO-SUPPORT**;
- EI-BASIN-027: direct global adaptive weighted k=7 **DEVELOPMENT-NO-GO** (worst probability cell failed);
- EI-BASIN-028: nested k8-prune weighted k=7 **DEVELOPMENT-NO-GO** (worst probability cell failed in a different cell);
- EI-BASIN-029: reduced prefix proposal budgets M=8..15 **DEVELOPMENT-NO-GO**;
- EI-BASIN-030: backward-elimination k8 search approximation **DEVELOPMENT-NO-GO**;
- EI-BASIN-031: calibration fast-only implementation **EQUIVALENCE-PASS**;
- EI-BASIN-032: fast-geometry k6 confidence diagnostic **NO STRONG SIGNAL**;
- EI-BASIN-033 N12: weighted adaptive B8 **TRANSFER-SUPPORT**;
- EI-BASIN-033 N16: weighted adaptive B8 **TRANSFER-SUPPORT**;
- EI-BASIN-033 overall: **SUPPORT**.

Latest formal integrated result:

`6865722 Record WHOLE-005 v3 integrated lifecycle support`

Formal integrated result file:

`docs/experiments/WHOLE-005-raw-embodied-persistent-lifecycle-v3-result.md`

Latest formal basin result remains:

`90443d2 Record EI-BASIN-033 large pool k8 transfer support`

The central compression result is now:

> eight owner-boundary evaluations are sufficient under the tested
> N6/N8/N10/N12/N16 regimes when support and aggregation are chosen per state
> from pre-outcome calibration-fast geometry; one globally fixed eight-context
> subset is not.

The frozen adaptive rule is:

1. generate 16 calibration-fast proposals;
2. choose 8 whose unweighted fast barycenter best approximates the full 16;
3. solve nonnegative sum-to-one weights minimizing selected-fast barycenter
   error to the full-16 barycenter;
4. evaluate owner-boundary distance only on those 8;
5. use the convex weighted boundary mean `B8w`;
6. map `B8w` through the unchanged EI-BASIN-016 boundary model.

No outcome enters context selection or weighting.

Fresh EI-BASIN-024 population:

- N6 primary states: **184 / 256**, blocks **44 / 50 / 43 / 47**;
- N8 primary states: **182 / 256**, blocks **47 / 44 / 41 / 50**;
- N10 primary states: **201 / 256**, blocks **50 / 50 / 45 / 56**;
- all three population gates passed.

Fresh primary A, `logloss(q50)-logloss(B8w)`:

- N6 mean **+0.094435**, lower95 **+0.061889**;
- N8 mean **+0.079024**, lower95 **+0.044015**;
- N10 mean **+0.093067**, lower95 **+0.058007**;
- all **PASS**.

Fresh primary B, `logloss(B8w)-logloss(B16)`, frozen margin 0.01:

- N6 mean **+0.002372**, upper95 **+0.007412**;
- N8 mean **-0.001443**, upper95 **+0.002465**;
- N10 mean **+0.002979**, upper95 **+0.006966**;
- all **PASS**.

Coordinate fidelity:

- N6 Spearman(B8w,B16) **0.990975**;
- N8 **0.990194**;
- N10 **0.993177**.

The weights remain non-degenerate:

- mean effective sample size about **7.59–7.65**;
- maximum observed single weight < **0.284**;
- selected support is strongly state-dependent:
  N6 **183 / 184**, N8 **180 / 182**, N10 **201 / 201** unique subsets.

Thus EI-BASIN-019 remains **NO-SUPPORT**, but its failure boundary is now
resolved more sharply:

```text
fixed B8
    -> N10 transfer failure

full B16
    -> N6 / N8 / N10 transfer

state-adaptive weighted B8
    -> N6 / N8 / N10 transfer
```

The tested missing ingredient was therefore **adaptive quadrature**, not an
intrinsic requirement for all 16 boundary evaluations.

Execution / integrity:

- implementation frozen before fresh roots in `b8b2d7e`;
- EI-008 frozen candidate unchanged;
- EI-BASIN-024 preregistration unchanged from `dd39f86`;
- EI-BASIN-016 model, EI-BASIN-022 selector and EI-BASIN-023 weight-rule
  hashes unchanged;
- fresh seed spaces internally and cross-regime disjoint;
- canonical eligibility SHA-256:
  `316a4aec60daa93d4464b70b5d18f670f7899c2a70279490bae06b769875564a`;
- canonical outcome SHA-256:
  `a1836a43b2eee77161ef5a0683a9e0d1a271b34fb89c26473efe82bbf7f9e9cb`;
- unique tracked post-result regression **300 / 300 PASS**.

Execution recovery note:

- two all-regime eligibility invocations hit MioDesk's 600-second wrapper limit
  before writing output;
- recovery re-executed the same committed deterministic `_eligibility_world`
  per regime on the same preregistered roots/namespaces;
- no outcome had been opened before eligibility was frozen;
- the stock outcome wrapper also had a JSON int-key/string-key gate-comparison
  bug after reload;
- recovery normalized only serialized block-key types and called the same
  committed `_outcome_world` / `_score_regime` functions;
- scientific algorithm / threshold / population / seed contract changed:
  **false**.

### EI-BASIN-025 — k=6 budget-frontier development

Canonical result:

`docs/experiments/EI-BASIN-025-adaptive-weighted-k6-development-result-v1.md`

Commits:

- design: `b53e1c7 Design EI-BASIN-025 k6 budget frontier`;
- implementation: `059b3d0 Implement EI-BASIN-025 k6 geometry development`;
- reporting-only comparator-key fix: `efca902 Fix EI-BASIN-025 k8 reference lookup`;
- result: `da4a05c Record EI-BASIN-025 k6 development go`.

This stage used only already-spent pre-EI-BASIN-024 geometry and explicitly did
**not** read EI-BASIN-024 outcomes.

Frozen k=6 rule:

1. generate the same 16 calibration-fast proposals;
2. enumerate all `C(16,6)=8008` six-context subsets;
3. choose the lexicographically first subset whose unweighted fast barycenter
   best approximates the full-16 fast barycenter;
4. solve nonnegative sum-to-one convex weights on those six fasts;
5. apply the weights to exactly six owner-boundary evaluations to form `B6w`.

Development population: N6 **172**, N8 **216**, N10 **203**, total **591**.

All four frozen GO gates passed:

- worst-regime coordinate nRMSE **0.132273 <= 0.135998**;
- mean-regime coordinate nRMSE **0.127659 <= 0.134041**;
- worst regime×block probability RMSE **0.038396 <= 0.039451**;
- mean regime×block probability RMSE **0.029142 <= 0.033304**.

The support remained state-adaptive and non-degenerate:

- **565 / 591** unique selected subsets;
- mean effective sample size **5.768**;
- maximum observed single weight **0.3464**.

Therefore EI-BASIN-025 is **GO-CANDIDATE**, not transfer evidence.

### EI-BASIN-026 — fresh adaptive weighted k=6 transfer NO-SUPPORT

Canonical result:

`docs/experiments/EI-BASIN-026-weighted-adaptive-k6-transfer-result-v1.md`

Commits:

- design: `fb5a173 Design EI-BASIN-026 k6 transfer`;
- preregistration: `21f8250 Preregister EI-BASIN-026 k6 transfer`;
- implementation freeze: `0246fb5 Implement EI-BASIN-026 k6 transfer`;
- result: `955881d Record EI-BASIN-026 k6 transfer no-support`.

Formal execution respected the preregistered phase boundary:

1. N6/N8/N10 eligibility batches were generated separately;
2. all three population gates passed;
3. canonical eligibility was frozen before any outcome bank was opened;
4. N6/N8/N10 outcome batches were then generated separately;
5. frozen 100000-replicate block-stratified bootstrap inference was applied
   without refit or threshold change.

Fresh population:

- N6: **173 / 256**, blocks **44 / 42 / 43 / 44**;
- N8: **198 / 256**, blocks **51 / 50 / 51 / 46**;
- N10: **205 / 256**, blocks **51 / 52 / 50 / 52**;
- all population gates **PASS**.

Canonical eligibility SHA-256:

`24ff802f5288ff7dea380e5ced5ea69b75d570503cbb90c3c899f2e779f1780c`

Canonical outcome SHA-256:

`f8ff2bc9efd5a04a2174fb6dd10d53b248b7c27a12ebd47e3f275f9c1b02410a`

Primary A, `logloss(q50)-logloss(B6w)`:

- N6 mean **+0.082308**, lower95 **+0.050112** — **PASS**;
- N8 mean **+0.076985**, lower95 **+0.042462** — **PASS**;
- N10 mean **+0.076502**, lower95 **+0.041213** — **PASS**.

Thus six-context adaptive weighted boundary geometry remains substantially more
informative than q50 in all three fresh regimes.

Primary B, `logloss(B6w)-logloss(B16)`, frozen non-inferiority margin 0.01:

- N6 mean **+0.006283**, upper95 **+0.011217** — **FAIL**;
- N8 mean **+0.000514**, upper95 **+0.004335** — **PASS**;
- N10 mean **+0.005375**, upper95 **+0.0100062** — **FAIL**.

N10 misses the strict frozen boundary by only about **6.18e-06**, but the
preregistered criterion is `upper95 < 0.01`; it is therefore a formal failure
and may not be rescued by rounding or secondary evidence.

Coordinate fidelity remains high:

- N6 Spearman(B6w,B16) **0.991819**;
- N8 **0.989552**;
- N10 **0.990268**.

The weights remain non-degenerate:

- mean effective sample size about **5.76–5.79**;
- maximum observed single weight <= **0.333**;
- selected supports remain strongly state-dependent:
  N6 **172 / 173**, N8 **194 / 198**, N10 **200 / 205** unique subsets.

Formal verdict:

```text
adaptive weighted B8
    -> N6 / N8 / N10 SUPPORT

adaptive weighted B6
    -> N6 NO-SUPPORT
    -> N8 SUPPORT
    -> N10 NO-SUPPORT
    -> overall NO-SUPPORT
```

The current defensible compression boundary is therefore:

> six expensive owner-boundary evaluations retain a strong signal but are not
> sufficient, under the frozen 0.01 non-inferiority contract, to preserve B16
> predictive performance robustly across all tested N6/N8/N10 regimes.

This does **not** prove that 8 is globally minimal, that k=7 must pass, or that
no different outcome-independent k=6 estimator can succeed.

Integrity after result:

- focused recovery suite: **10 / 10 PASS**;
- tracked deterministic regression after formal result: **310 / 310 PASS**;
- scientific algorithm changed during execution: **false**;
- seed spaces remained internally and cross-regime disjoint.

Immediate next scientific action:

> **Do not tune the frozen k=6 candidate from EI-BASIN-026 outcomes. Treat
> EI-BASIN-026 as the formal lower-budget boundary for this algorithm, then use
> outcome-independent old/spent geometry if developing the next candidate.**

Highest-information next directions:

1. outcome-independent adaptive weighted **k=7** development to localize the
   tested boundary between supported k=8 and unsupported k=6;
2. separately test the **proposal-cost frontier** — reduce the 16 cheap
   calibration-fast proposals, not only expensive boundary evaluations;
3. replace exhaustive subset enumeration with a cheaper deterministic
   acquisition approximation and quantify reconstruction loss;
4. later test regime extrapolation beyond N6/N8/N10 under a new preregistration.

Do not retune EI-BASIN-026 and reuse its outcome as confirmatory evidence.
Do not reinterpret EI-BASIN-019 or EI-BASIN-026 as SUPPORT.
Do not claim that 8 is globally minimal.
Do not claim that k=7 transfers before a fresh preregistered test.
Do not claim that 16 proposal generation is free.

Tracked deterministic regression after EI-BASIN-028 is **319 / 319 PASS**.

### EI-BASIN-027 / 028 — k=7 boundary localization

EI-BASIN-027 design / implementation / result:

- `34b5509 Design EI-BASIN-027 k7 budget frontier`;
- `1466767 Implement EI-BASIN-027 k7 geometry development`;
- `aa2966d Record EI-BASIN-027 k7 development no-go`.

Direct global k=7 used the same 16 proposals, globally selected 7-of-16 by
unweighted fast-barycenter proximity, then solved convex weights. It improved
aggregate reconstruction but failed exactly one frozen gate:

- worst coordinate nRMSE **0.116226** — PASS;
- mean coordinate nRMSE **0.113618** — PASS;
- mean probability-cell RMSE **0.027408** — PASS;
- worst probability-cell RMSE **0.038814 > 0.038396** — FAIL;
- failing cell: **N8 block 3**.

Spent diagnostic:

- `67ac2a8 Diagnose EI-BASIN-027 k7 nonmonotonicity`;
- k7 weighted-fast error improved in **53 / 53** N8:b3 states;
- downstream absolute probability error improved in **26** and worsened in **27**;
- mean k6/k7 support overlap only **3.96** contexts;
- full k6 support retained in only **13 / 53** states.

Interpretation: improved calibration-fast barycenter reconstruction does not
imply monotonic downstream boundary/probability reconstruction, and independent
support reselection causes substantial support discontinuity.

EI-BASIN-028 design / implementation / result:

- `5b7d20d Design EI-BASIN-028 nested k7 development`;
- `0d2199e Implement EI-BASIN-028 nested k7 development`;
- `b85c6b7 Record EI-BASIN-028 nested k7 development no-go`.

Nested k7 forced every seven-context support to be a child of the already-
supported adaptive k8 support, choosing among only the eight possible children
by weighted-fast residual. It repaired N8:b3 but again failed one gate:

- worst coordinate nRMSE **0.112633** — PASS;
- mean coordinate nRMSE **0.111368** — PASS;
- mean probability-cell RMSE **0.026762** — PASS;
- worst probability-cell RMSE **0.038751 > 0.038396** — FAIL;
- failing cell shifted to **N10 block 1**.

Therefore support non-nestedness was only part of the problem. The remaining
instability is a surrogate mismatch between calibration-fast barycenter quality
and worst-cell owner-boundary/probability reconstruction.

Research decision:

> **Do not open any fresh k=7 transfer bank and do not create a third near-identical k=7 selector merely to chase the failing cell.**

Next high-information frontier:

1. keep the formally supported adaptive weighted **k=8** mechanism fixed;
2. reduce the **16 calibration-fast proposal** budget while keeping eight
   expensive boundary evaluations;
3. separately test cheaper deterministic acquisition/search approximations to
   replace exhaustive subset search;
4. only revisit boundary-evaluation budget with a materially different
   surrogate/model, not another minor selector tweak.

Do not relax EI-BASIN-027/028 gates after the results.
Do not reinterpret either development NO-GO as transfer evidence.

### EI-BASIN-029 / 030 / 031 — compute-cost frontier

EI-BASIN-029 proposal-budget frontier:

- design: `0692506 Design EI-BASIN-029 proposal budget frontier`;
- implementation: `255321e Implement EI-BASIN-029 proposal budget development`;
- result: `3152180 Record EI-BASIN-029 proposal budget no-go`;
- tested runtime proposal budgets M=8..15 with M=16 as exact integrity baseline;
- candidate at budget M used only prefix proposals `0..M-1`; no suffix proposal could enter support selection or weighting;
- M=16 reproduced the historical weighted-k8 development metrics with exact zero delta on all four aggregate metrics;
- **no M<16 passed all four frozen 75%-improvement-retention gates**;
- M=14 passed both probability gates but failed both coordinate gates;
- M=15 passed mean-coordinate and mean-probability gates but failed worst-coordinate and worst-probability gates;
- therefore the simple prefix-M / mean-of-M target family is **DEVELOPMENT-NO-GO**.

Mechanistic read: reducing proposal count changes both the available contexts
and the target barycenter. Even M=15 exactly matched the full-16 support in only
66/591 states, so a one-proposal target shift reorganizes support in most states.

EI-BASIN-030 search approximation:

- design: `1484cac Design EI-BASIN-030 backward elimination search`;
- implementation: `b6556fc Implement EI-BASIN-030 backward elimination search`;
- result: `fabafd7 Record EI-BASIN-030 search approximation no-go`;
- kept all 16 proposals, exact full-16 target, eight boundary evaluations and the same convex weighting;
- replaced exhaustive `C(16,8)=12870` search with deterministic backward elimination using exactly **100** child evaluations/state (**0.777%** of exhaustive candidates);
- failed all four frozen 90%-retention gates:
  worst coordinate nRMSE **0.130408**, mean **0.113163**,
  worst probability-cell RMSE **0.053161**, mean **0.028293**;
- support overlap with exhaustive selector averaged only **4.024/8** and exact support matched in **22/591** states;
- therefore this search approximation is **DEVELOPMENT-NO-GO**.

EI-BASIN-024 timing profile over 567 eligible fresh states:

- candidate geometry path mean share:
  proposal generation **96.39%**,
  selection+weighting **3.22%**,
  candidate boundary evaluation **0.39%**;
- full eligibility mean elapsed **14.17s/state**;
- across the full eligibility path, mean shares are approximately:
  upstream discovery/observability **83.0%**,
  proposal generation **16.4%**,
  selection **0.54%**,
  candidate boundary **0.07%**.

Thus exhaustive subset search is not the practical runtime bottleneck even
though its combinatorial count is large.

EI-BASIN-031 calibration fast-only equivalence:

- design: `aa03e27 Design EI-BASIN-031 calibration fastpath audit`;
- implementation: `2c41228 Implement EI-BASIN-031 calibration fastpath audit`;
- result: `c407a1b Record EI-BASIN-031 calibration fastpath equivalence`;
- helper: `src/folunar/calibration_fastpath.py`;
- restricted API returns only the final calibration fast vector and does not claim Q/rank state equivalence;
- audited all **591 states × 16 = 9456 proposal vectors**;
- proposal-vector mismatches **0/9456**;
- maximum absolute element difference **0.0**;
- 16×49 fast-matrix mismatches **0/591**;
- adaptive k8 subset mismatches **0/591**;
- convex-weight mismatches **0/591**;
- uniform and weighted residual mismatches **0/591**;
- status: **EQUIVALENCE-PASS**.

A 9-state cross-regime performance probe observed approximately **3.0× median
speedup** for 16-proposal calibration generation while preserving bitwise-fast
outputs. This is an implementation optimization only; it changes no scientific
estimator, proposal schedule, support, weights, B8w, model, or outcome.

Scope restriction: use the fastpath only where the calibration branch is
observed solely through its final `f` and then discarded. It is not a general
EI-008 wash/state replacement.

A separate rank-49 full-state shortcut probe preserved serialized state on 9
spent states but produced no speedup (median about 0.98×), so do not pursue it.

Tracked deterministic regression after EI-BASIN-031: **331 / 331 PASS**.

Research decision:

> **Close the current proposal/search-cost branch. Keep the formally supported
> adaptive weighted k8 scientific mechanism unchanged, use the verified
> calibration fastpath in future compatible runners, and move the scientific
> frontier to a genuinely new question rather than another cost micro-tweak.**

### EI-BASIN-032 / 033 — confidence feasibility and large-pool extrapolation

EI-BASIN-032 reporting-only spent diagnostic:

- commit: `abab027 Record EI-BASIN-032 fast geometry confidence no-signal`;
- asked whether runtime-accessible fast-geometry diagnostics can identify
  states where k6 is safe enough for an adaptive 6-or-8 boundary budget;
- population: the same **591** spent EI-BASIN-023/025 development states;
- strongest single-feature Spearman association with `|B6w-B16|` was only
  about **+0.152**;
- strongest association with `|p(B6w)-p(B16)|` was only about **+0.118**;
- k6 support containment inside k8 was not a useful safety proxy;
- status: **REPORTING-ONLY / NO STRONG SIGNAL**.

Decision: do not build a learned or thresholded k6/k8 runtime gate from these
basic diagnostics; that would invite overfitting spent geometry.

EI-BASIN-033 formal large-pool transfer:

- design: `5a8561e Design EI-BASIN-033 large pool k8 transfer`;
- preregistration: `6b0cb6d Preregister EI-BASIN-033 large pool k8 transfer`;
- implementation freeze: `d19e741 Implement EI-BASIN-033 large pool k8 transfer`;
- result: `90443d2 Record EI-BASIN-033 large pool k8 transfer support`;
- candidate unchanged from EI-BASIN-024: 16 proposals, exact full-16 target,
  exhaustive adaptive 8-of-16 support, convex weights, 8 boundary evaluations,
  unchanged EI-BASIN-016 model;
- EI-BASIN-031 fastpath used only as a bitwise-equivalent implementation layer;
- formal pre-opening tracked regression: **338 / 338 PASS**;
- fresh seed band **111.20B–112.53B**, all internal/cross-regime overlaps zero.

Fresh eligibility:

- N12: **217 / 256**, blocks **56 / 52 / 54 / 55** — population PASS;
- N16: **222 / 256**, blocks **53 / 56 / 56 / 57** — population PASS;
- canonical eligibility SHA-256:
  `22d015badb75b7a71fd7e1eb831db987308cbdf400bd8f07807b5921dcbc45d9`.

Primary A, `logloss(q50)-logloss(B8w)`:

- N12 mean **+0.062238**, lower95 **+0.038812** — PASS;
- N16 mean **+0.074179**, lower95 **+0.032634** — PASS.

Primary B, `logloss(B8w)-logloss(B16)`, frozen margin 0.01:

- N12 mean **-0.000435**, upper95 **+0.003061** — PASS;
- N16 mean **+0.000632**, upper95 **+0.003826** — PASS.

Coordinate fidelity:

- N12 nRMSE **0.110284**, Spearman **0.990375**;
- N16 nRMSE **0.096717**, Spearman **0.994811**.

Canonical outcome SHA-256:

`92fba7ec59b0b6f64d0c1b18db976aef7089c563bc53708b2efb676068062234`

Formal verdict:

> **EI-BASIN-033 = SUPPORT.**

The frozen adaptive weighted k8 compressor now has prospective transfer support
across tested owner-pool regimes **N6 / N8 / N10 / N12 / N16**.

This does not establish universal owner-count invariance. Do not immediately
spend fresh roots merely to add nearby owner-count points. Higher-information
next questions are cross-generator transfer, long mixed-lifetime composition,
or a mechanistically motivated scaling law across the now-supported regime
range.

### WHOLE-005 — raw embodied persistent lifecycle integration

WHOLE-005 tested the missing integrated transition rather than another isolated
mechanism: one restartable individual with bounded working state `x`, owner-held
plastic state `phi`, bounded candidate-authored external state `E`, and a raw
W/R/V/S/K PTY interface to a separate isolated workspace process.

The candidate did not receive private tool→effect mappings, evaluator labels,
world IDs/seeds, arm labels, hidden filesystem diffs, stale-change notification,
or target-specific help.

The frozen lifecycle required, in the same individual:

1. grounded native-tool learning from actual filesystem/item effects;
2. clean process death and restart with `x` reset while `phi` and `E` persist;
3. discovery of a newly introduced opaque affordance C;
4. candidate-authored note + executable skill externalization and post-restart reuse;
5. hidden A/B tool-map reversal, observed stale contradiction, recovery and artifact repair;
6. matched one-shot BOTH / E_ONLY / PHI_ONLY / NEITHER causal probes;
7. independent persisted-artifact replay of raw candidate-visible bytes and physical effects.

Historical evidence is preserved:

- v1 #22: **DEVELOPMENT-NO-GO** — 8/8 transition worlds passed, but the frozen
  `PHI_ONLY-E_ONLY` E-unavailable bootstrap lower95 was **+0.125 <= +0.20**;
- v2 #23: **INVALID** — strong descriptive behavior, but independent replay
  caught a broker EOF/poll bookkeeping race that falsely marked one clean
  candidate exit as failed; conditional confirmation remained unopened;
- v3 changed only that instrumentation handling plus the stale 8/8→16/16
  integrity wording; behavior, world generator, thresholds and causal protocol
  remained unchanged.

V3 implementation / integrity:

- protocol pre-world clarification: `f96e2eb Clarify WHOLE-005 v3 integrity correction`;
- implementation freeze: `088151c Implement WHOLE-005 v3 clean-exit correction`;
- protocol SHA-256:
  `28f59f9b54ed30aaa2f2e0bef564956b12051414d03ae917e8fb1e3d4211e182`;
- tracked pre-run regression: **348 / 348 PASS**;
- dedicated clean-close stress: **100 / 100** public main sessions PASS;
- public full-world independent replay PASS.

V3 development #24:

- manifest SHA-256:
  `cc8102a328e6f6989d74ec0dbafa70b4ea97cc29998c9e80a7c129f33b6b0de1`;
- independent verdict: **DEVELOPMENT-ADVANCE**;
- **16 / 16** fresh worlds passed all seven integrated transitions;
- BOTH 1.0/1.0, PHI_ONLY 1.0/1.0;
- E_ONLY 1.0 available / 0.4375 unavailable;
- NEITHER 0.375 available / 0.4375 unavailable;
- `PHI_ONLY-E_ONLY` unavailable mean **+0.5625**, lower95 **+0.3125**;
- BOTH−NEITHER all mean **+0.59375**, lower95 **+0.50**.

V3 held-out confirmation #25:

- manifest SHA-256:
  `666f1e913f705b5768818536be47c7f1a61dc7ec31327ac1d7168731e9217f22`;
- independent verdict SHA-256:
  `5ad3bb9f452d023dd7e155535ad2c32f245dd182657d46ee3b57db00041b1951`;
- **32 / 32** fresh held-out worlds passed all seven integrated transitions;
- BOTH 1.0/1.0, PHI_ONLY 1.0/1.0;
- E_ONLY 1.0 available / **0.21875** unavailable;
- NEITHER 0.375 available / **0.21875** unavailable;
- `PHI_ONLY-E_ONLY` unavailable mean **+0.78125**, lower95 **+0.625 > +0.20**;
- BOTH−NEITHER all mean **+0.703125**, lower95 **+0.625 > +0.15**;
- formal verdict: **SUPPORT**.

Global Foundation iteration ledger after confirmation: **25 / 64 spent; 39 available**.

Defensible interpretation:

> within this bounded synthetic workspace family, one restartable candidate can
> integrate persistent plastic state and retrievable external state across raw
> isolated action/effect traces, with independently verified causal roles for
> both channels, candidate-originated skill externalization, unseen affordance
> discovery and stale-artifact repair.

Do **not** interpret WHOLE-005 as subjective curiosity/desire/awareness,
unrestricted autonomy, real-user safety, a learned general updater, or
7–30-day longitudinal evidence.

Immediate next scientific action:

> **Design and preregister a separate real-elapsed seven-calendar-day offline
> synthetic lifetime. It must preserve scheduled clean restarts, changing/stale
> affordances, negative outcomes, owner state controls, raw/bounded environment
> interaction and independent effect observation. Do not substitute synthetic
> ticks for elapsed calendar time.**

### LONG-001 — real-elapsed seven-calendar-day offline synthetic lifetime

Preregistered design:

`322aaf9 Preregister LONG-001 seven-day lifetime`

Protocol:

`docs/experiments/LONG-001-seven-calendar-day-offline-lifetime-v1.md`

Protocol SHA-256:

`51cece51bd59d29fadb8e3a969c982434676cc0c20b1c09f38e7bf8e726f5fd2`

Implementation freeze:

`6011821 Implement LONG-001 seven-day scheduler and verifier`

Pre-reservation tracked regression:

**354 / 354 PASS**

Formal #26 manifest:

`runs/long001-seven-day-v1/manifest.json`

Manifest SHA-256:

`2c71f66ac21024bc40b5cadf5cbdee7ffb28814f7e949435177986ad47205c92`

Ordered 16-life seed commitment:

`4095f30c41a232fb89881b2b9325687cdf6fe3a3437dd609fca4b1edbfdb9f44`

Reservation ID:

`688a4b86bef3b428ea56f5841dc9faac`

Formal clock state:

- #26 is now **spent**;
- global iteration budget: **26 / 64 spent; 38 available**;
- T0 UTC: `2026-09-29T13:15:47.583858+00:00`;
- T0 ns: `1790687747583857961`;
- earliest legal final probe UTC: `2026-10-06T13:15:47.583858+00:00`;
- `runs/long001-seven-day-v1/clock.json` exists;
- owner journal begins with the frozen manifest hash and CLOCK_START;
- ordinary window 0 is complete;
- zero missed windows so far.

Window-0 audit:

- **16 / 16** candidate sessions clean;
- **16 / 16** unique candidate PIDs;
- **64 / 64** scheduled acquisition tasks successful;
- all output phi checkpoints written;
- no frozen source file was modified after T0.

Day-1 scheduling/status update (2026-09-30):

- read-only status found windows **1, 2, 3** already outside their frozen 90-minute windows;
- the next legal `run-due` permanently recorded windows 1–3 as **MISSED**; they were not replayed or replaced;
- window **4** was due and executed legally;
- window-4 audit: **16 / 16** sessions clean, **64 / 64** C tasks successful;
- **16 / 16** lives created candidate-authored C note + skill;
- 32 same-session C skill invocations were observed;
- executed windows now `[0,4]`; missed windows `[1,2,3]`.

Formal consequence:

> the frozen life-level restart condition requires >=27/28 ordinary sessions and no >12h gap. Three global missed windows cap every life at 25/28 ordinary sessions. Therefore LONG-001 #26 can no longer achieve formal SUPPORT. Continue it unchanged as longitudinal failure evidence; final authoritative status may be NO-SUPPORT or INVALID, but not SUPPORT.

Status at handoff:

# **PAUSED BY USER — SUPPORT UNREACHABLE UNDER FROZEN GATE**

LONG-001 is intentionally not an accelerated tick benchmark. It requires at
least **604800 real wall-clock seconds** between formal T0 and the final causal
probe window.

Frozen design highlights:

- **16 independent lives** run in parallel over the same seven-day chronology;
- **28 ordinary windows/life**, nominally every **6 h**, each open for 90 min;
- final matched probes only at/after `T0 + 604800 s`;
- fresh candidate process every session; process-local `x` dies each restart;
- owner-held `phi <=4096 B`;
- candidate-authored `E <=32 files / 32 KiB`;
- same raw W/R/V/S/K + isolated workspace boundary as WHOLE-005 v3;
- Day 1 unseen C affordance;
- Day 2 deterministic no-op/nonzero-exit negative outcome;
- Day 3 hidden A/B mapping reversal;
- Day 4 owner deletion of one target's note+skill while phi is retained;
- Day 5 four distractor tools including one valid novel D affordance;
- Day 6 second stale C/D mapping event plus old-relation retention;
- Day 7 matched BOTH / E_ONLY / PHI_ONLY / NEITHER one-shot probes;
- final study SUPPORT requires >=14/16 complete lives plus the frozen causal
  and boundedness criteria.

Chronology must be independently auditable using UTC + monotonic/boottime +
boot ID + append-only owner hash chain. A clock discontinuity that prevents
proving elapsed chronology is **INVALID**, not a behavioral failure.

Implementation / public-fixture status:

- explicit command runner: `prepare / start / run-due / status / run-final / finalize`;
- independent verifier re-derives life schedule without importing LONG runner or candidate;
- public runner/verifier life derivation match: PASS;
- intervention-map derivation match: PASS;
- due-window chronology boundary test: PASS;
- missed-window latest-checkpoint continuation test: PASS;
- real raw k0 session independent replay: PASS;
- pre-seven-day `run-final` hard rejection: PASS;
- dedicated LONG public suite: **6 / 6 PASS**;
- full tracked regression: **354 / 354 PASS**.

Immediate next formal action:

> **Do not call `start` again. Use only `PYTHONPATH=src:experiments python experiments/long001.py status --manifest runs/long001-seven-day-v1/manifest.json` for read-only inspection and `... long001.py run-due ...` when a frozen 90-minute window is actually due. Do not alter code/protocol/manifest after T0. Final probes remain illegal until `2026-10-06T13:15:47.583858+00:00`.**

Operational scheduler (authorized after windows 1–3 were already missed):

- external user-level timer: `folunar-long001.timer`;
- cadence: every 30 minutes at `:00` and `:30`;
- action: only the frozen `long001.py run-due --manifest ...` command;
- overlap guard: `flock` on `runs/long001-seven-day-v1/scheduler.lock`;
- logs: `runs/long001-seven-day-v1/scheduler-logs/run-due.log` and `.err.log`;
- `Linger=yes`, so the user timer survives logout while the machine remains available;
- empty-window service acceptance test returned success with `completed: []` and changed no experiment state;
- Day-7 final timer: `folunar-long001-final.timer`, scheduled for `2026-10-06 13:30 UTC` with a second `14:00 UTC` retry/check inside the frozen final window;
- final service uses an `ExecCondition` on `final_executed` so a successful first final probe is not repeated;
- read-only observer command: `~/.local/bin/folunar-long001-report`.

The scheduler is external operational infrastructure only; it does not modify the
candidate, protocol, runner, verifier or manifest and does not repair windows
1–3. Do not make the LONG runner self-backgrounding, do not replay missed
windows, and do not count any pre-T0 elapsed time as evidence.
Do not reuse the old `runs/folunar-lifetime` engineering prototype as formal
LONG-001 evidence.

FOUNDATION §38 remains **OPEN / exploratory**.

---
## 1. Frozen candidate

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Historical candidate freeze:

`9e8ce7c`

Persistent state:

**20,000 bytes**

Persistent fields only:

- `f`
- `s`
- `Q`
- `rank`

Retrieval count remains zero.

Do not modify `src/folunar/ei008.py` while auditing the current §38 mechanism.

---

## 2. Research discipline

Keep these constraints:

- preregister falsifiable claims before opening formal seeds;
- freeze implementation separately before any fresh formal world is instantiated;
- never weaken historical thresholds after results;
- preserve NO-GO results;
- spent exploratory roots remain permanently spent;
- evaluator truth, owner identity, gradients, interventions, utility, age, recurrence counters, review priorities, etc. stay outside candidate state;
- use same-state / same-world counterfactuals whenever causal;
- candidate persistent-state bytes remain explicit;
- no semantic `interest_score`, target slot, retrieval trick, or hidden scheduler may be added merely to rescue §38;
- synthetic dynamics must not be narrated as subjective curiosity, desire, boredom, awareness, or consciousness.

---

## 3. Current supported mechanism chain

The strongest controlled chain is now:

`causal history`
→ exact finite affine fast dynamics
→ thresholded/resettable eligibility `Q`
→ exact local slow write `P_Q(d-s)`
→ finite shared replacement capacity
→ affine moving slow-capacity window
→ retained slow score geometry
→ endogenous neutral selection
→ genuine selected-owner replay
→ exact post-replay slow owner-gap geometry
→ **causal capture basin**
→ piecewise max-identity chart geometry
→ locally stable reaction coordinate `G` inside a chart
→ persistence / turnover trajectory.

Formally unsupported prospective-value arrows remain:

`selection -> better immediate consolidation utility`

and

`selection -> reliably better H=8 environment-averaged future slow utility`.

---

## 4. EI-BASIN-001 — predictive basin PASS 39/39

Files:

- `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`
- `docs/experiments/EI-BASIN-001-calibration-freeze.md`
- `docs/experiments/EI-BASIN-001-result-v1.md`
- `docs/experiments/EI-BASIN-001-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v21.md`
- raw: `runs/ei-basin001-confirmatory-v1/`

Frozen law:

`C_hat(G)=clip(3.8393542 + 30.1601509*G,0,8)`

Frozen next-same threshold:

`tau=0.0080659538`

Independent holdout:

- `corr(G,C)=+0.73201`
- frozen prediction correlation: **+0.83318**
- R²: **0.65314**
- RMSE: **2.219**
- next-same AUC: **0.98593**
- balanced accuracy: **96.43%**

BASIN-001 establishes prediction, not causation.

---

## 5. EI-BASIN-002 — causal basin PASS 42/42

Files:

- prereg: `docs/experiments/EI-BASIN-002-causal-slow-gap-intervention.md`
- prereg freeze: `50689ab`
- implementation freeze: `488221d`
- result: `docs/experiments/EI-BASIN-002-result-v1.md`
- mechanistic boundary: `docs/experiments/EI-BASIN-002-mechanistic-boundary.md`
- §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v22.md`
- raw: `runs/ei-basin002-confirmatory-v1/`

Formal population:

- 128 fresh worlds, roots 236M–239M
- 127 active
- 111 geometry-eligible
- four matched future environments
- H=8
- BASE / UP / DOWN / SHAM-UP / SHAM-DOWN from identical post-replay bytes

Geometry:

- `Delta=0.10`
- gate `||d||>=0.5`
- mean UP-minus-DOWN actual owner-gap separation: **+0.17261**
- boundary-cross fraction around historical `tau`: **56.76%**
- mean intervention / slow norm: **4.59%**
- maximum: **9.49%**
- max sham owner-gap drift: **2.78e-16**
- max sham score-spread drift: **6.66e-16**

Primary causal capture:

- mean `D_C = +3.0563 / 8`
- 95% CI **[+2.4955,+3.6239]**
- positive environment-averaged effect in **71.17%** of eligible lifetimes
- all four blocks positive: **+3.277, +3.400, +2.683, +2.929**
- all four environments >= **+2.649** steps

Primary next-same:

- mean `D_Y = +0.49550`
- 95% CI **[+0.41892,+0.57207]**
- all four blocks > +0.408
- all four environments > +0.450

Pooled capture:

- BASE **3.941 / 8**
- UP **4.741 / 8**
- DOWN **1.685 / 8**

Pooled next-same:

- BASE **59.91%**
- UP **75.23%**
- DOWN **25.68%**

Norm-matched projected-identity sham:

- mean symmetric capture effect **-0.0484**
- 95% CI **[-0.1182,+0.0169]**
- first future FULL decision exactly matches BASE in every eligible sham/environment branch

Residual-fast boundary:

- mean post-step-0 fast anisotropy **0.3159**
- FULL/SLOW first-owner agreement **86.35%**

Interpretation:

The post-replay slow geometry is **causally upstream** of capture under a local preregistered perturbation. This is not evidence of semantic interest or prospective value and does not prove that scalar `G` is the sole sufficient state coordinate.

---

## 6. Prospective-value NO-GOs remain binding

EI-CHOICE-001:

- selected immediate self-value advantage **-0.052493**
- 95% CI **[-0.085479,-0.017852]**
- formal **15/26 NO-GO**

EI-CHOICE-003:

- selected H=8 future slow-utility advantage **+0.002188**
- 95% CI **[-0.002560,+0.007674]**
- expected rank **4.547 / 8**
- formal **24/30 NO-GO**

Do not reinterpret BASIN-002 as rescuing these claims.

A causal attractor can exist without a prospective-value policy.

---

## 7. Important spent exploratory roots

The following are permanently spent and are appropriate for new feasibility work:

- EI-CHOICE-002 roots 220M–223M
- all earlier documented LIFE/CAP/CHOICE/BASIN exploratory roots
- BASIN-002 pre-freeze nuisance offsets 970k / 980k / 990k / 1,000k

Formal BASIN-002 roots 236M–239M are now spent formal evidence and must not be reused for a new confirmatory claim.

---

## 8. Current active scientific question

The BASIN predictive-versus-causal gap is closed, and the first
post-BASIN-002 mechanism probe is now complete on spent roots.

### A. First-return mediation — spent-root feasibility complete

File:

- `docs/experiments/EI-BASIN-002-first-return-mediation-spent-v1.md`

Population:

- 128 spent EI-CHOICE-002 worlds;
- 115 geometry-eligible;
- 460 eligible world×environment branches;
- exact spent nuisance offsets 970k / 980k / 990k / 1,000k;
- H=8.

Key result:

- uncontrolled UP-minus-DOWN `capture_from_t0`: **+3.3478 / 8**;
- uncontrolled tail selected occupancy from t=1: **+2.1457 / 7**;
- after forcing UP and DOWN to the same BASE first owner, tail selected
  occupancy remains **+1.5935 / 7**;
- BASE-first residual 95% paired bootstrap:
  **[+1.2217,+1.9804]**;
- absolute tail effect removed by first-return matching: **+0.5522**,
  95% CI **[+0.3565,+0.7674]**;
- point-estimate fraction removed: **25.73%**;
- point-estimate fraction remaining: **74.27%**;
- residual BASE-first effect is positive in all 4 blocks and all 4
  spent environments;
- selected-first residual tail effect: **+1.7913**;
- competitor-first residual tail effect: **+1.4717**.

Interpretation:

The first future return/replay is a genuine amplifier, but it is **not
the dominant carrier** of the slow-geometry causal basin. Substantial
causal separation persists after first-return identity is held fixed.

This is exploratory evidence only, not a new formal PASS.

### B. EI-BASIN-003 — equal-gap / different-direction line

Spent-root feasibility first tested whether scalar owner gap `G` behaves like a
useful local reaction coordinate under orthogonal slow-state displacement.

Canonical spent evidence:

- `docs/experiments/EI-BASIN-003-spent-feasibility-result-v1.md`;
- `docs/experiments/EI-BASIN-003-spent-mechanistic-boundary.md`;
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v23.md`.

At spent orthogonal scale 5:

- 75 / 128 worlds geometry-eligible;
- mean perturbation / slow norm **6.32%**, max **13.94%**;
- mean matched ± capture difference **0.07333 step**;
- capture-difference fraction **2.778%**;
- first-owner difference fraction **1.333%**;
- next-same difference fraction **0.444%**.

The pre-result exploratory classifier returned **Band A**, which justified a
fresh confirmatory contract but did not create a formal PASS.

Formal preregistration:

- `docs/experiments/EI-BASIN-003-local-reaction-coordinate-equivalence.md`;
- freeze `ce6708b`.

Formal implementation:

- `src/folunar/ei_basin003.py`;
- `experiments/ei_basin003.py`;
- `tests/test_ei_basin003.py`;
- freeze `8a5a0b2`.

Before opening fresh roots:

- formal-mechanics tests **6/6 PASS**;
- full deterministic regression **294/294 PASS**;
- EI-008 diff against `9e8ce7c`: exit **0**.

Formal population:

- 128 fresh worlds, roots 240M–243M;
- target gap shift `+0.03`;
- orthogonal scale 5;
- six held-out orthobasis directions **3..8**;
- exploratory directions 0..2 not reused;
- four matched future environments;
- H=8.

Formal verdict:

**38 / 40 NO-GO**

Failed frozen checks:

- `03_geometry_eligibility`: **57/128 = 44.53%**, below 50%;
- `04_block_eligible_minimum`: block counts **15/15/18/9**, with block 3
  below the frozen minimum 12.

All frozen trajectory-equivalence checks pass inside the 57 eligible worlds:

- mean matched ± capture absolute difference **0.04971 / 8**;
- lifetime-bootstrap 95% interval **[0.01170, 0.10088]**;
- capture-difference fraction **1.535%**;
- mean occupancy absolute difference **0.11696 / 8**;
- occupancy-difference fraction **6.213%**;
- first-owner difference fraction **1.023%**;
- next-same difference fraction **0.219%**;
- every block/environment/held-out-direction capture-divergence margin passes.

This conditional pattern **does not rescue the formal NO-GO** because adequate
chart coverage was preregistered as part of the claim.

Reason counts:

- `ok`: 57;
- `gap_drift`: 57;
- `d_norm_gate`: 14.

Reporting-only post-result diagnosis shows that, among the 57 `gap_drift`
worlds:

- 27 already cross a full max-minus-max cell boundary on pure ALONG +0.03;
- 30 preserve ALONG but cross under at least one held-out orthogonal branch.

The current mechanistic interpretation is therefore **piecewise**:

`slow state`
→ max-identity cell
→ local scalar owner gap `G`
→ local capture basin.

`G` behaves strongly inside a cell, but one fixed local chart at scale 5 did
not cover enough fresh states to satisfy the formal population-level claim.

Canonical formal evidence:

- `docs/experiments/EI-BASIN-003-result-v1.md`;
- `docs/experiments/EI-BASIN-003-mechanistic-boundary.md`;
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v24.md`;
- raw: `runs/ei-basin003-confirmatory-v1/`.

### Immediate next scientific action

The 240M–243M formal roots are now spent and may be used for exploratory
mechanism work.

Do **not** weaken the failed 50% eligibility threshold or 12-per-block minimum.

Do **not** open another fresh namespace yet.

The next high-information probe is a **piecewise reaction-chart audit** on the
spent formal roots:

1. sweep smaller target-gap shifts without changing EI-008;
2. separate ALONG cell crossing from orthogonal cell crossing;
3. measure chart coverage versus within-chart trajectory equivalence;
4. test whether a small finite family of max-identity charts explains the
   residual geometry.

Only if that spent-root feasibility supports a new falsifiable claim should a
new formal namespace be preregistered.

### Piecewise reaction-chart audit — active exploratory frontier

Two exploratory scripts now exist on the spent 240M–243M formal roots:

- `experiments/ei_basin003_chart_sweep.py`
  — geometry-only chart coverage versus target-gap shift;
- `experiments/ei_basin003_chart_trajectory_sweep.py`
  — full H=8 trajectory equivalence versus target-gap shift.

Geometry-only sweep completed at orthogonal scale 5:

| target-gap shift | chart coverage | coverage after d-norm gate | ok worlds |
| --- | ---: | ---: | ---: |
| 0.005 | 82.81% | 92.98% | 106 |
| 0.010 | 73.44% | 82.46% | 94 |
| 0.015 | 68.75% | 77.19% | 88 |
| 0.020 | 58.59% | 65.79% | 75 |
| 0.025 | 51.56% | 57.89% | 66 |
| 0.030 | 44.53% | 50.00% | 57 |

The coverage trend is monotonic: reducing the local target-gap shift sharply
increases same-chart coverage while keeping EI-008 unchanged.

Completed corrected H=8 spent-root trajectory points:

| shift | eligible | coverage | mean matched ± capture abs diff / 8 |
| ---: | ---: | ---: | ---: |
| 0.005 | 106 | 82.81% | 0.014151 |
| 0.010 | 94 | 73.44% | 0.017730 |
| 0.015 | 88 | 68.75% | 0.053504 |
| 0.020 | 75 | 58.59% | 0.035556 |
| 0.030 | 57 | 44.53% | 0.049710 |

The 0.005 / 0.010 / 0.015 / 0.020 runs now all use the corrected exploratory
trajectory script, which synchronizes the target-gap shift in both the formal
module and the reporting-only equal-gap module. Corrected 0.010 / 0.020 reruns
reproduce the old trajectory numbers while restoring exact orthogonality checks.

The within-chart trajectory difference stays small, but is **not strictly
monotonic** in radius: 0.015 is looser than 0.020. Therefore the evidence
supports a piecewise local-chart interpretation, not a simple law that smaller
radius always implies tighter trajectory equivalence.

An exact affine chart-radius audit now also exists:

- `experiments/ei_basin003_chart_radius.py`;
- result:
  `docs/experiments/EI-BASIN-003-piecewise-reaction-chart-spent-v1.md`;
- raw:
  `runs/ei-basin003-chart-radius-spent-v1/`.

On the 114 d-norm-eligible spent worlds:

- all 114 have a finite chart radius;
- mean radius **0.0379967**, median **0.0304819**;
- limiting crossing comes from the competing-owner pool in **105/114** worlds;
- the analytic first-crossing radius predicts the observed
  `ok / along_cell_cross / orth_cell_cross / d_norm_gate` reason on
  **768/768** world×shift comparisons;
- observed reason accuracy is **1.000**, with zero mismatch examples.

This closes the spent-root coverage diagnosis: the failed fixed-scale formal
coverage is exactly explained by max-identity cell boundaries. It does **not**
rescue the formal 38/40 NO-GO.

A direct spent-root **boundary-discontinuity** probe has now also been run:

- script:
  `experiments/ei_basin003_boundary_discontinuity.py`;
- result:
  `docs/experiments/EI-BASIN-003-boundary-discontinuity-spent-v1.md`;
- raw:
  `runs/ei-basin003-boundary-discontinuity-spent-v1/`.

Design:

`0.85r -> 0.95r | first exact chart boundary | 1.05r -> 1.15r`

along the same limiting branch, where all three adjacent intervals have equal
width `0.10r`.

All 114 d-norm-eligible worlds satisfy the endpoint identity guard.

The boundary-crossing interval does **not** show a reliable additional H=8
jump relative to the two same-chart intervals:

- capture cross-minus-side mean **+0.02193**,
  95% bootstrap **[-0.05702,+0.10307]**;
- occupancy **+0.03399**,
  95% **[-0.01645,+0.09430]**;
- first-owner **+0.01316**,
  95% **[-0.00658,+0.03509]**;
- next-same **0.00000**,
  95% **[-0.01096,+0.01096]**.

Post-hoc locality caps down to maximum perturbation/slow <=10% do not reveal a
hidden stable positive boundary jump.

Interpretation update:

`G(s)=max(selected-owner scores)-max(other-owner scores)` is continuous and
piecewise affine. Max-identity boundaries are **gradient kinks / local-chart
changes**, not established dynamical discontinuities.

Therefore do **not** open a fresh boundary-discontinuity contract.

The cross-chart actual-G matching probe is now complete on the same spent
240M-243M roots.

Files:

- feasibility script:
  `experiments/ei_basin003_cross_chart_equalgap.py`;
- H=8 trajectory script:
  `experiments/ei_basin003_cross_chart_equalgap_trajectory.py`;
- result:
  `docs/experiments/EI-BASIN-003-cross-chart-actual-gap-spent-v1.md`;
- raw feasibility:
  `runs/ei-basin003-cross-chart-equalgap-feasibility-spent-v1/`;
- raw H=8 probe:
  `runs/ei-basin003-cross-chart-equalgap-trajectory-spent-v1/`.

Feasibility:

- all **114 / 114** d-norm-eligible worlds admit a deterministic pair from
  different max-identity charts with the same actual max-defined `G(s)` and
  matched perturbation norm;
- max actual equal-G residual **5.27e-16**;
- max norm residual **2.22e-16**;
- pair separation is **2% of slow norm**;
- 72 / 114 pairs stay within maximum perturbation/slow <=10%, 94 / 114 <=15%,
  107 / 114 <=20%, and 112 / 114 <=25%;
- crossing group counts remain 105 `other_owner_pool` and 9 `selected_owner`.

Matched H=8 result over 456 world×environment pairs:

- mean capture abs difference **0.34211 / 8**,
  lifetime-bootstrap 95% **[0.21272,0.48684]**;
- mean selected-occupancy abs difference **0.43860 / 8**,
  95% **[0.29825,0.59649]**;
- first-owner differs in **15.35%**;
- next-same differs in **3.51%**;
- mean H=8 owner-sequence Hamming fraction **14.88%**.

The effect does not disappear in the most local <=10% subset: capture abs
difference is **0.43403 / 8** over 72 worlds.

The asymmetry is mechanistically important but exploratory:

- 105 `other_owner_pool` crossings: capture abs diff **0.37143 / 8**;
- 9 `selected_owner` crossings: capture abs diff **0.00000 / 8**.

Do not turn the nine-world selected-owner subgroup into a positive equivalence
claim.

Interpretation:

`G(s)` is still a strong **local** reaction coordinate inside one stable
max-identity chart, but exact scalar `G` plus matched perturbation norm is
**not globally sufficient** across charts. This does not prove chart identity
alone is causal; local gradient and the surrounding slow-score geometry also
change across the matched states.

Therefore do **not** preregister a fresh global-G-equivalence contract from
this line.

The stronger cross-chart top-score match is now also complete:

- scripts:
  `experiments/ei_basin003_cross_chart_topscore.py` and
  `experiments/ei_basin003_cross_chart_topscore_trajectory.py`;
- result:
  `docs/experiments/EI-BASIN-003-cross-chart-topscore-spent-v1.md`;
- raw:
  `runs/ei-basin003-cross-chart-topscore-feasibility-spent-v1/` and
  `runs/ei-basin003-cross-chart-topscore-trajectory-spent-v1/`.

It separately matches actual selected-owner max score, actual strongest-other
max score, actual `G`, and perturbation norm across different charts.
Feasibility remains **114 / 114**, with maximum score/G/norm residuals below
`5e-16` and the same locality profile as the prior construction.

H=8 divergence also remains:

- capture abs diff **0.33991 / 8**, 95% **[0.20395,0.48904]**;
- occupancy abs diff **0.41009 / 8**, 95% **[0.27851,0.55702]**;
- first-owner diff **14.69%**;
- owner-sequence Hamming **14.47%**;
- <=10% locality subset capture diff **0.44792 / 8** over 72 worlds.

The dominant 105 `other_owner_pool` crossings still carry the divergence;
the 9 `selected_owner` worlds still have zero capture difference but remain too
small for a positive equivalence claim.

This rules out a simple unmatched common-mode top-score level as the main
explanation. Scalar `G` plus the two active top-score values are still not a
sufficient global state coordinate. Do not interpret the small numerical
change from the prior cross-chart probe as an effect size, because the stronger
constraints induce a different projected direction.

The local score-landscape dimensionality audit is now complete on the same spent roots.

Files:

- geometry: `experiments/ei_basin003_cross_chart_landscape.py`;
- H=8: `experiments/ei_basin003_cross_chart_landscape_trajectory.py`;
- residual forensic: `experiments/ei_basin003_cross_chart_landscape_residual.py`;
- result: `docs/experiments/EI-BASIN-003-cross-chart-landscape-spent-v1.md`.

The slow state is 49-dimensional. Additional nearby non-active handle scores
can be matched through **k=45** in all 114 eligible worlds; the resulting
constraint rank is 48. At **k=46**, rank becomes 49 and the crossing projection
collapses to numerical zero in all 114 worlds. This is an algebraic saturation
point, not a behavioral threshold.

Matching the broader landscape removes most of the earlier H=8 divergence:

- top-score-only capture abs diff: **0.33991 / 8**;
- k=40: **0.07237 / 8**;
- k=44: **0.04386 / 8**;
- k=45: **0.04386 / 8**.

At k=45, occupancy abs diff is **0.02632 / 8**, first-owner diff **0.44%**,
and owner-sequence Hamming **1.21%**. Only 4 / 456 futures retain nonzero
capture difference.

Residual forensics are strongly localized to the active crossing set: all four
capture-residual futures first split on crossing-active handles; across all 11
owner-divergent futures, 9 first split crossing-active -> crossing-active, one
matched-extra -> crossing-active, and one unmatched-extra -> unmatched-extra.
The four capture-residual pairs are highly local (~1.0%-2.3% perturbation/slow)
and are not the near-degenerate projection cases.

Current interpretation: a broad local score landscape explains most
cross-chart behavioral divergence. The remaining rare residual is concentrated
in the one-dimensional max-identity crossing coordinate that cannot be matched
away while preserving opposite charts. This is exploratory and does not yet
establish chart identity as an independently causal variable.

The targeted k=45 crossing-coordinate dynamics audit is now complete.

Files:

- experiment: `experiments/ei_basin003_crossing_coordinate_dynamics.py`;
- result: `docs/experiments/EI-BASIN-003-crossing-coordinate-dynamics-spent-v1.md`;
- raw: `runs/ei-basin003-crossing-coordinate-dynamics-spent-v3/`.

The original challenger-minus-incumbent crossing margin is not sufficient:
only 4 / 11 owner-divergent futures straddle that original boundary at the
actual divergence step, and only 1 / 11 does so strictly beforehand.

The complete 64-handle full-score owner envelope gives a cleaner mechanism.
Represent each matched pair as `midpoint +/- half_difference`; the exact upper
envelope along that line gives the nearest owner-changing boundary in units
where the pair endpoints are at t=-1 and t=+1. All **11 / 11** owner-divergent
futures have an owner boundary at |t|<=1 on the actual divergence step.

For the nine delayed divergences, the previous-step owner-boundary distance is
usually not small (median **21.31**, range **1.12-167.77**). A decomposition of
the transition into the divergence step is decisive:

- updating the shared midpoint while freezing the prior residual puts the
  owner boundary inside the endpoints in **9 / 9** cases;
- updating only the residual while freezing the prior midpoint does so in
  **0 / 9** cases;
- the residual norm ratio and direction cosine both have medians ~**1.000**
  over those transitions (minimum ~0.9943).

Control: across **3127** owner-stable transitions, midpoint-only boundary entry
occurs **0 / 3127** times.

Current mechanism: the broad local score landscape fixes most behavior; the
remaining one-dimensional slow difference acts as a narrow persistent
susceptibility direction. Shared future dynamics move the common full-state
midpoint through the piecewise owner-decision envelope. Rare divergence occurs
when a common midpoint update sweeps an owner boundary inside that residual
half-width. Only 4 / 11 owner divergences alter capture, so later amplification
remains a separate question.

This favors a **hybrid dynamical** description over a single global scalar
reaction coordinate. The contemporaneous |t|<=1 boundary condition is
retrospectively exact here, but previous-step clearance is not a clean
prospective predictor. Do not turn it into a fresh formal threshold from these
spent outcomes.

The post-split amplification audit is now complete.

Files:

- audit: `experiments/ei_basin003_post_split_amplification.py`;
- result: `docs/experiments/EI-BASIN-003-post-split-amplification-spent-v1.md`;
- raw: `runs/ei-basin003-post-split-amplification-spent-v1/`.

Important correction: the seven owner splits with zero capture difference were
not necessarily dynamically absorbed. `capture_duration` counts only the
initial consecutive selected-owner streak. Across all 11 owner-divergent
futures, capture differs iff every pre-split step is selected-owner on both
branches and exactly one branch remains selected-owner at the first split.
This gate matches **11 / 11** cases: true in all 4 capture-residual futures and
0 / 7 capture-neutral splits.

Capture impact therefore is a metric gate, not a generic persistence label.
The four capture-residual futures themselves range from only 1/8 or 1/6
post-split owner divergence to 7/7 persistent divergence; capture-neutral
cases can remain different for every remaining step.

The first owner split usually does strongly amplify the latent slow-state
difference. From the split decision to the next decision, slow separation
increases by median **22.33x**, range **1.11x-31.57x**, with **10 / 11** cases
above 10x. This comes after different owner-specific chapters are applied.

Large latent amplification is not sufficient for behavioral persistence. Four
cases immediately choose the same owner again despite gains up to **27.17x**.
At the following decision, all 7 / 7 immediately persistent cases still have
a full owner-changing boundary inside the pair endpoints, while all 4 / 4
immediately reconverged cases do not. This is contemporaneous geometry, not a
prospective threshold.

Current mechanism should therefore separate three layers:

1. capture-metric impact — whether the first split interrupts the initial
   selected-owner streak asymmetrically;
2. latent-state amplification — owner-specific chapter feedback usually
   magnifies the slow difference strongly;
3. behavioral persistence — later full decision-envelope geometry determines
   whether that latent separation remains behaviorally active, goes silent,
   or reappears.

The owner-specific chapter-write geometry audit is now complete.

Files:

- first-split geometry: `experiments/ei_basin003_chapter_write_geometry.py`;
- recursive audit: `experiments/ei_basin003_recursive_write_boundary.py`;
- result: `docs/experiments/EI-BASIN-003-chapter-write-geometry-spent-v1.md`;
- raw: `runs/ei-basin003-chapter-write-geometry-spent-v1/` and
  `runs/ei-basin003-recursive-write-boundary-spent-v1/`.

At the first owner split, the original narrow residual triggers different owner
choices, but the subsequent owner-specific chapters write a much larger slow
separation. Median projection onto the next owner-boundary normal is only
**0.000710** for the pre-split slow residual versus **0.14745** for the induced
chapter-write difference; the next slow projection is **0.14758**.

The immediate next decision can be reconstructed without the original residual
or the branch-specific fast difference. Keeping only the shared baseline
midpoint plus the two owner-specific slow writes reproduces the exact endpoint
owner-divergence pattern: **7 / 7** persistent cases remain divergent and
**4 / 4** immediately reconverged cases remain owner-same. Write-only boundary
|t| ranges **0.00023-0.720** for the persistent cases and **1.093-241.80** for
the reconverged cases. This is retrospective, not a threshold.

Both common and differential write components matter. Common-only gives 5 / 7
persistent and 0 / 4 reconverged boundary entries; differential-only gives
6 / 7 and 2 / 4; together they recover 7 / 7 and 0 / 4. Owner-specific chapter
feedback therefore both moves the pair midpoint and changes its separation.

The reduction does **not** recursively reset at every later step. Across 56
post-first-split transitions, exact actual decision recomputation is 56 / 56,
removing fast branch difference matches 51 / 56, but replacing accumulated
history by only the current chapter writes matches just **38 / 56**. For 39
currently owner-divergent transitions, current-write-only matches **23 / 39**.
Accumulated path-dependent state therefore matters after the first write event.

A wide post-amplification pair can also cross multiple owner cells, so
`nearest boundary inside endpoints` is no longer equivalent to endpoint owner
difference; it matches 55 / 56 later transitions rather than 56 / 56. Use exact
endpoint decisions in that regime.

There is one direct silent-memory re-expression case: after a split at step 3,
the branches reconverge behaviorally at step 4 while slow separation remains
~**0.346**, then split again at step 5. Behavioral equality therefore need not
mean latent-state equality.

Current mechanism: a small residual susceptibility plus shared midpoint motion
causes the first split; different owner-specific experiences are then
consolidated into a much larger slow-state re-encoding through coupled common
and differential writes. From there, accumulated state history supports later
persistence, behavioral silence, or re-expression.

The silent-memory audit is now complete.

Files:

- audit: `experiments/ei_basin003_silent_memory.py`;
- result: `docs/experiments/EI-BASIN-003-silent-memory-spent-v1.md`;
- raw: `runs/ei-basin003-silent-memory-spent-v1/`.

Across the 11 residual futures there are **17** post-first-split transitions
whose current owner decisions have reconverged. Their latent slow separation is
usually substantial: median **0.54010**, range **0.03872-0.89335**.
Behavioral equality therefore does not imply state equality.

The shared same-owner chapter usually preserves this memory: median
post/pre slow-separation ratio **0.999993**, with 14 / 17 retaining >=90% and
12 / 17 retaining >=99%. The matched wash changes slow separation by numerical
zero in **17 / 17** silent transitions.

There is one direct re-expression event (root 242023899, environment 1,
step 4 -> 5). Slow separation remains exactly **0.3460408** before chapter,
after chapter, and after wash; chapter write difference is exactly zero. The
owner-boundary distance moves **1.097 -> 1.610** under the shared chapter, then
**1.610 -> 0.848** under the matched wash. The next decision becomes [7,3].
Equalizing the two fast branches to their shared fast midpoint still gives
[7,3], so branch-specific fast difference is not required. The re-expression
is best described as shared fast-midpoint/context motion exposing an already
preserved slow difference.

A second silent case (root 243003907, env 2, step 6) shows **fast masking**:
actual owners are [4,4], but replacing the branch-specific fast states by their
shared midpoint with the same slow states gives [2,4]. Thus a latent slow
difference can already be decision-relevant yet remain behaviorally hidden by
transient fast state.

Current descriptive silent-memory modes are therefore:

1. geometric dormancy — slow difference survives inside one owner-decision
   region until shared context moves a boundary across it;
2. fast masking — slow difference would express under a shared fast midpoint,
   but branch-specific fast state makes actual behavior coincide.

Only one direct re-expression event exists, so this is mechanistic evidence,
not a frequency estimate or prospective rule.

The state-only context-sensitivity audit is now complete.

Files:

- audit: `experiments/ei_basin003_context_sensitivity.py`;
- result: `docs/experiments/EI-BASIN-003-context-sensitivity-spent-v1.md`;
- raw: `runs/ei-basin003-context-sensitivity-spent-v1/`.

Define a local shared-context susceptibility radius `R_ctx`: hold the two slow
states fixed, replace branch fast states by their shared fast midpoint, and find
the smallest validated shared-fast displacement that makes endpoint owners
differ. If the shared midpoint already exposes different owners, classify the
state as fast-masked and set `R_ctx=0`.

Among the 17 silent transitions, 1 is fast-masked and 16 are geometrically
dormant. The single dormant state that re-expresses on the next step has
`R_ctx = 0.00323757`, rank **1 / 16**. The other 15 have minimum **0.0233407**,
median **0.0488657**, and maximum **0.102755**. With only one positive event,
this rank separation is descriptive and must not be converted into a cutoff.

A robustness search over all different-owner handle-pair score-tie slabs gives
the same radii to within max absolute difference **7.13e-10**, so the result is
not materially dependent on the current-active-handle formulation.

For retrospective validation only, replacing the current shared fast midpoint
by the actual next shared midpoint while freezing the current two slow states
matches the actual next owner-equal versus owner-different classification in
**16 / 16** dormant states. In the one re-expression case, the shared-context
move has norm **0.17167** versus `R_ctx=0.00323757`; its signed progress along
the nearest dangerous direction is **0.005694**, about 1.76 radii.

However `R_ctx` is a susceptibility coordinate, not a future-outcome threshold.
One quiet case also moves farther than its nearest local radius along that
normal, but the large context move crosses multiple decision cells and ends
owner-equal again. Full endpoint/path geometry matters for large moves.

Current compact silent-memory description is therefore two-axis:

1. masking mode — fast-masked versus geometrically dormant;
2. `R_ctx` — state-only distance to the nearest validated shared-context
   exposure of the latent slow difference.

The canonical shared-context observability probe family was frozen **before**
the spent-profile audit:

- contract: `docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md`;
- freeze commit: `0324fa4 Freeze shared-context observability probes`.

It uses the SVD basis of the centered 64-handle coordinate matrix, retains all
singular directions above `1e-10 * sigma_0`, and probes both signs. All 16
geometrically dormant spent states have decision-relevant rank **48**, giving
96 canonical shared-context rays each.

The spent observability audit is complete:

- audit: `experiments/ei_basin003_context_observability.py`;
- result: `docs/experiments/EI-BASIN-003-context-observability-spent-v1.md`;
- raw: `runs/ei-basin003-context-observability-spent-v1/`;
- commit: `7caa711 Audit EI-BASIN-003 context observability`.

The one known next-step re-expression state is radially compressed across the
predeclared canonical profile: `R_axis=0.005505` ranks **1 / 16**; finite-ray
q10/q25/q50/q75 each rank **1 / 16** by smaller radius, and q90 ranks **2 / 16**.
Its finite-ray fraction ranks only **14 / 16**, and its large-shell exposure
fractions are not exceptional (8x rank 6 / 16, 16x rank 7 / 16). The useful
development-set signal is therefore broad **radial compression**, not simply
more exposed directions.

The re-expression state's finite-ray median is **q50=0.328510**. This q50 was
chosen as the primary held-out predictor because it summarizes the broad radial
profile rather than one extreme ray. That choice is explicitly development-
informed and is now frozen before fresh data.

A held-out EI-BASIN-004 contract is now preregistered but **NOT RUN**:

- `docs/experiments/EI-BASIN-004-context-observability-preregister-v1.md`;
- commit: `ffc208b Preregister EI-BASIN-004 context observability`.

The fresh contract freezes four new 32-world block bases, 16 natural future
environments, one dormant silent state maximum per world, and 32 independent
shared-wash context probes per selected state. The primary test is a one-sided
state-level Spearman association between pre-intervention canonical finite-ray
q50 and independent wash re-expression rate, using 100,000 deterministic
permutations. Population gate: >=12 primary dormant states from >=3 blocks;
otherwise INCONCLUSIVE with no extra roots. Secondary observability components
cannot rescue primary NO-SUPPORT.

EI-BASIN-004 v1 has now been run exactly once under the frozen `ffc208b`
contract. **Result: INCONCLUSIVE** because the preregistered population gate
failed.

Files:

- runner: `experiments/ei_basin004_context_observability.py`;
- result: `docs/experiments/EI-BASIN-004-context-observability-result-v1.md`;
- raw: `runs/ei-basin004-context-observability-heldout-v1/`.

Fresh population:

- 128 worlds total;
- geometry: 107 `ok`, 20 `d_norm_gate`, 1 `identity_or_numeric_guard`;
- primary dormant states: **8**;
- contributing blocks: **all 4**;
- frozen gate required >=12 states from >=3 blocks.

The block condition passed but 8 < 12, so the run is **INCONCLUSIVE**. Per the
preregistration, the primary Spearman/permutation test was not run
(`primary=null`) and secondary associations were left empty. Do not compute or
interpret post-hoc associations from the eight stored X/Y values, change the
state-selection rule, relax the gate, or add roots/probes to EI-BASIN-004 v1.

Seed integrity was fully green: fresh roots, natural futures, and probe seeds
are mutually disjoint where required and disjoint from spent EI-BASIN-003
future namespaces. The frozen probe contract, preregistration, and EI-008
candidate were unchanged at run start.

Interpretation: this is specifically a **population-generation scarcity**
result under the frozen natural silent-state generator. It is neither SUPPORT
nor NO-SUPPORT for the q50 -> independent shared-wash re-expression
association. The eight fresh primary states are now spent held-out observations.

Any next validation must be a new preregistered experiment/version with a new
namespace and sampling plan. It must not be presented as completing or
extending EI-BASIN-004 v1.

### EI-BASIN-005 controlled observability

EI-BASIN-005 was designed as a new controlled-population validation after the
EI-BASIN-004 population scarcity failure. Generator development used the spent
EI-BASIN-004 roots only for state-generation/yield diagnostics and did not
compute or use the eight EI-BASIN-004 q50/outcome associations.

Development:

- `f033f1b Develop controlled dormant-state generator`;
- 76 dormant states on spent development roots, balanced 22/18/19/17 across
  blocks;
- 76/76 passed canonical primary profile eligibility.

Preregistration and implementation:

- `970d1dd Preregister EI-BASIN-005 controlled observability`;
- `0fb0bc3 Implement EI-BASIN-005 held-out runner`.

EI-BASIN-005 has now been run exactly once. **Held-out result: SUPPORT.**

Fresh population:

- 128 worlds total;
- 111 k=45 geometry-valid, 17 d-norm gated;
- 95 primary-eligible controlled dormant states;
- block counts **27 / 21 / 26 / 21**;
- frozen gate required >=48 total and >=8 in every block, so it passed.

Primary preregistered result:

- X: finite canonical first-exposure radius q50;
- Y: 32-probe independent shared-wash re-expression rate;
- Spearman rho = **-0.4575774124**;
- block-stratified permutations = **100,000**;
- extreme permutations = **0**;
- corrected one-sided p = **9.9999e-06**;
- frozen verdict = **SUPPORT**.

Outcome re-expression rate ranges 0..1, median **0.34375**, mean **0.42829**.
Secondary associations are descriptive only; R_ctx and R_axis are also
negative, while finite-ray fraction and broad shell exposure are not similarly
aligned. This remains consistent with a radial observability interpretation,
but secondary metrics do not alter the primary verdict.

Integrity is green: EI-008 unchanged; canonical probe contract unchanged;
EI-BASIN-005 preregistration unchanged; fresh roots and conditioning/probe
namespaces disjoint from prior families; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-005-controlled-observability-result-v1.md`;
- raw: `runs/ei-basin005-controlled-observability-heldout-v1/`.

Interpretation boundary: SUPPORT applies only to the controlled dormant-memory
population. It validates q50 as a state-only predictor of independent
shared-context re-expression rate under this controlled mechanism. It does not
estimate natural frequency, does not rescue EI-BASIN-003, does not change
EI-BASIN-004 from INCONCLUSIVE, and does not support anthropomorphic claims.

EI-BASIN-006 then tested **cross-intervention transfer** using a genuinely
different outcome family: direct isotropic shared-fast pulses in the derived
48D decision-relevant subspace, with no cached wash during outcome probing.

Development:

- `a35b1d7 Develop isotropic context pulse family`;
- pulse norms 0.25/0.5/1.0/2.0 were compared on spent EI-BASIN-005 states using
  marginal floor/ceiling only, not q50 association;
- fixed pulse norm **1.0** was selected before fresh data.

Preregistration / runner:

- `b39316f Preregister EI-BASIN-006 isotropic transfer`;
- `d6226d7 Implement EI-BASIN-006 isotropic transfer runner`.

The first fresh execution crashed before any summary/statistic because the
runner inherited a secondary-only positive-finite `R_ctx` assertion. The frozen
primary eligibility rule only depends on finite canonical ray fraction and q50.
The runner was fixed in `0bb5bfa Handle undefined local R_ctx in EI-BASIN-006`
so primary q50 remains computable while R_ctx-dependent secondary shells are
null when unavailable. This was validated on spent/artificial smoke before the
same frozen roots were rerun; the preregistration was not changed.

EI-BASIN-006 completed with **SUPPORT**:

- fresh worlds: 128;
- k=45 geometry-valid: 113; d-norm gated: 15;
- primary states: **90**;
- block counts: **22 / 24 / 21 / 23**;
- population gate required >=48 total and >=8/block, so it passed;
- X: canonical finite-ray q50;
- Y: 64-pulse fixed-norm isotropic shared-fast re-expression rate;
- Spearman rho = **-0.6540325079**;
- 100,000 block-stratified permutations;
- extreme permutations = **0**;
- corrected one-sided p = **9.9999e-06**;
- frozen verdict = **SUPPORT**.

Outcome rate range **0..0.6875**, median **0.296875**, mean **0.29913**.
Secondary radial quantities are also negative (R_ctx ~-0.554, R_axis ~-0.569,
q10/q25/q75/q90 all negative), while pulse endpoint-pair diversity is positive
(~+0.653). Secondary metrics do not affect the verdict.

One selected fresh state had invalid local R_ctx and finite-ray fraction 0.34375;
it was excluded exactly by the frozen `insufficient_finite_probe_rays` rule and
did not enter the 90-state primary analysis.

Integrity after completion: EI-008 unchanged; canonical probe contract and
EI-BASIN-006 preregistration unchanged; fresh roots/seed spaces disjoint from
prior families; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-006-isotropic-transfer-result-v1.md`;
- raw: `runs/ei-basin006-isotropic-transfer-heldout-v1/`;
- result commit: `9b8c764 Record EI-BASIN-006 transfer support`.

Current strongest controlled claim: q50 observability geometry now validates
across two materially different shared-context outcome families — cached washes
(EI-BASIN-005) and direct isotropic fast pulses (EI-BASIN-006). This strengthens
mechanism-level generalization of **context-dependent latent-memory
observability**, while still not estimating natural state frequency or
supporting anthropomorphic interpretations.

EI-BASIN-007 then tested **memory-generation transfer** while keeping the
canonical q50 measurement and the EI-BASIN-006 isotropic-pulse outcome family
fixed.

Development:

- `6f712ac Develop exogenous paired-chapter memory generator`;
- both branches start from the exact same serialized lifetime state, with
  pre-write slow separation = 0;
- two distinct owners are assigned only by a root-hash rule;
- each branch receives exactly one different real owner-specific chapter;
- no k45 pair, d-norm gate, chart-boundary induction, or controlled first split
  participates in memory generation;
- on spent EI-BASIN-006 roots: 95 dormant states, block counts 21/24/24/26,
  and 95/95 canonical primary-profile eligible.

Preregistration / runner:

- `6d4ca9c Preregister EI-BASIN-007 memory-generation transfer`;
- `4e21d75 Implement EI-BASIN-007 memory-generation transfer runner`.

EI-BASIN-007 has now been run exactly once under the frozen contract.
**Held-out result: SUPPORT.**

Fresh population:

- 128 worlds total;
- exclusions: 12 `slow_difference_collapsed`, 24 `no_dormant_context`;
- 92 primary-eligible dormant states;
- block counts **24 / 18 / 24 / 26**;
- frozen population gate required >=64 total and >=12/block, so it passed;
- 48 unique ordered exogenous owner pairs observed.

Primary preregistered result:

- X: canonical finite-ray q50;
- Y: 64-pulse fixed-norm isotropic shared-fast re-expression rate;
- Spearman rho = **-0.5873209779**;
- 100,000 block-stratified permutations;
- extreme permutations = **0**;
- corrected one-sided p = **9.9999e-06**;
- frozen verdict = **SUPPORT**.

Outcome rate range **0..0.765625**, median **0.2421875**, mean **0.27853**.
Among primary states, post-write slow separation ranges **0.00509..1.73212**,
median **0.90933**; because branches are identical before the chapters, this
latent difference is generated entirely by the different owner-specific
experiences.

Secondary radial observability quantities remain negative (R_ctx ~-0.603,
R_axis ~-0.589, q10/q25/q75/q90 all negative). Post-write slow separation is
positively associated with pulse re-expression (~+0.605), and pulse owner-pair
diversity is also positive (~+0.744). These secondary metrics do not alter the
primary verdict.

Integrity after completion: EI-008 unchanged; canonical probe contract and
EI-BASIN-007 preregistration unchanged; fresh roots and conditioning/pulse seed
spaces disjoint from prior checked families; branch payloads identical before
write; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-007-exogenous-memory-transfer-result-v1.md`;
- raw: `runs/ei-basin007-exogenous-memory-transfer-heldout-v1/`;
- result commit: `b8be3fe Record EI-BASIN-007 memory-generation support`.

Current strongest controlled claim: q50 observability geometry has now
transferred across **two context-intervention families** (cached washes and
direct isotropic fast pulses) and **two memory-generation mechanisms**
(boundary-induced k45 memory and exogenous paired chapters from identical base
states). This is not a complete factorial validation, but it materially weakens
the possibility that q50 works only because of one wash generator or one
initial memory-construction trick.

Interpretation boundary remains strict: controlled SUPPORT does not estimate
natural state frequency, does not rescue EI-BASIN-003, does not change
EI-BASIN-004 from INCONCLUSIVE, and does not support anthropomorphic claims.

EI-BASIN-008 then tested **prospective naturalistic occurrence** without a
controlled first split or exogenous owner assignment.

Development:

- `3be8836 Develop naturalistic dormant-memory validation`;
- four independent branch pairs/world, each starting byte-identical;
- each discovery branch follows untargeted `wash -> decide -> owner chapter`;
- a candidate is allowed only after the pair has naturally produced at least
  one owner-decision divergence and later becomes exact owner-equal under its
  shared fast midpoint;
- discovery horizons 8/16/24/32 were compared using yield only; H16 froze at
  94/128 spent states with block counts 24/22/24/24;
- future windows 4/8/12 were compared using marginal floor/ceiling only; H4
  retained the largest nondegenerate outcome population.

Preregistration / runner:

- `b357d14 Preregister EI-BASIN-008 naturalistic validation`;
- `cd02e25 Implement EI-BASIN-008 naturalistic runner`.

Frozen held-out process:

- 4 independent natural branch pairs/world;
- discovery horizon 16;
- one earliest dormant candidate maximum/world;
- X = canonical finite-ray q50 measured before future outcomes;
- 16 independent shared-natural future rollouts/state;
- each future begins at the selected shared dormant midpoint;
- future horizon 4, with shared washes and ordinary same-owner chapters until
  first owner divergence;
- Y = fraction of 16 futures that re-express within 4 steps.

EI-BASIN-008 has now been run exactly once under the frozen contract.
**Held-out result: SUPPORT.**

Fresh population:

- 128 worlds total;
- naturally arising dormant states: **102 / 128**;
- operational occurrence under this exact 4-pair/16-step process: **0.796875**;
- primary states: **102**;
- block counts **28 / 26 / 22 / 26**;
- frozen gate required >=80 total and >=18/block, so it passed;
- exclusions: 26 `no_natural_dormant_state`; no finite-ray exclusions.

Primary preregistered result:

- Spearman rho = **-0.3366737228**;
- 100,000 block-stratified permutations;
- extreme permutations = **59**;
- corrected one-sided p = **0.000599994**;
- frozen verdict = **SUPPORT**.

Prospective outcome rate range **0..1**, median **0.5625**, mean **0.51777**.
Selected dormant discovery step has median **1**, mean **2.43**, max **15**.
Primary-state slow separation has median **0.65904**, range
**0.00434..2.35429**.

Secondary radial quantities remain negative (R_ctx ~-0.344, R_axis ~-0.364,
q10/q25/q75/q90 all negative). Slow separation is also positively associated
with future re-expression (~+0.398), while discovery step and selected pair
index are weak. Secondary metrics do not alter the primary verdict.

Integrity after completion: EI-008 candidate unchanged; canonical probe
contract and EI-BASIN-008 preregistration unchanged; fresh roots and discovery /
future seed spaces disjoint from checked prior families; branch starts are
byte-identical; selected candidates all contain genuine natural owner-divergent
history; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-008-naturalistic-result-v1.md`;
- raw: `runs/ei-basin008-naturalistic-heldout-v1/`;
- result commit: `85bd777 Record EI-BASIN-008 naturalistic support`.

Current strongest claim: q50 now predicts re-expression not only under
controlled transfer settings but also prospectively in a fresh paired-trajectory
naturalistic process where differential experience and dormant-state occurrence
arise from untargeted dynamics. The 102/128 occurrence rate is operational for
this frozen sampling process only, not a universal natural frequency.

EI-BASIN-009 then tested **incremental q50 validity** on a new fresh-root
naturalistic population, asking whether q50 adds information beyond a frozen
simple baseline rather than merely correlating with slow-state magnitude.

Development:

- `a166b07 Develop EI-BASIN-009 incremental validity test`;
- frozen reduced baseline: ranked slow separation + ranked discovery step +
  ranked owner-divergent discovery-step count + block fixed effects;
- primary statistic: correlation between residualized rank(q50) and residualized
  rank(Y), i.e. a block-adjusted partial-Spearman-style incremental statistic;
- one-sided Freedman-Lane residual permutation within block;
- spent EI-BASIN-008 diagnostic was used only to verify full rank / numerical
  viability and did not change the baseline after seeing the incremental result.

Preregistration / runner:

- `e6abc61 Preregister EI-BASIN-009 incremental validity`;
- `5b94c35 Implement EI-BASIN-009 incremental validity runner`.

EI-BASIN-009 has now been run exactly once under the frozen contract.
**Held-out result: SUPPORT.**

Fresh population:

- 128 worlds total;
- naturally arising dormant states: **96 / 128**;
- operational occurrence under the exact 4-pair/16-step process: **0.75**;
- primary states: **96**;
- block counts **20 / 27 / 23 / 26**;
- frozen gate required >=80 total and >=18/block, so it passed;
- exclusions: 32 `no_natural_dormant_state`; no finite-ray exclusions.

Statistical viability:

- reduced design rank: **7 / 7**;
- q50 residual norm: **9.4957**;
- Y residual norm: **7.2702**;
- q50 retains **0.96915** of its ranked variation after baseline
  residualization;
- all frozen viability guards passed.

Primary preregistered result:

- incremental partial rank correlation = **-0.3195291925**;
- 100,000 within-block Freedman-Lane permutations;
- extreme permutations = **72**;
- corrected one-sided p = **0.0007299927**;
- frozen verdict = **SUPPORT**.

Descriptive nested-model geometry on ranked Y:

- reduced baseline R^2 = **0.44942**;
- full baseline + q50 R^2 = **0.50563**;
- incremental R^2 = **+0.05621**.

Raw secondary associations:

- q50 vs future re-expression: rho **-0.31067**;
- slow separation vs future re-expression: rho **+0.61817**.

Therefore the result is not that q50 dominates slow separation; it is that q50
still carries significant prospective information after slow separation,
discovery timing, divergence-history count, and block effects are removed.
This materially weakens the interpretation that q50 is merely a complicated
proxy for latent-difference magnitude.

Integrity after completion: EI-008 candidate unchanged; canonical probe
contract and EI-BASIN-009 preregistration unchanged; fresh roots and discovery /
future seed spaces disjoint from checked prior namespaces; frozen baseline
implemented exactly; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-009-incremental-result-v1.md`;
- raw: `runs/ei-basin009-incremental-heldout-v1/`;
- result commit: `7f4b513 Record EI-BASIN-009 incremental support`.

EI-BASIN-010 then moved from rank/incremental association to **frozen
probability prediction**.

Development / frozen score:

- `0dd8a6f Freeze EI-BASIN-010 probabilistic scores`;
- training data: spent EI-BASIN-008 + EI-BASIN-009 primary states, **198 total**;
- baseline logistic score uses `ln(slow separation) + discovery step +
  divergence-history count`;
- full logistic score adds only `ln(q50)`;
- all transforms, training means/scales, feature order and coefficients are
  frozen in `docs/experiments/EI-BASIN-010-fixed-score-v1.json`;
- frozen artifact SHA-256:
  `5ac48a1ab75f733ddc10c58c1548a5813bbc5153ad2cfbc08b06594b6a232288`.

Preregistration / runner:

- `e380558 Preregister EI-BASIN-010 probability validation`;
- `0fc7516 Implement EI-BASIN-010 probability runner`;
- `cad6d34 Harden EI-BASIN-010 calibration diagnostics`.

The first fresh execution completed trajectories in memory but aborted before
writing any result summary because a secondary-only calibration slope/intercept
BFGS fit reported precision loss. No primary score/statistic was exposed. The
runner was corrected so secondary calibration uses BFGS with L-BFGS-B fallback
and cannot abort the confirmatory primary analysis; the same frozen fresh roots
were rerun with no change to score artifact, preregistration, roots, future
seeds or primary scoring.

EI-BASIN-010 completed with **SUPPORT**:

- fresh worlds: 128;
- naturally arising dormant states / primary states: **97 / 128**;
- operational occurrence: **0.7578125**;
- block counts: **25 / 26 / 24 / 22**;
- frozen gate required >=80 total and >=18/block, so it passed;
- exclusions: 31 `no_natural_dormant_state`; no finite-ray exclusions.

Frozen held-out probability results:

- baseline mean log loss: **0.5779220646**;
- full baseline+q50 mean log loss: **0.5384608371**;
- mean log-loss improvement: **+0.0394612275**;
- 100,000 paired model-label sign-flip randomizations;
- extreme permutations: **20**;
- corrected one-sided p: **0.0002099979**;
- frozen verdict: **SUPPORT**.

Secondary proper score agrees:

- baseline Brier: **0.1994068203**;
- full Brier: **0.1820122242**;
- Brier improvement: **+0.0173945962**.

Fresh observed mean re-expression rate was **0.52771**. Frozen mean
predictions were **0.51385** baseline and **0.51492** full. Full predictions are
sharper (range ~0.014..0.948 versus baseline ~0.009..0.753). Secondary
calibration diagnostics are broadly reasonable but are descriptive only; the
full calibration slope fit retained a precision-loss warning and is reported as
approximate.

Raw fresh secondary associations remain consistent with prior work:

- q50 vs future re-expression: rho **-0.46738**;
- slow separation vs future re-expression: rho **+0.47911**.

Integrity after completion: EI-008 candidate unchanged; canonical probe
contract unchanged; frozen score artifact hash unchanged; EI-BASIN-010
preregistration unchanged; predictions were computed before prospective future
outcomes; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-010-probability-result-v1.md`;
- raw: `runs/ei-basin010-probability-heldout-v1/`;
- result commit: `19fdcf2 Record EI-BASIN-010 probability support`.

EI-BASIN-011 then tested a direct **causal q50-geometry intervention**.

Development / preregistration / runner:

- `2c76b7d Develop EI-BASIN-011 causal geometry intervention`;
- `fef900f Preregister EI-BASIN-011 causal geometry`;
- `ade6f80 Implement EI-BASIN-011 causal geometry runner`.

Frozen intervention:

- naturally discovered dormant states as in EI-BASIN-008/009/010;
- select the canonical ray whose first-exposure radius is closest to baseline
  q50;
- symmetric shared-fast-context shift `f0 +/- 0.25*q0*d`;
- slow states, slow separation and discovery history remain exact;
- both endpoints must retain the original shared owner;
- baseline q50 must lie between endpoint q50 values;
- endpoint q50 relative gap must be >=5%;
- lower-q50 and higher-q50 arms then receive the exact same 16 matched
  shared-natural future seed sequences over horizon 4.

EI-BASIN-011 completed with **NO-SUPPORT**:

- fresh worlds: 128;
- naturally arising dormant states: **102**;
- causal-eligible states: **68**;
- block counts: **16 / 19 / 15 / 18**;
- frozen gate required >=48 total and >=10/block, so it passed;
- intervention exclusions: 8 owner-changed, 23 non-bracketing, 3 q50-gap too
  small, 26 no natural dormant state.

The geometry manipulation itself was substantial:

- mean q50 low/baseline/high = **1.022 / 1.227 / 1.345**;
- median q50 low/baseline/high = **0.914 / 1.114 / 1.238**;
- median relative endpoint q50 gap = **0.234**.

Primary causal contrast:

- low-q50 arm mean re-expression rate = **0.48621**;
- high-q50 arm mean re-expression rate = **0.49357**;
- mean `low - high` = **-0.00735294**;
- 100,000 state-level sign-flips;
- extreme permutations = **79,232**;
- corrected one-sided p = **0.792322**;
- frozen verdict = **NO-SUPPORT**.

State-level signs were 14 positive / 36 zero / 18 negative. Matched future
environment discordance was 39 low-only versus 47 high-only, also not in the
preregistered direction.

Integrity after completion: EI-008 candidate unchanged; canonical probe
contract and EI-BASIN-011 preregistration unchanged; discovery/future seed
spaces directly checked against spent EI-BASIN-004 through EI-BASIN-010;
slow states and symmetric intervention dose preserved; **294 / 294** tests pass.

Files:

- result: `docs/experiments/EI-BASIN-011-causal-geometry-result-v1.md`;
- raw: `runs/ei-basin011-causal-geometry-heldout-v1/`;
- result commit: `f1df300 Record EI-BASIN-011 causal no-support`.

Current strongest synthesis: q50 remains a validated **predictive**
observability coordinate and frozen probability feature, but the first
preregistered direct shared-fast-context q50 intervention did **not** support a
simple causal-mediator interpretation. Prediction and intervention must remain
separate claims.

Spent-state first-wash diagnostic completed after the frozen NO-SUPPORT
verdict; it is explanatory only and does not reopen EI-BASIN-011.

- diagnostic commit: `41604ff Diagnose EI-BASIN-011 first-wash geometry washout`;
- states: **68** causal-eligible spent states;
- matched environment pairs: **1088**;
- original low<high q50 ordering survives the first shared future wash in only
  **386 / 1088 = 35.48%** of matched environments;
- per-state ordering-preservation median = **0.34375**;
- signed q50-gap retention median = approximately **0**
  (q10 **-0.751**, q90 **+0.774**);
- absolute q50-gap retention median = **0.147**;
- raw fast-context low/high arm distance retention median = **0.296**.

Therefore the EI-BASIN-011 treatment is highly unstable under the first shared
future wash: the wash usually contracts, destroys, or reverses the imposed q50
ordering before the first prospective decision. This provides a strong
washout/coordinate-instability explanation for the causal NO-SUPPORT result,
but does not prove q50 is a causal mediator.

File:
`docs/experiments/EI-BASIN-011-first-wash-washout-diagnostic-v1.md`.

EI-BASIN-012 then executed exactly that stronger **post-wash / decision-time
causal intervention** without changing the inherited alpha, canonical-ray rule,
owner-preservation rule or >=5% q50-gap rule.

Development / preregistration / runner:

- `4260b71 Develop EI-BASIN-012 post-wash causal intervention`;
- `8c30aa5 Preregister EI-BASIN-012 decision-time causal test`;
- `7e6f715 Implement EI-BASIN-012 decision-time causal runner`.

Frozen design:

- natural dormant-state discovery unchanged;
- for each state, evaluate 16 candidate future environments;
- the environment's step-0 shared natural wash happens **before** treatment;
- only post-wash dormant environments are eligible;
- apply the inherited symmetric `+/-0.25*q0*d` q50-targeted intervention at the
  actual decision-time context;
- both arms must retain the same post-wash owner, bracket q0 and differ by at
  least 5% q50;
- state must have >=4 eligible environments;
- primary uses exactly the first four eligible environment indices;
- execute the common step-0 owner chapter normally in each arm;
- follow matched downstream steps 1..3;
- primary state contrast = `rate_low_q50 - rate_high_q50`;
- 100,000 one-sided state-level sign-flips.

Geometry-only spent development used all 102 EI-BASIN-011 natural states, not
only the old pre-wash causal subset:

- 665 / 1632 post-wash environments eligible (**40.75%**);
- eligible environments/state median **7**;
- >=4 eligible environments: **72 / 102**;
- block counts at >=4: **17 / 19 / 14 / 22**;
- eligible-environment median relative q50 gap **0.242**.

EI-BASIN-012 completed with **NO-SUPPORT**:

- fresh worlds: 128;
- naturally arising dormant states: **98**;
- primary causal states: **67**;
- block counts **17 / 14 / 16 / 20**;
- frozen gate required >=48 total and >=10/block, so it passed;
- exclusions: 30 no natural dormant state, 31 fewer than four eligible
  post-wash intervention environments;
- selected intervention q50-gap median **0.24220**;
- low-q50 downstream re-expression mean **0.18657**;
- high-q50 downstream re-expression mean **0.17164**;
- mean `low - high` = **+0.0149254**;
- 100,000 sign-flips;
- extreme permutations = **20,260**;
- corrected one-sided p = **0.202608**;
- frozen verdict = **NO-SUPPORT**.

State-level signs: **4 positive / 61 zero / 2 negative**. Matched selected
environment discordance was **7 low-only vs 3 high-only**. Those secondary
counts are directionally positive but cannot rescue the preregistered
state-level result.

Integrity: EI-008 candidate unchanged; canonical probe contract and
EI-BASIN-012 preregistration unchanged; fresh discovery/future spaces checked
disjoint from spent EI-BASIN-004 through EI-BASIN-011; tracked regression suite
**294 / 294 PASS**. The shared workspace also had **303 / 303** discoverable
tests passing because an unrelated untracked PTY test file added 9 tests; those
are not part of the historical tracked baseline.

Files:

- result: `docs/experiments/EI-BASIN-012-postwash-causal-result-v1.md`;
- raw: `runs/ei-basin012-postwash-causal-heldout-v1/`;
- result commit: `a6b11ce Record EI-BASIN-012 causal no-support`.

A spent-state step-0 slow-imprint diagnostic was then completed after the
formal NO-SUPPORT verdict; it is explanatory only:

- commit: `89bb3e3 Diagnose EI-BASIN-012 slow-state imprint`;
- 67 states x 4 selected environments = **268** treatment comparisons;
- median corresponding fast-arm distance after the common-owner chapter:
  **0.3661**;
- median joint slow-pair low/high arm distance after that chapter:
  **0.023995**;
- joint slow-pair arm-distance q90: **0.09598**;
- exact-zero slow imprint: **41 / 268** environments.

Thus the post-wash treatment remains strong on the fast side but usually writes
only a small / heterogeneous persistent difference into slow state. This is
consistent with the weak downstream causal contrast.

EI-BASIN-013 then tested a **q50-targeted slow-geometry causal intervention**
instead of a third fast-context treatment.

- development: `74eb088 Develop EI-BASIN-013 slow-geometry intervention`;
- preregistration: `949e009 Preregister EI-BASIN-013 slow-geometry causal test`;
- runner: `346ed70 Implement EI-BASIN-013 slow-geometry causal runner`.

Frozen intervention: rotate the latent slow pair by symmetric +/-15 degrees
inside the frozen canonical decision geometry while preserving, to numerical
precision, slow midpoint, pair separation magnitude, each branch slow norm,
shared fast context, baseline owner, and all non-`s` branch state fields.
Among owner-preserving q50-bracketing canonical axes, choose the axis with
maximum pre-outcome q50 contrast; require relative q50 gap >=10%.

EI-BASIN-013 completed with **SUPPORT**:

- fresh worlds: **128**;
- naturally arising dormant states: **102**;
- primary causal states: **74**;
- block counts: **21 / 17 / 17 / 19**;
- chosen relative q50 gap median: **0.47594**;
- maximum invariant error: **8.88e-16**;
- low-q50 slow-geometry re-expression mean: **0.73564**;
- high-q50 slow-geometry mean: **0.55236**;
- mean state-level `low - high`: **+0.183277**;
- 100,000 one-sided state-level sign-flips;
- extreme permutations: **0**;
- corrected one-sided p: **9.9999e-06**;
- frozen verdict: **SUPPORT**.

State-level effects were **47 positive / 19 zero / 8 negative**. Across
74 x 16 matched future environments, discordance was **249 low-only vs 32
high-only**. The lower-q50 arm was the +15-degree rotation in 34 states and
the -15-degree rotation in 40 states. Viable bracketing candidate axes/state
had median **25**, so the result is not tied to one fixed canonical axis.

Integrity: EI-008 candidate unchanged; canonical probe contract and
EI-BASIN-013 preregistration unchanged; exact post-run audit against 18 checked
spent EI-BASIN-004..012 seed spaces found **0 discovery collisions / 0 future
collisions / 0 internal collisions**; tracked regression **294 / 294 PASS**.

Files:

- result: `docs/experiments/EI-BASIN-013-slow-geometry-result-v1.md`;
- raw: `runs/ei-basin013-slow-geometry-heldout-v1/`;
- result commit: `b181ef0 Record EI-BASIN-013 slow-geometry support`.

Current strongest synthesis: q50 remains a robust predictive observability
coordinate, but the causal mechanism is now localized more sharply.
Two q50-targeted **fast-context** interventions (EI-BASIN-011/012) returned
NO-SUPPORT, EI-BASIN-013 showed strong causal SUPPORT for invariant-preserving
slow-pair orientation, and EI-BASIN-015 now independently confirms that a
**q50-independent owner-boundary calibration coordinate** can prospectively
select slow geometries with strongly different future re-expression risk.
The strongest defensible reading is that q50 is a broad readout of causally
relevant latent decision-boundary geometry, while `R_B` is a more local
prospectively validated reaction-coordinate candidate for this architecture.

Spent EI-BASIN-013 mechanism decomposition is now complete:

- diagnostic commit: `8bc9708 Decompose EI-BASIN-013 slow-geometry mechanism`;
- q50 relative-gap vs state causal Delta: rho **-0.0776**, bootstrap95
  **[-0.292, +0.143]**;
- assignment-time cross-owner boundary-distance contrast vs Delta:
  rho **+0.2549**, bootstrap95 **[+0.015, +0.471]**;
- after the first matched future wash and immediately before decision, the
  state-level mean cross-owner boundary-distance contrast vs Delta strengthens
  to rho **+0.3888**, bootstrap95 **[+0.144, +0.592]**;
- fixed quartile mean causal Delta along this wash-robust coordinate:
  **0.036 / 0.122 / 0.198 / 0.375**;
- approximately **85%** of low-only eventual causal excess begins at the first
  future decision;
- among 395 environments where exactly one arm diverges at step 0, the sign of
  the pre-decision boundary contrast identifies the diverging arm in
  **383 / 395 = 96.96%** cases; AUC **0.940**;
- all 1184 first-step arm-contexts are locally limited by a **cross-owner**
  boundary rather than the prominence/None boundary.

This decomposition indicates that EI-BASIN-013 effect magnitude is not carried
by q50 gap itself. It is better localized to how the slow-pair orientation
changes placement relative to owner-cell boundaries under shared future
contexts.

Leading spent-state reaction-coordinate candidate:

    B(S,e) = weaker-branch signed distance from baseline owner0
             to its strongest different-owner decision boundary

and for matched treatment arms:

    C_B(e) = B(S_high,e) - B(S_low,e)
    R_B    = mean_e C_B(e)

On spent EI-BASIN-013 states, Spearman(R_B, causal Delta) = **+0.3888**.

`R_B` was then prospectively developed in EI-BASIN-014 using a frozen
calibration-bank design that does **not** use q50 for axis selection, labels,
eligibility, or verdict.

EI-BASIN-014 development:

- `671d0eb Develop EI-BASIN-014 boundary calibration`;
- two disjoint 16-context geometry banks on spent EI-BASIN-013 states;
- Bank A selected the 15-degree owner-preserving slow-rotation axis maximizing
  mean boundary contrast `R_B`;
- Bank B never participated in selection and tested geometry generalization;
- 102 / 102 spent natural states had at least one candidate axis;
- Bank-A / Bank-B selected-contrast correlation **0.9773**;
- final proposed geometry gate:
  `R_B >= 0.030` and at least `14/16` calibration contexts with positive
  risk/safe boundary contrast;
- spent yield under that gate: **59 / 102**, blocks **18 / 13 / 14 / 14**;
- independent Bank-B mean contrast remained positive in **59 / 59**;
- q50 was secondary only; boundary-risk was also lower-q50 in **51 / 59**.

EI-BASIN-014 preregistration / runner:

- `6017fdf Preregister EI-BASIN-014 boundary-coordinate causal test`;
- `01b5994 Implement EI-BASIN-014 boundary-coordinate causal runner`.

Fresh EI-BASIN-014 completed as **INCONCLUSIVE**, not NO-SUPPORT:

- fresh worlds: **128**;
- natural dormant states: **98**;
- calibration-eligible causal states: **49**;
- block counts: **9 / 9 / 16 / 15**;
- frozen gate required >=48 total and >=10/block;
- total gate passed but blocks 0 and 1 each missed by one state;
- therefore the primary state-level sign-flip test was **not run**;
- formal verdict: **INCONCLUSIVE**.

Fresh exclusions:

- 30 no natural dormant state;
- 46 calibration mean contrast <0.030;
- 2 calibration direction unstable;
- 1 no owner-preserving calibration axis.

Secondary fresh outcomes were strongly directional but **cannot rescue the
formal verdict**:

- risk-arm re-expression mean **0.8750**;
- safe-arm mean **0.43112**;
- state deltas **42 positive / 7 zero / 0 negative**;
- matched environment discordance **349 risk-only / 1 safe-only**;
- q50 secondary only: boundary-risk also lower-q50 in **45 / 49**.

Integrity:

- EI-008 frozen candidate unchanged;
- EI-BASIN-014 preregistration unchanged;
- tracked regression **294 / 294 PASS**;
- discovery / calibration / outcome fresh spaces mutually disjoint;
- exact post-run audit against 22 checked spent/development spaces:
  **0 discovery / 0 calibration / 0 outcome collisions**;
- max slow-invariant error **1.78e-15**.

Formal result file:

`docs/experiments/EI-BASIN-014-boundary-coordinate-result-v1.md`

Result commit:

`a9decb8 Record EI-BASIN-014 inconclusive boundary test`

EI-BASIN-015 then performed that independent confirmation without modifying
EI-BASIN-014.

Population design:

- `656d333 Design EI-BASIN-015 eligibility accrual`;
- used only EI-BASIN-014 eligibility counts `9 / 9 / 16 / 15`;
- no EI-BASIN-014 outcome effect size entered sample-size design;
- Stage 1 frozen at **64 worlds/block**;
- if Stage 1 failed the unchanged >=48 total / >=10-per-block gate, all four
  blocks would expand prospectively to **112 worlds/block**;
- outcome generation was prohibited until the accrued population was frozen.

EI-BASIN-015 preregistration / runner:

- `8d52809 Preregister EI-BASIN-015 boundary confirmation`;
- `89db82f Implement EI-BASIN-015 staged boundary confirmation`.

Fresh Stage 1 completed with:

- worlds accrued: **256 = 64/block**;
- natural dormant states: **192**;
- calibration-eligible causal states: **104**;
- block counts: **27 / 24 / 25 / 28**;
- formal population gate passed immediately;
- Stage 2 was **never opened**;
- maximum used seed index: **63**;
- Stage-2 eligibility rows: **0**;
- Stage-2 outcome rows: **0**.

After population freeze, the independent outcome bank produced:

- boundary-risk re-expression mean: **0.86779**;
- boundary-safe mean: **0.43630**;
- mean state-level `risk - safe`: **+0.43149**;
- state effects: **83 positive / 19 zero / 2 negative**;
- matched environment discordance: **726 risk-only / 8 safe-only**;
- 100,000 one-sided state-level sign-flips;
- extreme permutations: **0**;
- corrected p = **9.9999e-06**;
- formal verdict: **SUPPORT**.

q50 remained secondary only:

- boundary-risk was also lower-q50 in **92 / 104 = 88.46%**;
- median `q_safe - q_risk` = **+0.27250**.

Integrity:

- EI-008 frozen candidate unchanged;
- EI-BASIN-015 preregistration unchanged;
- tracked regression **294 / 294 PASS**;
- actual Stage-1 discovery / calibration / outcome seeds:
  **32768 / 4096 / 16384**;
- exact post-run audit against 25 checked spent/development spaces:
  **0 discovery / 0 calibration / 0 outcome collisions**;
- fresh spaces mutually disjoint;
- max slow-invariant error **1.33e-15**.

Formal result:

`docs/experiments/EI-BASIN-015-boundary-coordinate-result-v1.md`

Result commit:

`5e92ebc Record EI-BASIN-015 boundary-coordinate support`

EI-BASIN-014 remains permanently **INCONCLUSIVE**; EI-BASIN-015 is the new
independent confirmatory SUPPORT.

Current mechanism claim: the owner-boundary calibration coordinate `R_B` has
now survived independent prospective selection and a seed-disjoint fresh
causal outcome bank. It is therefore no longer merely a spent/post-hoc
candidate; it is a **prospectively validated reaction-coordinate candidate**
for this frozen architecture/process.

Scope / sufficiency spent diagnostic then completed in:

`69be9c7 Develop natural boundary observational models`

Files:

- `experiments/ei_basin015_natural_observational_scope.py`
- `docs/experiments/EI-BASIN-015-natural-observational-scope-v1.md`
- `docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json`
- raw: `runs/ei-basin015-boundary-coordinate-heldout-v1/natural_observational_scope_v1.json`

Population:

- frozen EI-BASIN-015 Stage-1 population: **256 worlds**;
- untreated natural dormant states: **192**;
- q50-eligible: **192 / 192**;
- block counts: **46 / 52 / 48 / 46**.

Untreated natural boundary coordinate:

    B_nat = mean across the frozen 16 EI-BASIN-015 calibration contexts
            of the dormant pair's weaker-branch signed distance to the
            strongest different-owner decision boundary

No slow rotation/intervention is applied.

Untreated future uses the frozen EI-BASIN-015 outcome namespace:

- 16 matched natural environments;
- H=4;
- shared washes within the dormant pair;
- ordinary same-owner chapters;
- first owner divergence = re-expression.

Rank associations on the 192 spent natural states:

- `B_nat` mean vs future re-expression: **rho = -0.65798**;
- `B_nat` minimum vs future re-expression: **rho = -0.54998**;
- canonical q50 vs future re-expression: **rho = -0.40449**.

Fixed model family uses inherited baseline controls:

- `log(slow_separation)`;
- discovery step;
- prior owner-divergent step count.

Leave-one-block-out proper scoring:

- baseline log loss **0.60376**, Brier **0.21124**;
- baseline + q50: log loss **0.56411**, Brier **0.19047**;
- baseline + `B_nat`: log loss **0.47546**, Brier **0.15691**;
- baseline + q50 + `B_nat`: log loss **0.47654**, Brier **0.15697**.

Paired CV improvements:

- q50 over baseline: log-loss **+0.03965**, bootstrap95
  **[+0.00816, +0.07110]**;
- `B_nat` over baseline: log-loss **+0.12830**, bootstrap95
  **[+0.08254, +0.17328]**;
- combo over q50: log-loss **+0.08757**, bootstrap95
  **[+0.04940, +0.12365]**;
- combo over boundary-only: log-loss **-0.00108**, bootstrap95
  **[-0.00587, +0.00362]**.

Therefore the strongest spent/CV scope reading is:

> owner-boundary placement is useful on the original untreated dormant pair,
> not only as an artificial intervention-selection coordinate. Under this
> tested linear-logistic family, `B_nat` contains substantial information
> beyond q50, while no detectable incremental q50 value remains once
> `B_nat` is present.

The above spent/CV result was then tested prospectively in **EI-BASIN-016**
without refitting the frozen observational models.

Population / scoring design:

- `a96d007 Design EI-BASIN-016 observational validation`;
- fixed fresh population: **64 worlds/block = 256 worlds**;
- primary common-subset gate: **>=144 total and >=30/block**;
- sample size used only prior natural-state observability yield, not predictive
  effect size.

Preregistration / validator:

- `082e49e Preregister EI-BASIN-016 observational validation`;
- `91a1b86 Implement EI-BASIN-016 fixed observational validator`;
- frozen model artifact SHA-256 remained
  `eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20`;
- no coefficient, feature scaling, transform, feature order or intercept was
  refit on fresh data.

Fresh EI-BASIN-016 population:

- fresh worlds: **256**;
- natural dormant states: **195**;
- primary common subset: **195**;
- block counts: **51 / 45 / 45 / 54**;
- q50-ineligible natural states: **0**;
- nonfinite `B_nat` states: **0**;
- population gate passed.

Fresh frozen-model mean log loss:

- baseline: **0.534489**;
- q50: **0.512039**;
- boundary: **0.438778**;
- combo: **0.438723**.

Primary preregistered contrast:

    D_BQ = logloss(q50) - logloss(boundary)

Observed mean:

    **+0.073261**

Block-stratified paired bootstrap:

- **100000** replicates;
- frozen seed **3577143160**;
- one-sided 95% lower bound: **+0.026935**;
- two-sided95: **[+0.016920, +0.118885]**.

Therefore formal EI-BASIN-016 verdict:

    **SUPPORT**

The frozen local owner-boundary model prospectively outperforms the frozen q50
model on fresh untreated natural dormant states.

Fresh Brier means agree:

- q50: **0.171152**;
- boundary: **0.136470**;
- boundary-over-q50 Brier improvement **+0.034681**;
- one-sided lower95 **+0.023154**.

Fresh rank associations:

- `B_nat` vs re-expression: **rho = -0.69728**;
- q50 vs re-expression: **rho = -0.46652**.

q50 incremental-value analysis after `B_nat`:

    D_CB = logloss(boundary) - logloss(combo)

- observed mean **+0.0000546**;
- one-sided lower95 **-0.002648**;
- two-sided95 **[-0.003179, +0.003189]**;
- status: **NO-DETECTED-INCREMENT**.

This does **not** prove universal or mathematical sufficiency of `B_nat`;
it means only that no fresh incremental q50 value was detected under the
pre-frozen linear-logistic model family.

Formal result:

`docs/experiments/EI-BASIN-016-observational-result-v1.md`

Result commit:

`c7395cc Record EI-BASIN-016 observational support`

Integrity:

- EI-008 frozen candidate unchanged;
- EI-BASIN-016 preregistration unchanged;
- frozen model artifact hash unchanged;
- tracked regression **294 / 294 PASS**;
- fresh discovery / calibration / outcome seeds:
  **32768 / 4096 / 16384**;
- exact post-run audit against **28** checked spent/development spaces:
  **0 discovery / 0 calibration / 0 outcome collisions**;
- fresh seed spaces mutually disjoint.

Current strongest predictive claim:

> on this frozen architecture/process, local untreated owner-boundary geometry
> (`B_nat`) is prospectively more informative for future re-expression than
> canonical q50 under the tested frozen observational model family.

Current strongest sufficiency boundary:

> no incremental q50 value after `B_nat` was detected in fresh EI-BASIN-016,
> but this is **not** a proof of universal sufficiency or conditional
> independence.

Compression development then fixed an outcome-independent nested context order:

    [15,10,2,0,13,1,4,12,6,3,14,8,7,9,5,11]

Only nested subsets k=1/4/8/16 were evaluated on spent EI-BASIN-016 data.

Predeclared compression gate:

- Spearman(B_k,B16) >=0.90;
- mean frozen-model log-loss degradation vs B16 <=0.01;
- frozen B_k model still beats q50 with one-sided block-bootstrap lower95 >0.

Spent development commit:

`b5b2530 Develop EI-BASIN-017 four-context compression`

Development results:

- k=1: FAIL; rho **0.8764**, log-loss degradation **+0.04231**, q50 advantage
  lower95 **-0.00965**;
- k=4 `[15,10,2,0]`: PASS; rho **0.9702**, degradation **+0.00280**,
  q50 advantage lower95 **+0.02751**;
- k=8 `[15,10,2,0,13,1,4,12]`: PASS; rho **0.98579**, degradation
  **+0.00153**, q50 advantage lower95 **+0.02806**;
- k=16: reference.

The smallest spent-development candidate was therefore k=4.

EI-BASIN-017 then prospectively tested the fixed four-context candidate on new
roots, without changing the subset, frozen boundary model, or 0.01
non-inferiority margin.

EI-BASIN-017 commits:

- `ad3a2ed Design EI-BASIN-017 four-context validation`;
- `be3bc7c Preregister EI-BASIN-017 four-context validation`;
- `9095ea4 Implement EI-BASIN-017 four-context validator`;
- `d544011 Record EI-BASIN-017 four-context no-support`.

Fresh EI-BASIN-017 population:

- worlds: **256**;
- primary natural states: **196**;
- blocks: **52 / 43 / 55 / 46**;
- population gate passed.

Fresh mean log loss:

- q50: **0.550419**;
- B4: **0.526041**;
- B16: **0.505758**.

Formal primary A, B4 superiority over q50:

- mean advantage **+0.024377**;
- one-sided lower95 **-0.011597**;
- result: **FAIL**.

Formal primary B, B4 non-inferiority vs B16:

- mean B4 degradation **+0.020283**;
- frozen margin **0.01**;
- one-sided upper95 **+0.031713**;
- result: **FAIL**.

Formal EI-BASIN-017 verdict:

    **NO-SUPPORT**

Fresh coordinate fidelity remained fairly high:

- Spearman(B4,B16) **0.93410**;
- B4 outcome rho **-0.58879** vs q50 **-0.44275**.

Interpretation:

> four contexts retain much of the ordinal risk ranking but lose enough
> boundary-magnitude precision to damage calibrated probability prediction.

Thus 4-context compression is too aggressive under the frozen model.

Integrity:

- EI-008 freeze unchanged;
- EI-BASIN-017 preregistration unchanged;
- frozen model artifact hash unchanged;
- tracked regression **294 / 294 PASS**;
- fresh discovery / calibration / outcome seeds **32768 / 4096 / 16384**;
- exact post-run audit against **31** checked prior/development spaces:
  **0 / 0 / 0 collisions**.

EI-BASIN-018 then prospectively tested the already-fixed eight-context
candidate on new roots. The B8 subset had been fixed before EI-BASIN-017
outcomes were opened:

    B8 = [15,10,2,0,13,1,4,12]

EI-BASIN-018 commits:

- `b2b5b30 Design EI-BASIN-018 eight-context validation`;
- `01ec5b3 Preregister EI-BASIN-018 eight-context validation`;
- `70d78f1 Implement EI-BASIN-018 eight-context validator`;
- `8671443 Record EI-BASIN-018 eight-context support`.

Fresh EI-BASIN-018 population:

- worlds: **288**;
- primary natural states: **216**;
- blocks: **57 / 53 / 53 / 53**;
- population gate passed.

Fresh mean log loss:

- q50: **0.604269**;
- B8: **0.503995**;
- B16: **0.502089**.

Formal primary A, B8 superiority over q50:

- mean advantage **+0.100273**;
- one-sided lower95 **+0.049236**;
- result: **PASS**.

Formal primary B, B8 non-inferiority vs B16:

- mean B8 degradation **+0.001906**;
- frozen non-inferiority margin **0.01**;
- one-sided upper95 **+0.009151 < 0.01**;
- result: **PASS**.

Formal EI-BASIN-018 verdict:

    **SUPPORT**

Fresh coordinate fidelity:

- Spearman(B8,B16) **0.982266**;
- prediction MAE B8 vs B16 **0.025730**;
- B8 outcome rho **-0.662414**;
- B16 outcome rho **-0.669731**;
- q50 outcome rho **-0.394737**.

Therefore the current compression evidence is:

- **16 contexts:** fresh predictive SUPPORT (EI-BASIN-016);
- **8 contexts:** fresh non-inferior SUPPORT (EI-BASIN-018);
- **4 contexts:** fresh NO-SUPPORT (EI-BASIN-017).

Interpretation:

> the fixed eight-context coordinate preserves the predictive utility of the
> sixteen-context coordinate within the preregistered 0.01 log-loss tolerance,
> while using **50% fewer calibration contexts**.

This does not establish that eight contexts are minimal. The tested evidence
only places the supported/unsupported boundary somewhere between the fixed
four- and eight-context candidates.

Integrity:

- EI-008 freeze unchanged;
- EI-BASIN-018 preregistration unchanged;
- frozen EI-BASIN-016 model artifact hash unchanged;
- tracked regression **294 / 294 PASS**;
- fresh discovery / calibration / outcome seeds **36864 / 4608 / 18432**;
- preregistered exact audit against **34** checked prior/development spaces:
  **0 / 0 / 0 collisions**;
- fresh seed spaces mutually disjoint.

EI-BASIN-019 then tested regime transfer of the already-frozen B8
coordinate/model away from the historical 8-owner / 64-handle pool.

Spent transfer development:

- `49b3670 Develop EI-BASIN-019 pool-size transfer`;
- development reused spent EI-BASIN-016 roots only;
- N6 = 6 owners / 48 handles;
- N10 = 10 owners / 80 handles;
- frozen EI-008 candidate, B8 subset, q50 definition, calibration contexts,
  frozen prediction coefficients and future semantics were unchanged.

Fresh contract / validator:

- `acb0555 Preregister EI-BASIN-019 pool-size transfer`;
- `e4c5b4e Implement EI-BASIN-019 pool-size transfer validator`;
- each regime used **64 worlds/block = 256 worlds**;
- overall SUPPORT required both regimes to be TRANSFER-SUPPORT;
- each regime required population gate + B8 superiority over q50 + B8
  non-inferiority to B16 under the frozen **0.01** log-loss margin.

N6 fresh result:

- primary states: **172 / 256**;
- blocks: **46 / 42 / 43 / 41**;
- q50 log loss **0.564303**;
- B8 log loss **0.489552**;
- B16 log loss **0.488375**;
- B8-over-q50 mean **+0.074751**, lower95 **+0.038692** -> PASS;
- B8-minus-B16 mean **+0.001177**, upper95 **+0.007923 < 0.01** -> PASS;
- Spearman(B8,B16) **0.980671**;
- regime verdict: **TRANSFER-SUPPORT**.

N10 fresh result:

- primary states: **203 / 256**;
- blocks: **50 / 55 / 46 / 52**;
- q50 log loss **0.527217**;
- B8 log loss **0.490864**;
- B16 log loss **0.477445**;
- B8-over-q50 mean **+0.036353**, lower95 **-0.017060** -> FAIL;
- B8-minus-B16 mean **+0.013419**, upper95 **+0.021022 > 0.01** -> FAIL;
- Spearman(B8,B16) **0.977101**;
- regime verdict: **TRANSFER-NO-SUPPORT**.

Overall EI-BASIN-019 verdict:

    **NO-SUPPORT**

because both population gates passed but N10 failed both frozen predictive
conditions. N6 cannot rescue N10.

Interpretation:

> pool-size transfer is asymmetric. The frozen B8 coordinate/model transfers
> from 8 owners down to 6 owners, but not from 8 owners up to 10 owners under
> the same predictive contract.

The N10 failure occurs despite high B8/B16 rank fidelity, so the strongest
current hypothesis is not loss of ordinal boundary geometry. Instead, larger
pool complexity appears to increase the calibration precision/context budget
needed for fixed-probability prediction.

Integrity:

- EI-008 freeze unchanged;
- EI-BASIN-019 preregistration unchanged;
- frozen EI-BASIN-016 model hash unchanged;
- tracked regression **294 / 294 PASS**;
- each fresh regime used discovery / calibration / outcome seeds
  **32768 / 4096 / 16384**;
- all six N6/N10 fresh spaces were preregistered mutually disjoint;
- exact preregistration audit against **37** checked EI-BASIN-004..018
  historical/development spaces found **0 / 0 / 0 collisions** for both
  regimes.

Formal EI-BASIN-019 result:

`docs/experiments/EI-BASIN-019-poolsize-transfer-result-v1.md`

Result commit:

`1665955 Record EI-BASIN-019 asymmetric transfer no-support`

Spent EI-BASIN-019 failure decomposition completed in:

`ee57d93 Diagnose EI-BASIN-019 transfer failure`

Files:

- `experiments/ei_basin019_transfer_failure_diagnostic.py`
- `docs/experiments/EI-BASIN-019-transfer-failure-diagnostic-v1.md`
- raw reconstruction:
  `runs/ei-basin019-poolsize-transfer-diagnostic-v1.json`
- spent N10 fixed-order budget curve:
  `runs/ei-basin019-poolsize-transfer-n10-budget-curve-v1.json`

Key spent findings:

- canonical basis rank: N6 **47**, N8/N10 **48**; rank does not explain N10;
- mean 16-context boundary SD:
  N6 **0.02890**, N8 **0.02867**, N10 **0.03145**;
- mean |B8-B16|:
  N6 **0.00690**, N8 **0.00628**, N10 **0.00676**;
- mean |p(B8)-p(B16)|:
  N6 **0.02723**, N8 **0.02573**, N10 **0.02472**;
- therefore N10 does not fail because average coordinate approximation error
  suddenly becomes much larger.

The important difference is conditional error alignment:

- Spearman(dp, B16 residual):
  N6 **+0.0418**, N8 **-0.0419**, N10 **-0.1702**;
- mean dp*residual:
  N6 **+0.000471**, N8 **+0.000264**, N10 **-0.001479**;
- N10 median B8-minus-B16 loss is already positive (**+0.00146**);
- the ten largest positive N10 penalties contribute about **81.7%** of the net
  compression loss.

Spent block-held-out intercept+slope recalibration:

- N6 recalibrated B8/B16 gap **+0.00071**;
- N8 gap **+0.00098**;
- N10 gap remains **+0.01001**.

Thus simple global probability recalibration explains only part of N10.

The fixed, outcome-independent context-order budget curve is non-monotonic on
spent N10 outcomes:

- k4 degradation **+0.01353**;
- k5 **+0.00938**;
- k6 **+0.00940**;
- k7 **+0.01073**;
- k8 **+0.01342**;
- k10 **+0.00822**;
- k12 **+0.00500**;
- k14 **+0.00159**;
- k16 **0**.

Therefore do **not** summarize the failure as simply "N10 needs more contexts."

Current strongest spent interpretation:

> context **composition** becomes regime-sensitive. The fixed B8 subset remains
> close to B16 geometrically, but its approximation errors become conditionally
> misaligned with future outcomes under the larger pool.

Immediate continuation point:

- EI-BASIN-021 has now prospectively shown that full B16 transfers in both N6
  and N10;
- therefore the unresolved problem is compression, not full-coordinate
  transfer;
- keep B8G/B8P frozen as development artifacts;
- do not mine spent N10 outcomes for a replacement subset;
- next compression work must be outcome-independent and measured against the
  transferable B16 reference before any new fresh outcome namespace opens.

---

## 9. Miodesk connector/schema snapshot

Snapshot updated from this active ChatGPT conversation on **2026-09-27**.

Miodesk status:

- version: `0.2.1-dev`;
- platform: `linux/amd64`;
- workspace: `/home`;
- endpoint: `http://127.0.0.1:8787/mcp`;
- remote mode: `local`;
- tunnel: `openai`.

The model-facing schema in this conversation now exposes the unified interface:

- `exec_command`
- `write_stdin`
- `read`
- `search`
- `list`
- `write`
- `edit`
- `delete`
- `context`
- `status`

The legacy `command / command_start / command_poll / command_cancel` surface
is no longer the model-facing schema here. This is the first direct
post-maintenance confirmation in a fresh conversation that the latest Miodesk
schema propagated through the ChatGPT connector.

---

## 10. Repository checks

Use:

```bash
cd /home/data/Projects/Folunar-Projects/Folunar
git status --short --branch
git log -12 --oneline
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
PYTHONPATH=src:experiments python3 -m unittest discover -s tests
```

Expected candidate-diff exit code: 0.

Current tracked deterministic regression baseline after EI-BASIN-021:

**294 / 294 PASS.**

---

## 11. Interpretation boundary

The strongest defensible controlled story is:

`experience`
→ exact fast dynamics
→ resettable eligibility
→ exact slow write
→ finite shared capacity
→ retained slow geometry
→ endogenous neutral selection
→ genuine replay
→ post-replay slow geometry
→ causal capture basin
→ piecewise max-identity chart geometry
→ locally stable reaction coordinate `G` inside a chart
→ cross-chart geometry remains relevant beyond scalar `G`
→ dormant latent-state observability under shared context
→ canonical q50 prospectively predicts re-expression
→ q50 adds information beyond slow-separation/history
→ frozen q50-augmented scores improve held-out probability prediction
→ q50-targeted fast-context interventions are not supported as simple causal mediators
→ invariant-preserving slow-pair orientation intervention causally changes future re-expression in the predicted q50 direction
→ q50 is best treated as a readout of causally relevant latent slow geometry, not as a unique mediator
→ persistence / turnover.

Current evidence does **not** support:

- immediate prospective replay utility;
- reliable H=8 prospective replay utility;
- explicit owner representation;
- explicit interest state;
- curiosity;
- boredom;
- desire;
- awareness;
- conscious attention;
- subjective salience;
- q50 as a unique causal mediator;
- a general claim that lowering q50 by any intervention necessarily increases re-expression;
- transfer of the EI-BASIN-013 slow-state causal effect to unrelated architectures or real-world agents.

§38 remains **OPEN / exploratory**.

## 2026-10-04 pause note

User explicitly paused LONG-001 after confirming that host reboot was not the primary failure mode. At pause time, executed windows were `[0,4,5,6,7,8,9,10,11,12]`; missed windows were `[1,2,3,13,14,15,16,17,18]`; final probes were not executed. Window 12 exposed a frozen-candidate failure under Day-3 stale mapping: 10/16 lives hit `RuntimeError: main task command budget exceeded`, exited `-9`, and left inbox state that blocked later windows under the frozen runner's nonempty-inbox guard. The external schedulers `folunar-long001.timer` and `folunar-long001-final.timer` were stopped and disabled. No frozen experiment source, protocol, verifier, runner, candidate or manifest was changed. Do not re-enable timers or execute further LONG-001 windows unless the user explicitly asks to resume or start a new study.
