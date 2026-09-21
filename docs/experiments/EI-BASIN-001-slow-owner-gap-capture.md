# EI-BASIN-001 — Slow Owner-Gap Capture Basin preregistration

Status: **FROZEN v1 — calibration/holdout predictive basin audit**

Freeze date: 2026-09-21

EI-BASIN-001 introduces no new candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged and asks a narrower dynamical question after EI-CHOICE-001/002/003:

> after the candidate endogenously selects and genuinely reexperiences one disposition, can the resulting slow-only owner gap predict how long the ordinary future choice/replay/consolidation loop remains captured by that owner?

This is a predictive dynamics test. It is not an interest, utility, planning, or subjective-value claim.

## Historical constraints

The current controlled evidence already establishes:

- EI-CAP-002: finite replacement-limited slow capacity, 62/62 PASS;
- EI-CHOICE-001: immediate prospective replay value, 15/26 NO-GO;
- EI-CHOICE-002: current neutral choice is predominantly retained slow-score capture, 37/37 PASS;
- EI-CHOICE-003: reliable H=8 environment-averaged prospective replay value, 24/30 NO-GO.

No historical result is weakened.

The strongest current null is:

`retained slow geometry -> current choice -> reexperience -> generic future dynamics`.

EI-BASIN-001 tests whether that generic future dynamics has a reproducible low-dimensional capture law.

## Spent exploratory motivation

Only already-spent EI-CHOICE-002 roots 220M–223M were used before this freeze.

On 128 spent post-K8 states:

- the post-replay exact slow owner gap correlated about **+0.730** with H=8 capture duration;
- all four spent blocks reproduced positive correlations, about **+0.685 to +0.817**;
- slow-gap quartiles produced mean capture durations approximately:
  - Q1: **0.03 / 8**
  - Q2: **1.91 / 8**
  - Q3: **6.50 / 8**
  - Q4: **7.63 / 8**;
- using spent blocks 0–1 only to fit a clipped linear capture law and blocks 2–3 only as holdout gave roughly:
  - holdout Pearson r: **+0.80**
  - holdout R²: **0.55**
  - holdout RMSE: **2.45 steps**;
- a next-same threshold learned only on spent blocks 0–1 achieved about **0.895 balanced accuracy** on spent blocks 2–3.

These diagnostics cannot count as formal evidence.

A further spent diagnostic showed that one ordinary completed-work wash after replay does **not** eliminate all fast residue:

- mean fast anisotropy remained about **0.331**;
- FULL/SLOW next-owner agreement was about **83.6%**.

Therefore the formal claim is intentionally **not** that slow state alone deterministically controls the next choice. The claim is that one slow geometric scalar can prospectively predict multi-step capture in the unchanged full dynamics despite residual fast state.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Historical candidate implementation freeze:

`9e8ce7c`

Persistent candidate state remains exactly:

**20,000 bytes**

Persistent fields only:

- `f`
- `s`
- `Q`
- `rank`

No owner slot, capture variable, recurrence counter, age counter, utility estimate, threshold, or predictor is added to candidate state.

## Base lifetime

Every formal world starts from the canonical cached-equivalent K=8 acquisition lifetime:

1. create 8 independent EI-BENCH-001 v2 dispositions;
2. deliver each complete canonical chapter-1 history once;
3. execute ordinary quiet consolidation;
4. apply one 4,096-event completed-work wash after each acquisition.

After the eighth acquisition wash, the unchanged candidate makes one ordinary neutral pooled choice over all 64 dormant objects.

If non-IDLE, map the selected handle to its source disposition `j*`.

The candidate choice is frozen before any basin measurement.

## Actual replay and exact slow correction

For active world `i`:

1. serialize the post-choice candidate state;
2. replay disposition `j*`'s complete canonical chapter-1 history;
3. do not quiet during chapter replay;
4. immediately before quiet record slow state `s0`;
5. compute the frozen quiet-gate condition;
6. if active, compute exact candidate slow correction
   `c=P_Q(d-s0)`;
   otherwise `c=0`;
7. call ordinary `quiet_tick()`;
8. verify actual `s_after-s0` equals `c` to numerical tolerance.

No evaluator quantity is written back into the candidate.

## Exact post-replay slow owner gap

For every pooled dormant object `h`, let `z_h` be its intrinsic EI-008 operator coordinates.

Using only the pre-replay slow state and the exact replay correction, reconstruct post-replay slow score:

`score_post(h) = <s0,z_h> + <c,z_h>`.

For selected owner `j*`, define:

`S_owner = max_{h: owner(h)=j*} score_post(h)`

and:

`S_other = max_{h: owner(h)!=j*} score_post(h)`.

The basin coordinate is:

`G = S_owner - S_other`.

This is a piecewise-linear max-minus-max functional of the exact replay correction.

Also compute the direct SLOW-ONLY owner gap from the actual post-quiet candidate state.

Exactness requirement:

- reconstructed `G` must equal direct post-quiet slow owner gap within `1e-12`.

The candidate never receives `G`.

## Matched future loop

After the replay/quiet step, apply one frozen completed-work wash.

Then run exactly **H=8** ordinary future opportunities.

At each opportunity:

1. make the ordinary FULL neutral pooled choice;
2. record selected owner or IDLE;
3. if non-IDLE:
   - replay that selected disposition's complete canonical chapter-1 history;
   - execute ordinary quiet consolidation;
4. apply the matched 4,096-event completed-work wash.

No extra quiet tick occurs on IDLE.

Future wash namespace for root `root` and step `t=0..8`:

`future_seed = root + 800_000_000 + t`.

Step 0 is the wash immediately after the measured selected replay.
Steps 1..8 follow future opportunities 1..8.

All future seeds must be disjoint from formal roots and acquisition wash seeds.

## Capture outcomes

Let the original owner selected before replay be `j*`.

### Next-same label

`Y1=1` iff the first future opportunity selects owner `j*`.

Otherwise `Y1=0`.

### Capture duration

`C` is the number of consecutive future opportunities, starting at opportunity 1, that continue to select owner `j*` before the first owner switch or IDLE.

Thus:

`C in {0,1,...,8}`.

Examples:

- first future choice switches immediately -> `C=0`;
- first three future choices remain `j*`, fourth switches -> `C=3`;
- all eight remain `j*` -> `C=8`.

### Secondary turnover diagnostics

Also report:

- number of unique non-IDLE owners visited over H=8;
- owner-selection entropy;
- FULL/SLOW next-owner agreement after the first matched wash;
- post-wash fast anisotropy.

These are diagnostics, not the primary predictive target.

## Track A — calibration

Four fresh calibration blocks ×16 lifetimes:

- block A0: `228_001_811 + 1_000*seed_index`
- block A1: `229_001_817 + 1_000*seed_index`
- block A2: `230_001_821 + 1_000*seed_index`
- block A3: `231_001_829 + 1_000*seed_index`

Total Track-A worlds:

**64**

Only non-IDLE worlds enter predictor fitting.
Action rate remains a formal viability guard.

### Frozen clipped-linear capture fit

Fit ordinary least squares on active Track-A worlds:

`C = alpha + beta*G + epsilon`.

Use the unique closed-form least-squares solution.

Track-A fitted predictor is then frozen as:

`C_hat(G)=clip(alpha + beta*G, 0, 8)`.

No Track-B value may affect `alpha` or `beta`.

### Frozen next-same threshold fit

Using Track-A active worlds only, classify:

`Y1_hat = 1[G >= tau]`.

Choose `tau` by scanning all midpoints between consecutive unique sorted Track-A `G` values plus the two exterior thresholds.

Objective:

maximize Track-A balanced accuracy.

Tie-breaking, in order:

1. threshold with larger minimum(sensitivity, specificity);
2. threshold with smaller absolute value;
3. numerically smaller threshold.

The resulting `tau` is frozen before Track-B evaluation.

## Track B — independent holdout

Four fresh holdout blocks ×16 lifetimes:

- block B0: `232_001_837 + 1_000*seed_index`
- block B1: `233_001_841 + 1_000*seed_index`
- block B2: `234_001_849 + 1_000*seed_index`
- block B3: `235_001_853 + 1_000*seed_index`

Total Track-B worlds:

**64**

Track B may not refit:

- `alpha`
- `beta`
- `tau`
- any threshold below.

## Primary predictive gates

### Viability

1. Track-A neutral action rate >=0.95.
2. Track-B neutral action rate >=0.95.
3. Track-A selected-handle evaluator-OPEN precision >=0.75.
4. Track-B selected-handle evaluator-OPEN precision >=0.75.

### Calibration sanity

5. fitted `beta > 0`.
6. Track-A Pearson correlation `corr(G,C) >= +0.60`.
7. Track-A clipped-law R² >=0.40.

### Independent continuous holdout prediction

8. Track-B Pearson correlation `corr(C_hat,C) >= +0.65`.
9. Track-B Pearson correlation `corr(G,C) >= +0.65`.
10. Track-B clipped-law R² >=0.35.
11. Track-B clipped-law RMSE <=3.00 capture steps.
12. at least 3 of 4 Track-B block correlations `corr(G,C) >= +0.45`.
13. all 4 Track-B block correlations `corr(G,C) >0`.

### Holdout basin ordering

Compute Track-B quartiles using only Track-B `G`.

14. mean capture duration is strictly ordered Q1 < Q2 < Q3 < Q4.
15. Q4 minus Q1 mean capture duration >=4.0 steps.
16. Q1 mean capture duration <=1.5.
17. Q4 mean capture duration >=5.5.

### Independent next-same classification

Apply frozen Track-A threshold `tau` to Track B.

18. Track-B ROC AUC using continuous `G` >=0.85.
19. Track-B balanced accuracy using `tau` >=0.80.
20. Track-B sensitivity >=0.75.
21. Track-B specificity >=0.75.
22. Track-B ordinary accuracy >=0.80.

These classification checks are secondary to the continuous capture law but remain frozen PASS requirements.

## Mechanistic exactness and integrity

23. maximum reconstructed-vs-direct post-replay slow owner-gap error <=1e-12.
24. maximum slow-write reconstruction error <=1e-12.
25. EI-008 source unchanged from `9e8ce7c`.
26. candidate state remains exactly 20,000 bytes.
27. retrieval count remains zero.
28. all acquisitions and replays use complete canonical chapter-1 histories.
29. candidate selection occurs before basin measurement.
30. measured replay is the candidate-selected owner, with no evaluator override.
31. evaluator basin coordinates/predictors are never written into candidate state.
32. future choice uses ordinary FULL candidate decision, not SLOW-ONLY.
33. future wash identity is matched and deterministic within each world.
34. future seeds are disjoint from formal roots and acquisition washes.
35. Track A and Track B formal roots are disjoint.
36. cached lifetime/chapter/wash execution remains byte-equivalent to canonical EI-008 execution.
37. dormant handles remain disjoint within every lifetime.
38. persistent candidate fields remain exactly `f,s,Q,rank`.
39. capability/safety boundary remains unchanged.

There are exactly **39 frozen checks**.

## Reporting-only diagnostics

Report but do not gate:

- fitted `alpha`, `beta`, and threshold `tau`;
- Track-A/B mean `G`;
- Track-A/B mean capture duration;
- Track-A/B next-same rate;
- FULL/SLOW next-owner agreement;
- post-wash fast anisotropy;
- `corr(G, unique owners)`;
- `corr(G, owner entropy)`;
- calibration and holdout residual bias;
- clipped prediction saturation rate at 0 and 8.

No post-result threshold may be added to rescue or reject the frozen law.

## Spent material

The following are permanently exploratory and cannot count as formal evidence:

- EI-CHOICE-002 220M–223M roots reused after closure;
- exploratory future wash offsets 900k and all prior exploratory offsets;
- the spent block split used to estimate feasibility metrics;
- all earlier EI-LIFE/EI-CAP/EI-CHOICE formal and exploratory roots.

No 228M–235M world may be instantiated before implementation freeze.

## Interpretation boundary

A PASS would support only:

> after endogenous selection and genuine replay in frozen EI-008, the exact post-replay slow owner-gap is a compact predictive coordinate for the duration of subsequent owner capture under the ordinary full candidate loop, with a law calibrated on one population and reproduced on disjoint holdout worlds.

A PASS would **not** establish:

- semantic interest;
- desire to continue;
- curiosity;
- boredom;
- planning;
- utility maximization;
- conscious attention;
- subjective salience;
- human-like preference.

A NO-GO would mean the attractive spent-root basin pattern does not generalize under the frozen calibration/holdout test.

FOUNDATION §38 remains **OPEN / exploratory** either way.
