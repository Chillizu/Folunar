# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-20
Working directory: `/home/data/Projects/Folunar`
Branch: `main`
Current HEAD: `e623348 Record EI-CHOICE-002 slow score capture pass`

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **post EI-CHOICE-002**.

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

Full deterministic regression after EI-CHOICE-002:

**257 / 257 tests passing.**

FOUNDATION §38 remains **OPEN / exploratory**.

The next recommended work is a **spent-root feasibility study for a long-horizon same-state counterfactual value test**. Do not open fresh formal seeds until that future utility definition is frozen in a preregistration and its implementation is separately frozen.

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
- evaluator truth, gradients, utility, target identity, age, recurrence counters, review priorities, etc. stay outside candidate state;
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
→ reexperience
→ generic consolidation-driven turnover.

What is **not** supported:

`selection -> prospective immediate consolidation utility`.

Important recent results:

### EI-GEOM-004 v2 — PASS 35/35

Exact bridge:

`A f+b -> threshold history -> resettable Q -> P_Q(d-s)`.

### EI-LIFE-003 — NO-GO 55/57

Local writes compose exactly, but shared lifetime capacity nearly cancels:

- self gain: +0.22186
- incoming collateral: -0.20834
- net: +0.01352
- net-gain CI crosses zero
- self/incoming correlation about -0.78

### EI-CAP-001 — NO-GO 53/54

Replacement calibration was strong, but behavioral checkpoint was not slow-clean.
Historical failure is preserved.

---

## 5. EI-CAP-002 — PASS 62/62

Files:

- `docs/experiments/EI-CAP-002-affine-slow-capacity.md`
- `docs/experiments/EI-CAP-002-result-v1.md`
- `docs/experiments/EI-CAP-002-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`
- raw: `runs/ei-cap002-confirmatory-v1/`

Commits:

- prereg: `944ef95`
- implementation: `6ad32d5`
- result: `6fa086d`

Formal law:

`M_(n+1)=0.817658*M_n+0.0027923`

- fixed point: 0.015314
- half-life: 3.443 later dispositions
- Track-B RMSE: 0.015995
- Track-B R²: 0.926088
- first-four slow competence decays from 0.214109 at K4 to about zero by K20–K32
- latest-four K32 remains 0.193666

Washed behavior matches slow projection after fast residue is explicitly reduced.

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

Commits:

- prereg: `d3b8a78`
- implementation: `83b3ce4`
- result: `fa56285`

Formal roots:

216M–219M, 128 lifetimes.

Result:

- action rate: 100%
- selected OPEN precision: 84.375%
- selected self consolidation-value advantage:
  **-0.052493**
- 95% CI:
  **[-0.085479,-0.017852]**
- all four blocks negative
- selected self-value rank: 4.992 / 8
- top-1: 7.03%
- positive-alignment permutation p: 0.99890
- global value advantage: -0.002131, CI crosses zero

Competing current-strength diagnostic:

- selected current slow competence advantage:
  **+0.091290**
- CI:
  **[+0.047378,+0.132811]**

Interpretation:

The candidate selects what is already strong, not what has better immediate slow consolidation value.

Do not describe current return as a one-step prospective review / interest policy.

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

Commits:

- prereg: `05c77b5`
- implementation: `975f399`
- result: `e623348`

Formal roots:

220M–223M, 128 lifetimes.

Result:

- action rate: 100%
- OPEN precision: 85.94%
- FULL/SLOW owner agreement: **87.50%**
- FULL/SLOW handle agreement: **85.94%**
- FULL/FAST owner agreement: **0%**
- FULL/FAST handle agreement: **0%**
- selected centered slow contribution: **+0.59626**
- 95% CI: **[+0.57669,+0.61585]**
- selected centered fast contribution: **+0.02472**
- selected slow contribution positive: 100%
- mean absolute slow prominence share: **95.18%**
- selected handle slow rank: **1.28 / 64**
- selected handle slow top-1: **85.94%**
- selected handle fast rank: **22.37 / 64**
- FULL vs SLOW prominence correlation: **+0.95387**
- FULL vs FAST prominence correlation: **+0.23428**
- exact score decomposition error: ~1.78e-15
- exact prominence decomposition error: ~5.55e-16

All four blocks reproduce the slow-dominant pattern.

Interpretation:

**post-K8 neutral endogenous selection is predominantly a readout of retained slow score geometry.**

Residual fast state is not a strong generic explanation for the audited neutral return.

Combined with CHOICE-001:

`retained slow geometry -> current selection`

is supported,

while:

`current selection -> better immediate replay utility`

is not.

---

## 8. Important spent exploratory work

These are diagnostics only and cannot count as formal evidence.

### Mixed-schedule affine null probe on spent LIFE-003 data

Directly applying CAP-002 `R,C` to recurrent mixed ecology fails badly.

A generic three-parameter recurrence schedule law reaches only about:

**held-out R² ~0.18**

Adding static gradient-overlap features reaches only about:

**~0.20**

Conclusion:

recurrent ecology depends on current `f/Q/s` interaction, not count/spacing plus static overlap alone.

### Pre-CHOICE-001 spent counterfactual scan

Spent LIFE-001 89M–92M roots suggested:

- selected current slow competence ~0.237 vs mean ~0.149
- selected-minus-alternative self gain ~-0.0417
- self-value rank ~4.87/8
- top-1 ~5.5%

Fresh CHOICE-001 independently replicated the negative prospective alignment.

### Pre-CHOICE-002 spent score decomposition

After CHOICE-001 closure, spent 216M–219M roots suggested:

- FULL/SLOW owner agreement 87.5%
- FULL/SLOW handle agreement 85.9%
- FULL/FAST agreement ~0.8%
- slow prominence share ~95%
- slow rank ~1.21/64
- fast rank ~22.66/64
- FULL/SLOW prominence correlation ~0.953

Fresh CHOICE-002 independently replicated that pattern.

---

## 9. Current active scientific question

Immediate prospective value has failed, and current slow-score capture now passes formally.

The next high-information question is:

> does the disposition selected by the slow-dominated neutral choice have a
> reproducibly beneficial consequence only over a longer future trajectory,
> compared with forcing one of the seven alternative first replays from the
> exact same pre-state?

Before formalization, use spent roots only.

A clean exploratory branch can be:

1. freeze one post-K8 candidate state;
2. record the candidate's actual initial selected disposition;
3. create 8 byte-identical clones;
4. on clone j, force one complete replay of disposition j + ordinary quiet;
5. apply the same first wash;
6. for the next H opportunities, let each branch use the ordinary endogenous
   choice → replay → quiet → matched wash loop;
7. measure a **predeclared** future utility.

Candidate primary utility for feasibility:

**final mean slow competence across the 8 fixed disposition gradients after H=8 opportunities.**

Secondary diagnostics may include:

- final mean behavioral signed margin;
- mean pairwise OPEN;
- retained-disposition count;
- future selection diversity / entropy.

Do not choose the formal primary utility after seeing exploratory outcomes.

The candidate-selected initial branch must be compared with the seven same-state
forced alternatives.

This future study must beat:

- current slow-score capture;
- recency/spacing;
- CAP-002 affine capacity replacement;
- CHOICE-001 immediate prospective-value failure;
- matched/random reexperience controls.

No target identity, semantic interest score, age slot, recurrence counter,
review priority, or retrieval trick may be added.

---

## 10. Immediate next checks

Repository:

```bash
cd /home/data/Projects/Folunar
git status --short --branch
git log -10 --oneline
```

Regression baseline:

**257 tests passing**

Candidate integrity:

```bash
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
```

Expected exit code: 0.

Do not open a new formal seed range until the next preregistration and implementation are separately frozen.

---

## 11. Current interpretation boundary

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
- semantic interest;
- curiosity;
- boredom;
- desire;
- awareness;
- conscious attention;
- human-like memory priorities.

§38 remains **OPEN / exploratory**.

The next evidence should become harder to explain with retained slow geometry and finite-capacity dynamics, not easier to narrate.
