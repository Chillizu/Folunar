# EI-BASIN-002 — First-return mediation spent-root feasibility v1

Status: **EXPLORATORY / SPENT ROOTS ONLY**

Date: 2026-09-21

This is a mechanism-decomposition probe after the formal EI-BASIN-002
42/42 PASS. It is not a preregistered confirmatory result and does not
change the §38 status.

## Question

EI-BASIN-002 established that a local intervention along the exact
post-replay slow owner-gap direction causally changes later capture.

This probe asks a narrower question:

> how much of that causal effect is carried specifically by the first
> future owner return/replay?

If matching the first future owner across UP and DOWN branches destroys
the later effect, the basin is mostly a one-step replay-feedback loop.
If a substantial tail effect survives, the post-replay slow geometry
continues to matter beyond the first return.

## Population and spent namespaces

Only already-spent EI-CHOICE-002 roots were used:

- block 0: `220_001_761 + 1_000*i`
- block 1: `221_001_769 + 1_000*i`
- block 2: `222_001_773 + 1_000*i`
- block 3: `223_001_781 + 1_000*i`
- `i = 0..31`

Future wash offsets were also restricted to the already-spent
pre-freeze BASIN-002 nuisance streams:

- `970_000`
- `980_000`
- `990_000`
- `1_000_000`

The final reported execution contains 128 worlds, 115 geometry-eligible
worlds, and 460 eligible world×environment branches.

An earlier exploratory execution accidentally added a second
environment stride on top of these offsets. That execution was discarded
before the result was recorded. The values below come only from the
corrected exact spent-stream execution.

## Intervention and first-return control

The starting state is the same post-selected-owner replay state used by
EI-BASIN-002.

The local slow intervention is unchanged:

`s_UP = s + Delta * d / ||d||^2`

`s_DOWN = s - Delta * d / ||d||^2`

with:

- `Delta = 0.10`
- geometry gate `||d|| >= 0.5`
- candidate persistent state unchanged except for evaluator-clone `s`
- no change to `f`, `Q`, or `rank`
- retrieval count remains zero
- future horizon `H = 8`

Four future regimes were evaluated from matched UP/DOWN starts:

1. **uncontrolled** — ordinary FULL choice from step 0 onward;
2. **BASE-first matched** — force both branches' first future replay owner
   to the BASE branch's first FULL owner, then resume ordinary FULL choice;
3. **selected-first matched** — force both first replay owners to the
   originally selected owner, then resume ordinary FULL choice;
4. **competitor-first matched** — force both first replay owners to the
   strongest current slow-score competitor owner, then resume ordinary
   FULL choice.

Because the historical capture-duration statistic is mechanically
truncated to zero when step 0 is not the selected owner, mediation is
primarily evaluated on **tail selected occupancy from t=1 onward**.
This prevents metric truncation from being misread as mediation.

## Integrity

All checked integrity conditions held in the corrected execution:

- final candidate state is always **20,000 bytes**;
- retrieval count is always **0**;
- UP/DOWN intervention changes only `s`;
- post-replay `Q` is cleared;
- post-replay `rank == 0`;
- forced BASE first owner is exact in both UP and DOWN;
- forced selected first owner is exact in both UP and DOWN;
- forced competitor first owner is exact in both UP and DOWN.

Mean UP-minus-DOWN current owner-gap separation was **+0.17584**.

## Main results

### Uncontrolled replication

The spent-root uncontrolled intervention reproduces the earlier causal
capture scale:

- `capture_from_t0` UP-minus-DOWN: **+3.3478 / 8**
- 95% paired bootstrap: **[+2.7935, +3.8935]**
- selected occupancy: **+2.6696 / 8**
- tail selected occupancy from t=1: **+2.1457 / 7**
- tail selected occupancy 95% bootstrap:
  **[+1.7065, +2.6152]**

This is consistent with the pre-freeze BASIN-002 spent-root feasibility
and provides a useful internal replication before mediation control.

### BASE-first matched mediation

After forcing both UP and DOWN branches to replay the exact same BASE
first owner, the tail effect remains:

- tail selected occupancy UP-minus-DOWN: **+1.5935 / 7**
- 95% paired bootstrap: **[+1.2217, +1.9804]**
- tail consecutive capture from t=1: **+1.9174**
- 95% paired bootstrap: **[+1.5109, +2.3239]**

Relative to the uncontrolled tail occupancy effect:

- absolute effect removed: **+0.5522**
- 95% paired bootstrap for removed amount:
  **[+0.3565, +0.7674]**
- point-estimate fraction removed: **25.73%**
- point-estimate fraction remaining: **74.27%**

Thus first-return matching removes a real part of the effect, but most of
the tail causal separation remains.

### Diagnostic forced-owner regimes

When both branches are forced to replay the selected owner first:

- tail selected occupancy effect: **+1.7913**
- 95% bootstrap: **[+1.3891, +2.2152]**

When both branches are forced to replay the strongest competitor first:

- tail selected occupancy effect: **+1.4717**
- 95% bootstrap: **[+1.0891, +1.8717]**

Both retain substantial positive UP-minus-DOWN separation.

This means the residual effect is not specific to one particular forced
first-owner identity.

### Stability

BASE-first matched tail selected occupancy remained positive in every
spent block:

- block 0: **+1.0446**
- block 1: **+1.3250**
- block 2: **+1.5268**
- block 3: **+2.4655**

and in every spent future environment:

- env 0: **+1.7043**
- env 1: **+1.5304**
- env 2: **+1.6783**
- env 3: **+1.4609**

In uncontrolled branches, UP and DOWN chose different first owners in
**268 / 460 = 58.26%** of eligible environment branches, so first-return
choice had ample opportunity to mediate the intervention. The BASE first
owner itself was the selected owner in **269 / 460 = 58.48%** of branches.

## Interpretation

The clean exploratory conclusion is:

> the first future return/replay is a genuine amplifier of the
> post-replay slow-gap intervention, but it is not the dominant carrier
> of the causal basin effect.

Matching the first owner removes roughly one quarter of the tail
occupancy separation, while roughly three quarters remains. The residual
is positive across all four blocks and all four environments and remains
positive under both selected-first and competitor-first diagnostic
controls.

Therefore the simple mechanism

`slow gap -> first return -> replay -> all later capture`

is insufficient.

The data instead support a deeper local persistence picture:

`post-replay slow geometry`
→ first-return bias **plus**
→ continued influence on later FULL choice/replay dynamics
→ capture persistence.

This does **not** establish that scalar owner gap `G` is the sufficient
state coordinate. The natural next spent-root probe is therefore the
previously proposed **equal-gap / different-direction sufficiency test**.

## Boundary

This exploratory result does not establish:

- semantic interest;
- prospective value;
- curiosity, desire, boredom, awareness, or subjective salience;
- that `G` alone is sufficient;
- a new formal PASS.

EI-CHOICE-001 and EI-CHOICE-003 NO-GOs remain binding.
FOUNDATION §38 remains **OPEN / exploratory**.

## Artifacts

Implementation:

- `src/folunar/ei_basin002_mediation.py`
- `experiments/ei_basin002_first_return_mediation.py`
- `experiments/ei_basin002_first_return_analysis.py`

Raw exploratory run:

- `runs/ei-basin002-first-return-mediation-spent-v1/rows.jsonl`
- `runs/ei-basin002-first-return-mediation-spent-v1/summary.json`
- `runs/ei-basin002-first-return-mediation-spent-v1/analysis.json`
