# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-20
Working directory: `/home/data/Projects/Folunar`
Branch: `main`
Current HEAD: `fa56285 Record EI-CHOICE-001 prospective value no-go`

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **post EI-CHOICE-001**.

Do **not** resume from the old EI-CAP-002 implementation boundary; that work is complete.

Latest chain:

- `944ef95` — freeze EI-CAP-002 preregistration
- `6ad32d5` — freeze EI-CAP-002 implementation
- `6fa086d` — record EI-CAP-002 **62/62 PASS**
- `d3b8a78` — freeze EI-CHOICE-001 preregistration
- `83b3ce4` — freeze EI-CHOICE-001 implementation
- `fa56285` — record EI-CHOICE-001 **15/26 NO-GO**

Repository was clean at handoff creation except this HANDOFF update.

Full deterministic regression after EI-CHOICE-001:

**252 / 252 tests passing.**

FOUNDATION §38 remains **OPEN / exploratory**.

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

## 4. Mechanism chain supported before the newest result

Current supported controlled chain:

`causal history`
→ fast affine dynamics `A f+b`
→ threshold history
→ resettable eligibility `Q`
→ exact local slow write `P_Q(d-s)`
→ long-lifetime shared-capacity competition
→ affine replacement-limited moving slow-capacity window
→ current retained score geometry
→ endogenous neutral selection
→ reexperience
→ consolidation-driven turnover.

Important prior results:

### EI-GEOM-004 v2 — PASS 35/35

Exact bridge:

`A f+b -> threshold history -> resettable Q -> P_Q(d-s)`

Eligibility projector and local slow-write reconstruction are exact.

### EI-LIFE-003 — NO-GO 55/57

Local writes compose exactly over the mixed lifetime, but shared capacity nearly cancels:

- mean self gain: +0.22186
- mean incoming collateral: -0.20834
- net gain: +0.01352
- net-gain CI crosses zero
- self/incoming correlation about -0.78

Interpretation:
local mechanism is not the active failure point; shared lifetime capacity/interference is.

### EI-CAP-001 — NO-GO 53/54

Independent replacement calibration was strong, but behavioral checkpoint retained too much fast anisotropy.
Historical failure is preserved.

### EI-CAP-002 — PASS 62/62

Prereg:
`docs/experiments/EI-CAP-002-affine-slow-capacity.md`

Result:
`docs/experiments/EI-CAP-002-result-v1.md`

Mechanistic boundary:
`docs/experiments/EI-CAP-002-mechanistic-boundary.md`

§38 audit:
`docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`

Raw:
`runs/ei-cap002-confirmatory-v1/`

Formal result:

- Track A gate fraction: 0.806956
- mean eligibility rank: 8.671
- mean prior-gradient coverage: 0.219537
- target slope: -0.000915
- erase slope: -0.225048
- delta slope: -0.225963
- delta intercept: +0.003460
- `R=0.817658`
- `C=0.0027923`
- fixed point: 0.015314
- half-life: 3.443 later dispositions

Independent Track B:

- RMSE 0.015995
- R² 0.926088
- first-four slow: 0.214109 at K4 → about zero by K20–K32
- latest-four slow K32: 0.193666
- K16-K4 delta: -0.189474
- 95% CI [-0.222799,-0.155757]

Washed behavioral validation:

- max mean fast anisotropy: 0.006507
- max first4 margin/slow mismatch: 6.82e-5
- max latest4 mismatch: 1.07e-4
- K32 latest4 washed margin: 0.193689
- pairwise OPEN: 69.63%

Interpretation:
EI-008 has a finite replacement-limited moving slow-capacity window.
This is a null explanation that future §38 claims must beat.

---

## 5. EI-CHOICE-001 — newest formal result

Experiment:

**EI-CHOICE-001 — Counterfactual Consolidation-Value Alignment**

Prereg freeze:
`d3b8a78`

Implementation freeze:
`83b3ce4`

Result commit:
`fa56285`

Files:

- `docs/experiments/EI-CHOICE-001-counterfactual-consolidation-value.md`
- `docs/experiments/EI-CHOICE-001-result-v1.md`
- `docs/experiments/EI-CHOICE-001-mechanistic-boundary.md`
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v18.md`
- raw: `runs/ei-choice001-confirmatory-v1/`

Formal roots:

- 216_001_739 + 1000*i
- 217_001_743 + 1000*i
- 218_001_751 + 1000*i
- 219_001_759 + 1000*i

128 lifetimes total.

Verdict:

**15 / 26 NO-GO**

Viability is intact:

- action rate 100%
- selected-handle OPEN precision 84.375%

But prospective immediate consolidation-value alignment fails.

Self consolidation value:

`V_self(j)=<c_j,g_j>`

Selected-minus-seven-alternative:

**A_self = -0.052493**

95% CI:

**[-0.085479,-0.017852]**

All four blocks are negative.

Selected self-value:

- mean rank 4.992 / 8
- top-half 41.41%
- top-1 7.03%
- positive-alignment permutation p = 0.99890

Global slow-value advantage:

**A_global = -0.002131**

95% CI:

**[-0.007627,+0.003174]**

All four block means are negative; no positive permutation evidence.

In contrast, current slow competence capture is strongly positive:

**A_current = +0.091290**

95% CI:

**[+0.047378,+0.132811]**

Selected quiet-gate activation:

- selected option: 84.375%
- all options: 79.102%

Exact slow-write reconstruction error:

**1.11e-16**

Interpretation:

The candidate tends to select a disposition that is already currently strong, but that selected disposition is not the option whose immediate replay would produce better self/global slow-state value.

Supported boundary:

`current retained score geometry -> selection -> reexperience -> generic consolidation -> turnover`

Unsupported arrow:

`selection -> prospective immediate consolidation utility`

Therefore current self-reactivation must not be described as a one-step value-driven interest policy.

---

## 6. Important spent exploratory work after CAP-002

These are diagnostics only and cannot count as formal evidence.

### Mixed-schedule affine null probe on spent LIFE-003 data

A direct use of CAP-002 `R,C` in recurrent ecology failed badly.

A simple self-return schedule mass using fixed CAP-002 law produced held-out R² below zero.

A newly fit generic three-parameter recurrence schedule law:

- survival
- floor
- uniform self-return impulse

reached only about:

**held-out R² ~0.18**

Adding static fixed-gradient overlap features only improved held-out R² to roughly:

**~0.20**

Conclusion:
recurrent ecology depends strongly on current `f/Q/s` interaction; it is not captured by count/spacing + static overlap alone.

### Spent LIFE-001 eight-way counterfactual feasibility scan

Before EI-CHOICE-001 formalization, already-spent 89M–92M roots showed:

- selected current slow competence about 0.237 vs eight-way mean 0.149
- selected-minus-alternative self-gain about -0.0417
- mean self-value rank about 4.87/8
- top-1 about 5.5%

This motivated the fresh formal EI-CHOICE-001 audit.
The formal result independently replicated the negative prospective alignment.

---

## 7. Current active scientific question

The immediate prospective-value route is now a formal NO-GO.

The most useful next question is not to rename residual behavior as interest.

Two clean next directions remain:

### A. Current-score capture decomposition

Audit exactly what drives the neutral endogenous selection at the post-K8 state:

- full `f+s` choice
- slow-only `s` choice
- fast-only `f` choice
- per-object score contribution decomposition
- owner/handle agreement
- prominence contribution
- relationship between selected current slow competence and full score

This can test whether current selection is largely explained by slow retained strength, fast residue, or their interaction.

A result here would sharpen the non-semantic null before any longer-horizon value test.

### B. Longer-horizon prospective value

Only after current-score capture is understood, consider a newly preregistered same-state counterfactual horizon:

- freeze one initial choice point;
- branch all 8 possible first replays from identical bytes;
- then allow matched future opportunities / washes under a fixed horizon;
- compare candidate-selected first replay against alternatives using a predeclared future utility such as mean slow competence / retained competence under a fixed future task distribution.

Any such study must beat:

- current-score capture
- recency
- CAP-002 affine capacity replacement
- immediate EI-CHOICE-001 value failure
- matched/random reexperience controls

Do not define the future utility after seeing formal results.

Recommended next move:

**do a spent-root exploratory current-score decomposition first.**
If it yields a stable, simple explanation, freeze EI-CHOICE-002 around that explanation before opening fresh seeds.

---

## 8. Immediate next commands / checks

Repository status first:

```bash
cd /home/data/Projects/Folunar
git status --short --branch
git log -8 --oneline
```

Regression baseline after EI-CHOICE-001:

**252 tests passing**

Candidate integrity:

```bash
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
```

Expected exit code: 0.

Do not open a new formal seed range until the next preregistration and implementation are separately frozen.

---

## 9. Current interpretation boundary

The strongest defensible controlled story is now:

`experience`
→ exact fast dynamics
→ thresholded eligibility
→ exact slow write
→ finite shared capacity
→ retained current score geometry
→ endogenous selection
→ generic reexperience/consolidation
→ turnover.

What is **not** supported:

- selection predicts immediate replay utility;
- semantic interest;
- curiosity;
- boredom;
- desire;
- awareness;
- conscious attention;
- human-like memory priorities.

§38 remains **OPEN / exploratory**.

The next evidence should become harder to explain with current-score geometry and finite-capacity dynamics, not easier to narrate.
