# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-21
Working directory: `/home/data/Projects/Folunar`
Branch: `main`
Current result HEAD before this handoff update: `5133f63 Record EI-CHOICE-003 future value no-go`

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **post EI-CHOICE-003**.

Latest chain:

- `944ef95` — freeze EI-CAP-002 preregistration
- `6ad32d5` — freeze EI-CAP-002 implementation
- `6fa086d` — record EI-CAP-002 **62/62 PASS**
- `d3b8a78` — freeze EI-CHOICE-001 preregistration
- `83b3ce4` — freeze EI-CHOICE-001 implementation
- `fa56285` — record EI-CHOICE-001 **15/26 NO-GO**
- `05c77b5` — freeze EI-CHOICE-002 preregistration
- `975f399` — freeze EI-CHOICE-002 implementation
- `e623348` — record EI-CHOICE-002 **37/37 PASS**
- `f6ffa88` — freeze EI-CHOICE-003 preregistration
- `8d36b2f` — freeze EI-CHOICE-003 implementation
- `5133f63` — record EI-CHOICE-003 **24/30 NO-GO**

Full deterministic regression after EI-CHOICE-003:

**262 / 262 tests passing.**

FOUNDATION §38 remains **OPEN / exploratory**.

The next recommended work is a **spent-root feasibility study of slow-score attractor / capture dynamics**.

Do **not** rescue EI-CHOICE-003 by simply extending H until a favorable mean appears.
Do not open fresh formal seeds until a new falsifiable question is preregistered and its implementation is separately frozen.

---

## 1. Research discipline

Folunar is being run as mechanism science, not as a feature demo.

Keep these constraints:

- preregister falsifiable claims before opening formal seeds;
- never weaken historical thresholds after results;
- preserve NO-GO results;
- exploratory roots stay permanently spent;
- formal roots are not opened before implementation freeze;
- use same-state / same-world counterfactuals whenever causal;
- evaluator truth, gradients, utility, target identity, age, recurrence counters,
  review priorities, etc. stay outside candidate state;
- candidate persistent-state bytes remain explicit;
- no semantic `interest_score`, owner slots, retrieval tricks, or hidden scheduler
  may be added merely to rescue §38;
- synthetic results must not be narrated as subjective curiosity, desire,
  boredom, awareness, or consciousness.

---

## 2. Controlled sections already closed

Closed for the controlled mechanism track:

- §29 Memory
- §30 Plasticity
- §31 Metamemory
- §32 Externalization primary causal criterion
- §33 PTY / Embodiment
- §34 Skill → Tool
- §35 Autonomous room life
- §36 Individualization
- §37 Slow-thinking → intuition

Open:

- §38 Emergent Interest — **OPEN / exploratory**

---

## 3. Frozen candidate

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

Do not modify `src/folunar/ei008.py` while auditing the current §38 mechanism.

---

## 4. Current supported controlled mechanism chain

`causal history`
→ exact finite affine fast dynamics
→ threshold history
→ resettable eligibility `Q`
→ exact local slow write `P_Q(d-s)`
→ long-lifetime shared-capacity competition
→ affine replacement-limited moving slow-capacity window
→ retained slow score geometry
→ endogenous neutral selection
→ reexperience
→ generic consolidation-driven turnover.

What is formally **not** supported:

`selection -> better immediate consolidation utility`

and:

`selection -> reliably better H=8 environment-averaged future slow utility`.

The current null is therefore increasingly strong and reactive:

`retained slow geometry -> current choice -> generic future state dynamics`.

---

## 5. EI-CAP-002 — PASS 62/62

Files:

- `docs/experiments/EI-CAP-002-affine-slow-capacity.md`
- `docs/experiments/EI-CAP-002-result-v1.md`
- `docs/experiments/EI-CAP-002-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`
- raw: `runs/ei-cap002-confirmatory-v1/`

Formal law:

`M_(n+1)=0.817658*M_n+0.0027923`

Key values:

- fixed point: **0.015314**
- half-life: **3.443 later dispositions**
- Track-B RMSE: **0.015995**
- Track-B R²: **0.926088**
- first-four slow competence decays from 0.214109 at K4 to ~0 by K20–K32
- latest-four K32 remains 0.193666

Interpretation:

**finite replacement-limited moving slow capacity is a formal null that later §38 claims must beat.**

---

## 6. EI-CHOICE-001 — NO-GO 15/26

Experiment:

**Counterfactual Consolidation-Value Alignment**

Files:

- `docs/experiments/EI-CHOICE-001-counterfactual-consolidation-value.md`
- `docs/experiments/EI-CHOICE-001-result-v1.md`
- `docs/experiments/EI-CHOICE-001-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v18.md`
- raw: `runs/ei-choice001-confirmatory-v1/`

Formal roots:

216M–219M, 128 lifetimes.

Key result:

- action rate: 100%
- OPEN precision: 84.375%
- selected self consolidation-value advantage: **-0.052493**
- 95% CI: **[-0.085479,-0.017852]**
- all four blocks negative
- selected self-value rank: **4.992 / 8**
- top-1: **7.03%**
- positive-alignment permutation p: **0.99890**

Competing current-strength diagnostic:

- selected current slow competence advantage: **+0.091290**
- CI: **[+0.047378,+0.132811]**

Interpretation:

The candidate selects what is already strong, not what has better immediate slow consolidation value.

---

## 7. EI-CHOICE-002 — PASS 37/37

Experiment:

**Slow-Score Capture Decomposition**

Files:

- `docs/experiments/EI-CHOICE-002-slow-score-capture.md`
- `docs/experiments/EI-CHOICE-002-result-v1.md`
- `docs/experiments/EI-CHOICE-002-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v19.md`
- raw: `runs/ei-choice002-confirmatory-v1/`

Formal roots:

220M–223M, 128 lifetimes.

Key result:

- action rate: **100%**
- OPEN precision: **85.94%**
- FULL/SLOW owner agreement: **87.50%**
- FULL/SLOW handle agreement: **85.94%**
- FULL/FAST owner agreement: **0%**
- FULL/FAST handle agreement: **0%**
- selected centered slow contribution: **+0.59626**
- 95% CI: **[+0.57669,+0.61585]**
- selected centered fast contribution: **+0.02472**
- mean absolute slow prominence share: **95.18%**
- selected handle slow rank: **1.28 / 64**
- selected handle fast rank: **22.37 / 64**
- FULL vs SLOW prominence correlation: **+0.95387**
- FULL vs FAST prominence correlation: **+0.23428**

Interpretation:

**post-K8 neutral endogenous selection is predominantly a readout of retained slow score geometry.**

Residual fast state is not a strong generic explanation for the audited neutral return.

---

## 8. EI-CHOICE-003 — NO-GO 24/30

Experiment:

**Future-Environment Ensemble Value**

Files:

- `docs/experiments/EI-CHOICE-003-future-environment-ensemble-value.md`
- `docs/experiments/EI-CHOICE-003-result-v1.md`
- `docs/experiments/EI-CHOICE-003-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v20.md`
- raw: `runs/ei-choice003-confirmatory-v1/`

Commits:

- prereg: `f6ffa88`
- implementation: `8d36b2f`
- result: `5133f63`

Formal roots:

224M–227M, 64 lifetimes.

Each lifetime:

- 8 forced-first options;
- 4 frozen future nuisance environments;
- H=8 endogenous continuation;
- primary utility = final mean slow competence across all 8 fixed gradients.

Formal verdict:

**24 / 30 NO-GO**

Failed checks:

- expected-advantage CI
- expected-utility rank
- top-half rate
- top-1 rate
- random-choice permutation
- per-lifetime positive-environment fraction

Key values:

- action rate: **100%**
- OPEN precision: **85.94%**
- environment-averaged selected advantage: **+0.002188**
- 95% CI: **[-0.002560,+0.007674]**
- block means: **+0.001770, +0.004390, -0.001506, +0.004099**
- expected-utility rank: **4.547 / 8**
- top-half: **46.88%**
- top-1: **7.81%**
- random-choice permutation p: **0.25067**

Pooled future-environment means are all weakly positive:

- env0: **+0.003830**
- env1: **+0.001534**
- env2: **+0.000974**
- env3: **+0.002414**

But lifetime-level robustness fails:

- mean positive-environment fraction: **48.44%**
- sign-flip rate across environments: **48.44%**
- mean within-lifetime environment SD: **0.01083**

Interpretation:

The weak positive aggregate tendency is real as a point estimate, but it is not
a reliable within-lifetime prospective-value signal.

Do not call this a near-PASS.
Do not rescue it by extending the horizon after seeing the result.

The frozen H=8 environment-ensemble prospective-value route is a valid NO-GO.

---

## 9. Important spent exploratory work

These diagnostics cannot count as formal evidence.

### Mixed-schedule affine null probe on spent LIFE-003 data

Directly applying CAP-002 `R,C` to recurrent mixed ecology fails badly.

A generic three-parameter recurrence schedule law reaches only roughly:

**held-out R² ~0.18**

Adding static gradient-overlap features reaches only roughly:

**~0.20**

Conclusion:

recurrent ecology depends on current `f/Q/s` interaction, not count/spacing plus static overlap alone.

### Pre-CHOICE-001 spent counterfactual scan

Spent LIFE-001 roots suggested:

- selected current slow competence ~0.237 vs mean ~0.149
- selected-minus-alternative self gain ~-0.0417
- self-value rank ~4.87/8
- top-1 ~5.5%

Fresh CHOICE-001 independently replicated the negative immediate prospective alignment.

### Pre-CHOICE-003 H=8 scan

Spent 220M–223M roots with one matched future nuisance stream gave, over all 128 roots:

- final mean slow advantage: about **-0.00642**
- final mean margin advantage: about **-0.00624**
- mean slow rank: about **4.59/8**
- future unique-disposition advantage: about **-0.258**

Further spent-root diagnostics showed strong dependence on future nuisance realization,
which motivated freezing four future environments in CHOICE-003.

Fresh CHOICE-003 then found a weakly positive pooled ensemble mean but no stable
rank/permutation/lifetime-level prospective alignment.

---

## 10. Current active scientific question

The immediate and H=8 prospective-value routes have both failed frozen tests.

The next high-information question is **not** “does a still longer horizon become positive?”

The active frontier is:

> what exact slow-state geometry creates the observed endogenous return / capture
> basin, and how does replay plus consolidation move the system between continued
> dominance and turnover?

Use spent roots first.

A clean exploratory **slow-score attractor / capture** study should examine:

1. post-K8 slow-only top-vs-runner-up score gap;
2. selected owner's slow-score rank and owner-gap before replay;
3. exact replay-induced slow write projected onto:
   - selected owner score direction;
   - strongest competitor score direction;
   - owner-gap direction;
4. next-choice owner/handle after matched wash;
5. capture duration over repeated ordinary choice→replay→quiet→wash;
6. whether initial slow gap plus exact replay write predicts:
   - same-owner persistence;
   - owner switch time;
   - unique owners visited;
   - turnover entropy;
7. matched alternatives with similar initial slow score, where possible, to
   separate “already strongest” from replay-specific transition geometry.

A useful future formal target would be a **predictive basin law** calibrated on one
fresh population and tested on disjoint holdout worlds, rather than another
semantic “interest” label.

Any future formalization must still beat:

- CAP-002 finite-capacity null;
- CHOICE-002 slow-score capture;
- CHOICE-001 immediate prospective-value failure;
- CHOICE-003 H=8 future-environment NO-GO.

No new target-specific state should be added merely to make the behavior look more intentional.

---

## 11. Immediate next checks

Repository:

```bash
cd /home/data/Projects/Folunar
git status --short --branch
git log -12 --oneline
```

Regression baseline:

**262 tests passing**

Candidate integrity:

```bash
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
```

Expected exit code: 0.

Do not open a new formal seed range until a new preregistration and implementation are separately frozen.

---

## 12. Current interpretation boundary

The strongest defensible controlled story is:

`experience`
→ exact fast dynamics
→ thresholded eligibility
→ exact slow write
→ finite shared capacity
→ retained slow geometry
→ endogenous neutral selection
→ generic reexperience/consolidation
→ turnover.

Current evidence does **not** support:

- immediate prospective replay utility;
- reliable H=8 environment-averaged prospective replay utility;
- semantic interest;
- curiosity;
- boredom;
- desire;
- awareness;
- conscious attention;
- human-like memory priorities.

§38 remains **OPEN / exploratory**.

The next evidence should explain the capture dynamics more exactly, not make the narrative more anthropomorphic.
