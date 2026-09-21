# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-21
Working directory: `/home/data/Projects/Folunar`
Branch: `main`
Current result HEAD before this handoff update: `e131877 Record EI-BASIN-001 predictive capture pass`

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **post EI-BASIN-001**.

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
- `957d05c` — freeze EI-BASIN-001 preregistration
- `6c57170` — freeze EI-BASIN-001 implementation
- `829ce28` — freeze EI-BASIN-001 Track-A predictor **before holdout**
- `e131877` — record EI-BASIN-001 **39/39 PASS**

Full deterministic regression after EI-BASIN-001:

**268 / 268 tests passing.**

FOUNDATION §38 remains **OPEN / exploratory**.

The next recommended work is a **spent-root same-state basin-crossing causal intervention feasibility study**.

Do not open fresh formal seeds until a new falsifiable intervention contract is preregistered and its implementation is separately frozen.

---

## 1. Research discipline

Folunar is being run as mechanism science, not as a feature demo.

Keep these constraints:

- preregister falsifiable claims before opening formal seeds;
- never weaken historical thresholds after results;
- preserve NO-GO results;
- exploratory roots stay permanently spent;
- formal roots are not opened before implementation freeze;
- calibration coefficients/thresholds must be frozen before holdout when a calibration/holdout design is used;
- use same-state / same-world counterfactuals whenever causal;
- evaluator truth, gradients, utility, owner identity, interventions, age, recurrence counters, review priorities, etc. stay outside candidate state;
- candidate persistent-state bytes remain explicit;
- no semantic `interest_score`, owner slots, retrieval tricks, or hidden scheduler may be added merely to rescue §38;
- synthetic results must not be narrated as subjective curiosity, desire, boredom, awareness, or consciousness.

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
→ genuine replay
→ exact post-replay slow owner gap
→ capture basin / turnover trajectory.

What is formally **not** supported:

`selection -> better immediate consolidation utility`

and:

`selection -> reliably better H=8 environment-averaged future slow utility`.

The strongest current non-semantic account is:

`retained slow geometry -> choice -> replay -> post-replay slow owner gap -> capture/turnover`.

---

## 5. EI-CAP-002 — PASS 62/62

Formal affine law:

`M_(n+1)=0.817658*M_n+0.0027923`

Key values:

- fixed point: **0.015314**
- half-life: **3.443 later dispositions**
- holdout RMSE: **0.015995**
- holdout R²: **0.926088**

Interpretation:

finite replacement-limited moving slow capacity is a formal null later §38 claims must beat.

Files:

- `docs/experiments/EI-CAP-002-affine-slow-capacity.md`
- `docs/experiments/EI-CAP-002-result-v1.md`
- `docs/experiments/EI-CAP-002-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`

---

## 6. EI-CHOICE-001 — NO-GO 15/26

Immediate same-state prospective replay utility fails.

Key values:

- selected self-value advantage: **-0.052493**
- 95% CI: **[-0.085479,-0.017852]**
- all four blocks negative
- selected self-value rank: **4.992 / 8**
- top-1: **7.03%**
- permutation p: **0.99890**

Competing current-strength diagnostic:

- selected current slow competence advantage: **+0.091290**
- CI: **[+0.047378,+0.132811]**

Interpretation:

the candidate selects what is already strong, not what has better immediate slow consolidation value.

---

## 7. EI-CHOICE-002 — PASS 37/37

Slow-score capture decomposition.

Key values:

- FULL/SLOW owner agreement: **87.50%**
- FULL/SLOW handle agreement: **85.94%**
- FULL/FAST owner/handle agreement: **0%**
- selected centered slow contribution: **+0.59626**
- selected centered fast contribution: **+0.02472**
- mean absolute slow prominence share: **95.18%**
- selected slow rank: **1.28 / 64**
- selected fast rank: **22.37 / 64**
- FULL vs SLOW prominence correlation: **+0.95387**
- FULL vs FAST correlation: **+0.23428**

Interpretation:

post-K8 neutral endogenous selection is predominantly a readout of retained slow score geometry.

---

## 8. EI-CHOICE-003 — NO-GO 24/30

Future-Environment Ensemble Value.

Formal roots:

224M–227M, 64 lifetimes, 4 future environments, H=8.

Key values:

- selected expected future slow-utility advantage: **+0.002188**
- 95% CI: **[-0.002560,+0.007674]**
- expected-utility rank: **4.547 / 8**
- top-half: **46.88%**
- top-1: **7.81%**
- permutation p: **0.25067**
- per-lifetime positive-environment fraction: **48.44%**
- sign-flip rate: **48.44%**

Interpretation:

a weak positive aggregate tendency exists, but reliable within-lifetime H=8 prospective value is not supported.

Do not extend H post hoc to rescue this result.

---

## 9. EI-BASIN-001 — PASS 39/39

Experiment:

**Slow Owner-Gap Capture Basin**

Files:

- `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`
- `docs/experiments/EI-BASIN-001-calibration-freeze.md`
- `docs/experiments/EI-BASIN-001-result-v1.md`
- `docs/experiments/EI-BASIN-001-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v21.md`
- raw: `runs/ei-basin001-confirmatory-v1/`

Formal staged population:

- Track A calibration: 228M–231M, 64 lifetimes
- Track B holdout: 232M–235M, 64 lifetimes

Implementation freeze:

`6c57170`

Pre-holdout predictor freeze:

`829ce28`

Frozen law:

`C_hat(G)=clip(3.8393542 + 30.1601509*G,0,8)`

Frozen next-same threshold:

`tau=0.0080659538`

Calibration artifact SHA-256:

`d5b7da7b69e7e9e7892c24f81e2bb16c30ac3a3e3131d8da6d915a0c98d9a3bf`

Independent holdout:

- `corr(G,C)=+0.73201`
- frozen prediction correlation: **+0.83318**
- R²: **0.65314**
- RMSE: **2.219 capture steps**
- holdout block correlations: **+0.811, +0.864, +0.767, +0.747**

Holdout slow-gap quartile capture:

- Q1: **0.125 / 8**
- Q2: **2.500 / 8**
- Q3: **6.8125 / 8**
- Q4: **8.000 / 8**

Frozen threshold on holdout:

- AUC: **0.98593**
- balanced accuracy: **96.43%**
- sensitivity: **92.86%**
- specificity: **100%**
- accuracy: **95.31%**

Residual-fast boundary:

- FULL/SLOW next-owner agreement: **92.19%** in both tracks
- holdout mean post-wash fast anisotropy: **0.2714**
- holdout maximum: **0.7997**

Interpretation:

the exact post-replay slow owner gap is a strong predictive coordinate for full-dynamics capture despite residual fast state.

Do **not** describe it as the sole state variable or as subjective persistence/desire.

---

## 10. Important spent exploratory work

These diagnostics cannot count as formal evidence.

### Mixed recurrence null

On spent LIFE-003 data:

- simple recurrence schedule law held-out R² ~**0.18**
- adding static gradient overlap reaches only ~**0.20**

Recurrent ecology depends on current `f/Q/s` interaction.

### Pre-CHOICE counterfactual value scans

Spent roots suggested negative immediate prospective value and current-strength capture; fresh CHOICE-001/002 independently reproduced both.

### Pre-BASIN capture scan

Spent 220M–223M roots showed:

- post-replay slow owner gap / capture correlation ~**+0.730**
- next-same predictive AUC on held-out spent blocks ~**0.971**
- capture-duration held-out R² ~**0.755** for a fitted nonlinear diagnostic
- FULL/SLOW next-owner agreement ~**83.6%**
- nontrivial post-wash fast residue

Fresh BASIN-001 independently reproduced the basin phenomenon with a preregistered calibration/holdout law.

---

## 11. Current active scientific question

BASIN-001 is predictive.

The next high-information question is causal:

> if two evaluator branches begin from the same candidate state and matched replay/future conditions, does moving the post-replay slow owner gap across the basin boundary itself causally change subsequent owner capture?

Use spent roots first.

A clean exploratory intervention should:

1. start from one post-K8 candidate state after its ordinary endogenous owner is frozen;
2. deliver the same complete selected-owner replay on all branches;
3. preserve matched fast state / eligibility / future washes;
4. intervene evaluator-side on **slow state only** after replay/quiet;
5. construct paired branches with slow owner gap moved below versus above a predeclared target while minimizing other slow-state changes;
6. run the unchanged FULL H=8 future loop;
7. compare next-same rate, capture duration, owner diversity, and entropy;
8. include sham/norm-matched controls so intervention magnitude alone cannot explain the result.

Important design issue:

Changing `s` along an owner-gap direction can alter many object scores and may cross argmax identities. The intervention geometry must therefore be specified exactly before any future formal seed.

A good future formal test would use same-world paired basin-crossing interventions on fresh roots and ask for a causal capture difference, not another semantic interest label.

---

## 12. Immediate next checks

Repository:

```bash
cd /home/data/Projects/Folunar
git status --short --branch
git log -12 --oneline
```

Regression baseline:

**268 tests passing**

Candidate integrity:

```bash
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
```

Expected exit code: 0.

Do not open a new formal seed range until a new preregistration and implementation are separately frozen.

---

## 13. Current interpretation boundary

The strongest defensible controlled story is:

`experience`
→ exact fast dynamics
→ thresholded eligibility
→ exact slow write
→ finite shared capacity
→ retained slow geometry
→ endogenous neutral selection
→ genuine replay
→ post-replay slow owner gap
→ capture basin / turnover.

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

The next evidence should test whether the basin coordinate is causal, not make the narrative more anthropomorphic.
