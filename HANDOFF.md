# HANDOFF.md — Folunar active research handoff

Updated: 2026-09-22
Working directory: `/home/data/Projects/Folunar`
Branch: `main`
Current local HEAD observed on 2026-09-22: `7ecba3e Record first-return mediation feasibility`

This is the short execution handoff for the next conversation.
`CURRENT_STATUS.md` remains the long evidence history.

---

## 0. Immediate continuation point

The active frontier is now **post EI-BASIN-002**.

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
- `829ce28` — freeze EI-BASIN-001 Track-A predictor before holdout
- `e131877` — record EI-BASIN-001 **39/39 PASS**
- `50689ab` — freeze EI-BASIN-002 preregistration
- `488221d` — freeze EI-BASIN-002 implementation
- `09940e1` — record EI-BASIN-002 **42/42 PASS**

Full deterministic regression before the EI-BASIN-002 formal run:

**274 / 274 tests passing.**

FOUNDATION §38 remains **OPEN / exploratory**.

Do not open another fresh formal seed namespace until a new falsifiable contract is preregistered and its implementation is separately frozen.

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

### B. Equal-gap / different-direction sufficiency — spent-root probe in progress

Implementation currently exists in the working tree:

- `src/folunar/ei_basin003_equalgap.py`
- `experiments/ei_basin003_equalgap.py`
- `experiments/ei_basin003_equalgap_scale.py`
- `experiments/ei_basin003_equalgap_geometry_scale.py`

The construction fixes the same scalar owner gap while adding equal-norm
orthogonal slow-state offsets:

- spent EI-CHOICE-002 roots 220M–223M only;
- exact spent future nuisance offsets 970k / 980k / 990k / 1,000k;
- `TARGET_G_SHIFT = +0.03`;
- three deterministic directions orthogonal to the active owner-gap
  direction;
- ± branches have the same scalar `G` and the same orthogonal norm;
- H=8;
- no fresh formal seed namespace is opened.

Existing full spent-root results:

**orth_scale = 1**

- 96 / 128 worlds geometry-eligible;
- maximum equal-gap error: ~4.72e-16;
- mean orth-branch perturbation / slow norm: ~1.81%;
- maximum: ~4.03%;
- mean ± pair capture absolute difference: **0.01736 step**;
- only **0.781%** of matched ± pairs differ in capture;
- only **1.823%** differ in selected occupancy;
- first-owner difference rate: **0.434%**.

Raw: `runs/ei-basin003-equalgap-spent-v1/`.

**orth_scale = 3**

- 88 / 128 worlds geometry-eligible;
- maximum equal-gap error: ~5.83e-16;
- mean orth-branch perturbation / slow norm: ~3.99%;
- maximum: ~8.65%;
- mean ± pair capture absolute difference: **0.05019 step**;
- only **2.083%** of matched ± pairs differ in capture;
- only **3.788%** differ in selected occupancy;
- first-owner difference rate: **1.042%**.

Raw: `runs/ei-basin003-equalgap-scale3-spent-v1/`.

Geometry-only stress sweep:

- scale 2: 91 / 128 eligible, mean perturbation ~2.63%, max ~6.37%;
- scale 4: 83 / 128 eligible, mean perturbation ~4.54%, max ~11.27%;
- scale 5: 75 / 128 eligible, mean perturbation ~5.60%, max ~13.94%.

Interpretation so far:

Within the tested local neighborhood, future capture is remarkably stable
under substantial slow-state changes orthogonal to scalar owner gap `G`.
This is exploratory evidence that `G` may behave like a useful local
reaction coordinate rather than merely a correlated projection. Scale 3
does reveal a small but non-zero higher-dimensional effect, so sufficiency
should not yet be claimed globally.

The pre-result interpretation guard was written before scale-5 outcomes:

- `docs/experiments/EI-BASIN-003-local-reaction-coordinate-decision-draft.md`

It is explicitly **exploratory / not a formal preregistration**.

The Miodesk execution path later recovered. Before opening the pending
scale-5 result, the new mechanism checks passed **10/10**, the full repository
regression passed **288/288**, and `src/folunar/ei008.py` remained unchanged
against `9e8ce7c`.

The exact scale-5 spent-root run then completed at:

- `runs/ei-basin003-equalgap-scale5-spent-v1/`.

Key result:

- 75 / 128 worlds geometry-eligible;
- mean orthogonal perturbation / slow norm **6.32%**, max **13.94%**;
- mean matched ± capture absolute difference **0.07333 step**;
- capture-difference fraction **2.778%**;
- mean matched ± occupancy absolute difference **0.1000 step**;
- occupancy-difference fraction **5.333%**;
- first-owner difference fraction **1.333%**;
- next-same difference fraction **0.444%**;
- all integrity checks true.

The frozen pre-result classifier returns **Band A** with no failed Band-A
criteria. This is still exploratory spent-root evidence, not a formal PASS.

Canonical result documents:

- `docs/experiments/EI-BASIN-003-spent-feasibility-result-v1.md`;
- `docs/experiments/EI-BASIN-003-spent-mechanistic-boundary.md`;
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v23.md`.

The next scientific action is now justified: write and freeze a fresh-seed
formal **local reaction-coordinate equivalence** contract using orthogonal
directions not used by the spent exploratory probe. Do not instantiate those
fresh worlds before the preregistration and implementation are frozen in
separate commits.

Prepared while execution was unavailable:

- `docs/experiments/EI-BASIN-003-local-reaction-coordinate-decision-draft.md`
  — pre-result exploratory Band A/B/C interpretation guard;
- `tests/test_ei_basin003_equalgap.py`
  — spent-root equal-gap / only-s / state-size / namespace invariants;
- `src/folunar/ei_basin003_decision.py`
  — deterministic Band A/B/C classifier;
- `tests/test_ei_basin003_decision.py`
  — synthetic classifier coverage;
- `experiments/ei_basin003_decide.py`
  — summary classifier CLI;
- `experiments/ei_basin003_residual_analysis.py`
  — no-new-world residual localization for B/C outcomes.

The frozen decision draft classifies both existing scale-1 and scale-3
summaries as **Band A**. This is only a consistency check; it creates no formal
status.

When `exec_command` becomes available, use this order:

```bash
cd /home/data/Projects/Folunar

# 1. Lowest-cost new mechanism checks first.
PYTHONPATH=src python -m unittest \
  tests.test_ei_basin003_equalgap \
  tests.test_ei_basin003_decision -v

# 2. Confirm the full deterministic baseline and EI-008 freeze.
PYTHONPATH=src python -m unittest discover -s tests
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
echo $?

# 3. Run the pending spent-root stress result exactly once at this output.
PYTHONPATH=src python experiments/ei_basin003_equalgap_scale.py \
  --scale 5 \
  --workers 4 \
  --output runs/ei-basin003-equalgap-scale5-spent-v1

# 4. Apply the pre-result decision rule.
PYTHONPATH=src python experiments/ei_basin003_decide.py \
  runs/ei-basin003-equalgap-scale5-spent-v1/summary.json

# 5. If Band B/C (or for diagnostics after A), localize residuals without
#    instantiating any new world.
PYTHONPATH=src python experiments/ei_basin003_residual_analysis.py \
  runs/ei-basin003-equalgap-spent-v1/rows.jsonl \
  runs/ei-basin003-equalgap-scale3-spent-v1/rows.jsonl \
  runs/ei-basin003-equalgap-scale5-spent-v1/rows.jsonl \
  --output runs/ei-basin003-residual-scale1-3-5-spent-v1.json
```

Decision discipline:

- **Band A:** local reaction-coordinate feasibility is strong enough to draft a
  fresh-seed formal contract, but do not claim sufficiency from spent roots.
- **Band B:** do not preregister scalar sufficiency; identify residual
  coordinates first.
- **Band C:** treat the tested neighborhood as materially higher-dimensional.
- **INVALID / GEOMETRY_BOUNDARY:** fix integrity/domain interpretation before
  any scientific claim.

---

## 9. Repository checks

Use:

```bash
cd /home/data/Projects/Folunar
git status --short --branch
git log -12 --oneline
git diff --quiet 9e8ce7c -- src/folunar/ei008.py
PYTHONPATH=src python -m unittest discover -s tests
```

Expected candidate-diff exit code: 0.

Current deterministic regression baseline after EI-BASIN-003 feasibility infrastructure:

**288 tests passing.**

---

## 10. Interpretation boundary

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
- subjective salience.

§38 remains **OPEN / exploratory**.
