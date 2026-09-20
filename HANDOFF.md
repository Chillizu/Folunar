# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-20
Working directory: `/home/data/Projects/Folunar`
Branch: `main`

This file is the **short execution handoff** for the next conversation.  
`CURRENT_STATUS.md` remains the long historical status log; do not replace or compress its evidence history.

---

## 0. Immediate continuation point

The active frontier is **EI-CAP-002 — Affine Slow-Capacity Prediction**.

Important current repository state at handoff:

- latest research commit: `944ef95 Freeze EI-CAP-002 affine slow capacity audit`;
- `EI-CAP-002` preregistration is already frozen;
- three EI-CAP-002 implementation files currently exist in the working tree but are **uncommitted**:
  - `src/folunar/ei_cap002.py`
  - `experiments/ei_cap002.py`
  - `tests/test_ei_cap002.py`
- these implementation files must be reviewed/tested on **spent exploratory roots only** before any formal EI-CAP-002 seed is opened;
- do **not** reopen or alter EI-CAP-001 formal verdicts or thresholds.

The next concrete steps are:

1. review the uncommitted EI-CAP-002 implementation against the frozen prereg;
2. run syntax/diff/unit checks using only spent roots;
3. run the full deterministic regression suite;
4. if all green, commit the implementation freeze;
5. only after that, open fresh EI-CAP-002 formal seeds 208M–215M;
6. stage Track A and Track B raw blocks separately;
7. aggregate the 62 frozen checks only after all formal lifetimes are complete;
8. write result / mechanistic boundary / §38 audit;
9. update `CURRENT_STATUS.md` and `README.md`;
10. final artifact audit + full regression + result commit.

Do not skip the implementation-freeze boundary.

---

## 1. Research discipline that must remain intact

Folunar is being run as a mechanism-science program, not as a feature demo.

Required habits:

- preregister falsifiable claims before opening formal seeds;
- preserve all NO-GO results and failed thresholds;
- never weaken a historical threshold after seeing the result;
- distinguish exploratory seeds from formal seeds permanently;
- use same-world / same-lifetime comparisons when causal;
- keep pairwise behavioral metrics as guardrails and continuous signed margin / slow projection as higher-resolution diagnostics where appropriate;
- do not add semantic `interest_score`, age slots, target identity, recurrence counters, owner slots, explicit review priorities, or retrieval tricks to rescue §38;
- keep the candidate persistent-state byte count explicit;
- keep evaluator-only measurements outside candidate state;
- do not interpret these synthetic mechanism results as subjective curiosity, desire, awareness, or human-like interest.

FOUNDATION §38 remains **OPEN / exploratory**.

---

## 2. Closed controlled-mechanism sections

Already closed for the controlled mechanism track:

- §29 Memory
- §30 Plasticity
- §31 Metamemory
- §32 Externalization primary causal criterion
- §33 PTY / Embodiment
- §34 Skill → Tool
- §35 Autonomous room life
- §36 Individualization
- §37 Slow-thinking → intuition

§38 Emergent Interest remains open.

---

## 3. Frozen candidate currently under study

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

No retrieval state.

EI-008 is a lossless 49D intrinsic representation of the accessible operator dynamics of EI-007 and passed its own 76/76 confirmatory run.

Do not modify `src/folunar/ei008.py` while running EI-CAP-002.

---

## 4. Recent evidence chain

### EI-GEOM-004 v2 — PASS 35/35

Commit chain:

- prereg / v1 withdrawal + v2 freeze: `8febb4c`
- implementation: `efa6d1f`
- result: `d918725`

Key result:

`A f+b -> threshold history -> resettable Q -> P_Q(d-s)`

is formally supported.

Actual eligibility projector is exactly reconstructed as a resettable operator-span accumulator.

Key formal numbers:

- 8,960 eligibility branches;
- projector reconstruction max error: 0;
- slow-correction reconstruction max error: 0;
- complement decomposition max error: ~4.44e-15;
- projector-distance vs eligibility-effect correlation: ~+0.932.

§38 remained open.

### EI-LIFE-003 — NO-GO 55/57

Commit chain:

- prereg: `440d9ac`
- implementation: `d74e6da`
- result: `36acac1`

Formal failure:

- `07_slow_margin_ci`
- `38_net_gain_ci`

Everything else passed.

Key formal mixed-lifetime result:

- MIXED-FULL final action: 100%;
- OPEN precision: 76.56%;
- mean final margin: 0.17655;
- pairwise OPEN: 69.87%;
- retained dispositions: 4.86 / 8.

MIXED-FULL minus NOQUIET:

- continuous margin mean: +0.01352;
- CI: [-0.00327,+0.03004] -> failed CI gate;
- pairwise: +2.88pp, CI entirely >0;
- retained count: +0.359, CI entirely >0;
- unique selected dispositions: +2.00;
- entropy: +1.070 bits;
- max owner share: -0.324.

Exact local-write composition:

`c_t=P_Q(d_t-s_t)`

sums to final slow competence with max error:

~7.77e-16.

Shared-capacity decomposition:

- self gain: +0.22186;
- incoming collateral: -0.20834;
- net gain: +0.01352;
- net-gain CI crosses zero.

Self gain vs incoming collateral:

- within-lifetime mean correlation: -0.7816;
- gradient-normalized: -0.7723;
- pooled permutation-control true r: -0.81698;
- permutation null mean: -0.15371;
- one-tailed p: 0.00010.

Interpretation:

**the local mechanism is not the active failure point; shared lifetime capacity/interference is.**

### EI-CAP-001 — NO-GO 53/54

Commit chain:

- prereg: `7ae5c97`
- implementation: `32b2690`
- result: `fa09a11`

Raw run:

`runs/ei-cap001-confirmatory-v1/`

Manifest must remain bound to:

`32b2690815ee0d0cb4c89698ce358ef169489ee9`

Only failed frozen check:

`40_fast_anisotropy`

Track A formal calibration, 64 lifetimes / 24,286 gate-active prior-target records:

- gate-active fraction `q = 0.7736895161`;
- mean gate-active rank = 8.52117;
- mean prior-gradient projector coverage = 0.2154965;
- target OLS slope = +0.0010396;
- erase OLS slope = -0.2251173;
- total-delta OLS slope = -0.2240777.

Derived without Track-B fitting:

`r_pred = 1 + q*beta_D = 0.8266334`

half-life:

**3.6406 later dispositions**

Track B used completely disjoint worlds and did not refit `r`.

Behavioral first-four capacity prediction:

- RMSE = 0.0103839;
- R² = 0.948166.

Moving-window pattern:

- first-four margin:
  - K4 = 0.21236
  - K8 = 0.10552
  - K16 = 0.02106
  - K20 = 0.00081
- latest-four K32 margin = 0.21186;
- latest-four K32 pairwise = 72.56%.

K16 minus K4 first-four delta:

- mean = -0.19130;
- paired-bootstrap 95% CI = [-0.22102,-0.16086].

Why v1 is still NO-GO:

ordinary checkpoint washes left mean fast anisotropy around 0.28–0.32, not <=0.02.

Therefore the excellent behavioral R² cannot be interpreted as a clean slow-only capacity prediction.

Post-formal exploratory repair on fresh spent roots:

- 4 extra evaluator-side completed-work washes reduce fast anisotropy to ~0.005–0.006;
- candidate slow state remains unchanged;
- but the same fixed behavioral decay prediction drops to roughly R² ~0.80.

Conclusion:

the v1 failure is substantive; residual fast state materially contributed to the 0.948 behavioral R².

This directly motivated EI-CAP-002.

---

## 5. Exploratory capacity findings that motivated CAP-001/002

Spent exploratory ranges:

- 190M — K=2..12 recurrence/capacity screen;
- 191M — nested K=1..32 acquisition curve, age kernel, projector coverage, contraction regression, zero-extra-fit decay prediction;
- 192M — checkpoint extra-wash screen;
- 193M / 194M — independent slow/readout exploration;
- 195M / 196M — larger slow-capacity / sample-size exploration.

These ranges must never be reused as formal evidence.

Important exploratory picture:

Sequential independent acquisitions produce a **moving recent-disposition window**, not global learning collapse.

On spent 191M worlds:

- K4 first-four margin ~0.219;
- K8 ~0.108;
- K12 ~0.060;
- K16 ~0.017;
- K20 approximately zero;
- K32 approximately zero.

Latest-four margin stays roughly ~0.19–0.22 even at large K.

Gate-active new writes remove an approximately constant fraction of old slow competence.

Exploratory regression:

- target-term slope vs old competence ~0;
- erase slope ~-0.228;
- total-delta slope ~-0.226;
- gate rate ~0.81.

The zero-extra-fit multiplicative approximation predicted the exploratory first-four curve with roughly R² 0.984.

Formal CAP-001 then independently replicated the same law, but the full behavioral checkpoint was not slow-clean.

---

## 6. EI-CAP-002 frozen preregistration — ACTIVE

Prereg file:

`docs/experiments/EI-CAP-002-affine-slow-capacity.md`

Freeze commit:

`944ef95`

Title:

**EI-CAP-002 — Affine Slow-Capacity Prediction**

This is **not a new candidate mechanism**.

It repairs CAP-001's measurement failure by predicting the quantity the replacement law actually governs:

`M_j = <s,g_j>`

Primary prediction is slow competence.

Behavioral signed margin is secondary and measured only on evaluator-side clones after four extra completed-work washes.

### Track A — affine replacement calibration

For gate-active new acquisition and every prior disposition:

`M=<s,g>`

`T=<P d,g>`

`E=<-P s,g>`

`D=T+E=<P(d-s),g>`

Fit pooled OLS:

`Y = alpha + beta M`

for T/E/D.

Derived affine law:

`R = 1 + q*beta_D`

`C = q*alpha_D`

Prediction recurrence:

`M_(n+1)=R*M_n+C`

Closed form:

`M_pred(h)=R^h M_0 + C*(1-R^h)/(1-R)`

Fixed point:

`M_inf=C/(1-R)`

Half-life:

`log(0.5)/log(R)`

### Track B — independent slow-capacity holdout

Checkpoints:

`K = 4,6,8,10,12,16,20,24,32`

Measure evaluator-side:

- first-four mean slow competence;
- latest-four mean slow competence;
- all-disposition mean slow competence.

Track B cannot refit slope/intercept/floor/decay.

Prediction uses Track-A `R,C` only, plus Track-B K4 starting amplitude.

Primary frozen prediction gates:

- RMSE <=0.020;
- R² >=0.85;
- bounded point errors at K6/K8/K12/K16/K32.

Moving-window guards require:

- first-four slow competence low by K16/K20;
- latest-four slow competence remains >=0.15 through K32;
- substantial latest-vs-first window separation;
- all-disposition mean slow competence declines by K32.

### Secondary washed behavioral validation

At each Track-B checkpoint:

1. serialize main candidate;
2. restore evaluator-only clone;
3. apply exactly four extra completed-work washes with disjoint seeds;
4. never call quiet on clone;
5. measure behavioral signed margin / pairwise;
6. discard clone.

Frozen secondary requirements include:

- mean clone fast anisotropy <=0.010 at every checkpoint;
- checkpoint-mean washed first-four margin differs from first-four slow competence by <=0.006;
- same <=0.006 for latest-four;
- washed latest-four K32 margin >=0.15;
- washed latest-four K32 pairwise >=0.65;
- main candidate bytes unchanged by clone measurement.

### EI-CAP-002 formal seeds — DO NOT OPEN BEFORE IMPLEMENTATION FREEZE

Track A calibration:

- block0: `208_001_683 + 1000*i`
- block1: `209_001_691 + 1000*i`
- block2: `210_001_697 + 1000*i`
- block3: `211_001_709 + 1000*i`

Track B holdout:

- block0: `212_001_713 + 1000*i`
- block1: `213_001_721 + 1000*i`
- block2: `214_001_727 + 1000*i`
- block3: `215_001_733 + 1000*i`

Each block has 16 lifetimes.

Total formal population:

- 64 calibration;
- 64 holdout;
- 128 total.

There are exactly **62 frozen checks**.

---

## 7. Current uncommitted EI-CAP-002 implementation

At handoff, these files exist but are not committed:

`src/folunar/ei_cap002.py`

`experiments/ei_cap002.py`

`tests/test_ei_cap002.py`

Current implementation intent:

- reuses CAP-001's exact Track-A calibration machinery via `_run_track_a_root`;
- adds `SlowCapacityCheckpoint`;
- primary Track-B readout uses direct `state.s @ gradient`;
- clone behavior uses 4 extra disjoint washes;
- clone serialization is checked not to modify main state;
- summary exposes exactly 62 checks;
- tests use only spent exploratory roots:
  - calibration: `195_001_701`
  - prediction: `196_001_709`

Before committing implementation, verify especially:

1. all 62 code gates exactly match the frozen preregistration wording/ranges;
2. clone wash seeds cannot collide with main-lifetime seeds;
3. `first4_slow` / `latest4_slow` are computed from `state.s` only;
4. washed behavior is evaluator-only and no quiet tick occurs;
5. Track A / Track B formal ranges remain unopened;
6. candidate source `src/folunar/ei008.py` remains unchanged from `9e8ce7c`;
7. cached chapter/wash path retains canonical equivalence;
8. state remains 20,000 bytes;
9. retrieval count stays zero.

Do not adjust prereg thresholds because a unit test or exploratory result looks inconvenient.

---

## 8. Recommended next commands

From:

`/home/data/Projects/Folunar`

Start with implementation inspection:

```bash
git status --short --branch
git diff --check
python3 -m py_compile src/folunar/ei_cap002.py experiments/ei_cap002.py
PYTHONPATH=src python3 -m unittest tests.test_ei_cap002 -v
```

Then full deterministic regression, preferably split into chunks because the outer orchestration layer often times out on long combined calls even when tests are healthy.

Current baseline before CAP-002 tests are added/committed:

**240 tests passing**

CAP-002 adds 6 tests, so expected suite after implementation integration is:

**246 tests**

Suggested chunks:

```bash
PYTHONPATH=src python3 -m unittest tests.test_ei001 tests.test_ei002 tests.test_ei003 tests.test_ei004 tests.test_ei005 tests.test_ei006 tests.test_ei007 tests.test_ei008 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_geom001 tests.test_ei_geom002 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_geom003 tests.test_ei_geom004 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_bench001 tests.test_ei_bench001_v2 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_life001 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_life002 tests.test_ei_life003 tests.test_ei_cap001 tests.test_ei_cap002 -q

PYTHONPATH=src python3 -m unittest tests.test_ei_meas001 tests.test_ex001 tests.test_ind001 tests.test_int001 -q

PYTHONPATH=src python3 -m unittest tests.test_mg001 tests.test_mg002 tests.test_mm001 tests.test_pg001 tests.test_pg002 tests.test_pg003 tests.test_pg004 tests.test_pg005 -q

PYTHONPATH=src python3 -m unittest tests.test_pg006 tests.test_plasticity tests.test_pty001 tests.test_room001 tests.test_room001_v2 tests.test_room tests.test_sk001 tests.test_trace -q
```

If all green:

```bash
git add src/folunar/ei_cap002.py experiments/ei_cap002.py tests/test_ei_cap002.py
git commit -m "Implement frozen EI-CAP-002 affine slow capacity audit"
```

That commit becomes the EI-CAP-002 implementation freeze.

Only after that may 208M–215M formal seeds be opened.

---

## 9. Formal-run execution discipline for EI-CAP-002

Because combined long runs can hit the outer orchestration timeout, use deterministic block staging.

Recommended raw directory:

`runs/ei-cap002-confirmatory-v1/`

Recommended temporary stage:

`runs/ei-cap002-confirmatory-v1/.stage/`

Run Track A block-by-block:

- A0
- A1
- A2
- A3

Then Track B block-by-block:

- B0
- B1
- B2
- B3

Each block:

- 16 lifetimes;
- save pickle or equivalent deterministic temporary staging;
- record timing;
- do not inspect formal gate summary block-by-block.

After all 128 formal lifetimes exist:

1. verify each block has exactly indices 0..15;
2. verify Track A and Track B roots are disjoint;
3. aggregate once;
4. write final `manifest.json`, `summary.json`, `track_a.jsonl`, `track_b.jsonl`;
5. only then read the 62-check verdict.

Raw `runs/` data should remain ignored unless repository policy changes.

---

## 10. Artifact / result closure checklist after formal run

Before final result commit:

- manifest code revision must equal the EI-CAP-002 implementation freeze;
- exactly 64 Track-A rows;
- exactly 64 Track-B rows;
- exactly 62 frozen checks;
- candidate source unchanged from `9e8ce7c`;
- implementation files unchanged since implementation freeze;
- state bytes exactly 20,000;
- retrieval count zero;
- cache-equivalence audit passes;
- no formal seed contamination;
- `git diff --check` passes;
- complete deterministic suite passes.

Then create:

- `docs/experiments/EI-CAP-002-result-v1.md`
- `docs/experiments/EI-CAP-002-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`

Update:

- `CURRENT_STATUS.md`
- `README.md`

Then remove `.stage` and commit the result separately from implementation.

---

## 11. Important scientific interpretation boundary

The current strongest mechanistic picture is:

`causal history`
→ `fast affine dynamics`
→ `anisotropy threshold`
→ `resettable eligibility Q`
→ `P_Q(d-s)`
→ exact local slow write
→ long-lifetime shared-capacity competition
→ replacement-limited moving capacity window.

The active question is no longer whether the local fast→slow bridge exists. It does.

The active question is whether the **slow-state capacity curve itself** is independently predicted by the affine replacement law:

`M_(n+1)=R M_n + C`.

A CAP-002 PASS would support that narrow mechanism claim.

It would **not** close §38 by itself and would not establish subjective interest, curiosity, boredom, consciousness, semantic importance, or human-like memory.

---

## 12. Current git situation at the moment this handoff was written

Research commits immediately before this handoff:

- `944ef95 Freeze EI-CAP-002 affine slow capacity audit`
- `fa09a11 Record EI-CAP-001 capacity half-life no-go`
- `32b2690 Implement frozen EI-CAP-001 capacity audit`
- `7ae5c97 Freeze EI-CAP-001 capacity half-life audit`
- `36acac1 Record EI-LIFE-003 mixed ecology no-go`
- `d74e6da Implement frozen EI-LIFE-003 mixed ecology audit`
- `440d9ac Freeze EI-LIFE-003 mixed ecology capacity audit`
- `d918725 Record EI-GEOM-004 v2 eligibility bridge pass`

At handoff creation the branch was ahead of origin and the only research working-tree items were the three uncommitted CAP-002 implementation files listed above.

Treat this file as the first thing to read in the next conversation.
