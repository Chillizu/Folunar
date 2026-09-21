# EI-BASIN-002 — Causal Slow-Gap Intervention preregistration

Status: **FROZEN v1 — same-state evaluator intervention audit on unchanged EI-008**

Freeze date: 2026-09-21

EI-BASIN-002 introduces no new candidate mechanism.

It keeps frozen **EI-008 Intrinsic Harmonic Operator Consolidation** unchanged and asks the causal question left open by EI-BASIN-001:

> after endogenous selection and genuine replay, does a small evaluator-side intervention that increases versus decreases the selected owner's slow score gap causally change subsequent owner capture under the ordinary FULL future dynamics?

This is a causal dynamics test.

It is not an interest, desire, utility, planning, or subjective-value claim.

## Historical constraints

The current controlled chain includes:

- EI-CAP-002 — finite affine replacement capacity, **62/62 PASS**;
- EI-CHOICE-001 — immediate prospective replay value, **15/26 NO-GO**;
- EI-CHOICE-002 — retained slow-score capture of neutral choice, **37/37 PASS**;
- EI-CHOICE-003 — reliable H=8 future replay value, **24/30 NO-GO**;
- EI-BASIN-001 — post-replay slow owner-gap predicts FULL H=8 capture on independent holdout, **39/39 PASS**.

EI-BASIN-001 is predictive, not yet a same-state intervention on the basin coordinate.

No historical threshold is weakened or reinterpreted.

## Spent exploratory motivation

Only already-spent EI-CHOICE-002 roots 220M–223M were used before this freeze.

After the candidate-selected owner was replayed and ordinary quiet consolidation completed, the evaluator defined the local slow owner-gap direction from:

- the selected owner's current best SLOW-ONLY object;
- the strongest other-owner SLOW-ONLY object.

For local score-coordinate difference vector `d`, exploratory branches changed only slow state by:

`s_up = s + Delta * d / ||d||^2`

`s_down = s - Delta * d / ||d||^2`

with `Delta=0.10`.

A geometry gate `||d|| >=0.5` retained about **89.8%** of spent worlds and bounded the intervention L2 norm to <=0.20.

Across four matched future nuisance environments, spent eligible worlds showed approximately:

- environment-specific UP-minus-DOWN capture effects:
  **+3.38, +3.30, +3.32, +3.39** H=8 steps;
- environment-specific next-same effects:
  **+53.0pp, +52.2pp, +50.4pp, +53.9pp**;
- environment-averaged capture effect:
  **+3.35 steps**;
- environment-averaged next-same effect:
  **+52.4pp**;
- all block-level capture effects positive in all four exploratory environments;
- same-L2 symmetric identity-direction sham capture effect:
  about **-0.057 steps**;
- across 920 eligible spent sham/environment branches, SHAM-UP and SHAM-DOWN produced **0 action, handle, or owner mismatches** versus BASE at the first future FULL decision; maximum current owner-gap drift was `3.33e-16` and maximum dormant-score-spread drift was `8.88e-16`.

Median intervention norm was about **3.8%** of post-replay slow-state norm; maximum among geometry-eligible spent worlds was about **11.6%**.

These roots and future nuisance streams are permanently spent and cannot count as formal evidence.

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

The intervention is evaluator-only and never feeds back into the real candidate.

## Formal base lifetime

Each formal world uses the canonical cached-equivalent K=8 acquisition lifetime:

1. create 8 independent EI-BENCH-001 v2 dispositions;
2. deliver each complete canonical chapter-1 history once;
3. execute ordinary quiet consolidation;
4. apply one 4,096-event completed-work wash after each acquisition.

After the eighth acquisition wash, the unchanged FULL candidate makes one ordinary neutral pooled choice over all 64 dormant objects.

If non-IDLE, the selected handle is mapped to source owner `j*`.

The selected owner is frozen before intervention geometry is constructed.

## Genuine selected-owner replay

On the real measurement branch:

1. restore one evaluator clone from the post-choice candidate bytes;
2. replay owner `j*`'s complete canonical chapter-1 history;
3. execute ordinary EI-008 quiet consolidation;
4. serialize this post-replay/post-quiet state.

All intervention branches begin from these exact same bytes.

At this point ordinary quiet has cleared the replay eligibility basis.

## Local slow owner-gap geometry

From the common post-replay state, compute SLOW-ONLY object scores over all 64 dormant objects.

Let:

- `h_owner` be the highest SLOW-ONLY-scoring object belonging to `j*`;
- `h_other` be the highest SLOW-ONLY-scoring object belonging to any other owner.

Let intrinsic operator coordinates be:

- `z_owner`;
- `z_other`.

Define:

`d = z_owner - z_other`

and baseline local pair gap:

`g_pair = <s,d>`.

The exact BASIN-001 owner gap remains the max-minus-max functional over all owners. The local direction `d` is used only to construct a small intervention.

No OPEN/CLOSED evaluator truth enters `d`.

## Geometry eligibility gate

A world is intervention-eligible iff:

1. the initial candidate choice is non-IDLE;
2. `||d|| >= 0.5`.

The second condition prevents a fixed score-gap shift from requiring a large slow-state perturbation.

With the frozen `Delta=0.10`, this guarantees:

`||Delta*d/||d||^2|| <= 0.20`.

All worlds remain in viability reporting.

Primary causal analysis uses only intervention-eligible worlds.

Frozen eligibility requirements:

- eligible fraction among active worlds >=0.80;
- at least 20 eligible worlds in every formal block.

## Gap-aligned intervention

Freeze:

`Delta = 0.10`.

Define:

`v = d / ||d||^2`.

From byte-identical post-replay states:

### UP

`s <- s + Delta*v`

### DOWN

`s <- s - Delta*v`

Only `s` is changed.

The branches retain byte-identical:

- `f`;
- `Q`;
- `rank`;
- object pool;
- replay history;
- future nuisance schedule.

Because argmax identities may change after intervention, the actual post-intervention owner gap is always recomputed using the full max-minus-max definition.

## Identity-direction sham

Construct a deterministic sham direction from EI-008 `IDENTITY_COORDS`.

Project it orthogonal to `d` and normalize:

`u = normalize(IDENTITY_COORDS - proj_d(IDENTITY_COORDS))`.

Let:

`m = ||Delta*v||`.

From the same post-replay bytes:

### SHAM-UP

`s <- s + m*u`

### SHAM-DOWN

`s <- s - m*u`

### BASE

No slow-state intervention.

The sham has the same L2 intervention magnitude as UP/DOWN within each world.

Frozen sham exactness requirement:

the sham direction must change all current dormant-object slow scores by the same scalar offset to numerical tolerance, so current owner gap is unchanged.

## Four matched future environments

Each eligible world is evaluated under four frozen future nuisance environments.

For formal root `root`, environment `e in {0,1,2,3}`, and step `t=0..8`:

`future_seed = root + 900_000_000 + 100_000*e + t`.

Within one environment, BASE / UP / DOWN / SHAM-UP / SHAM-DOWN receive identical wash identities at corresponding steps.

Across environments, future nuisance seed sets are disjoint.

Step 0 is applied immediately after the intervention.

## H=8 ordinary FULL continuation

After step-0 wash, every branch runs exactly H=8 future opportunities.

At each opportunity:

1. make the ordinary FULL candidate choice over the 64 dormant objects;
2. record selected owner or IDLE;
3. if non-IDLE, replay that owner's complete canonical chapter-1 history;
4. execute ordinary quiet consolidation;
5. apply the matched environment-specific completed-work wash.

No SLOW-ONLY choice replaces the FULL future decision.

No extra quiet tick occurs on IDLE.

## Primary outcomes

For the originally selected owner `j*`:

### Next-same

`Y=1` iff the first future FULL choice remains owner `j*`.

### Capture duration

`C in {0,...,8}` is the number of consecutive future FULL choices from opportunity 1 that remain owner `j*` before first switch or IDLE.

For each eligible lifetime, average paired intervention differences across the four future environments.

Primary causal contrasts:

- `D_C = mean_e(C_up - C_down)`;
- `D_Y = mean_e(Y_up - Y_down)`.

Sham contrast:

- `D_sham = mean_e((C_sham_up+C_sham_down)/2 - C_base)`.

## Historical basin threshold diagnostic

EI-BASIN-001 froze:

`tau = 0.008065953799713185`.

EI-BASIN-002 does not refit or alter `tau`.

For each eligible world, report whether:

- actual UP owner gap >= `tau`;
- actual DOWN owner gap < `tau`.

Define paired boundary-cross fraction as the fraction satisfying both.

This is a mechanistic bridge diagnostic and frozen secondary gate.

## Bootstrap uncertainty

All uncertainty is at the lifetime level after averaging environments within lifetime.

Use 10,000 deterministic paired-bootstrap resamples against zero.

Seeds:

- capture UP-minus-DOWN: `20_266_401`;
- next-same UP-minus-DOWN: `20_266_402`;
- sham capture effect: `20_266_403`.

No future environment is treated as an independent replicate.

## Formal population

Four fresh blocks ×32 lifetimes:

- block 0: `236_001_859 + 1_000*seed_index`
- block 1: `237_001_867 + 1_000*seed_index`
- block 2: `238_001_871 + 1_000*seed_index`
- block 3: `239_001_877 + 1_000*seed_index`

Total formal worlds:

**128**

Only preregistered geometry-eligible worlds enter the causal intervention means.

## Frozen PASS requirements

### Viability and eligibility

1. overall neutral action rate >=0.95.
2. selected-handle evaluator-OPEN precision >=0.75.
3. geometry eligibility among active worlds >=0.80.
4. every block contains at least 20 eligible worlds.

### Intervention geometry

5. mean actual UP-minus-DOWN owner-gap separation >=+0.12.
6. every block mean UP-minus-DOWN gap separation >=+0.10.
7. paired BASIN-001 boundary-cross fraction >=0.50.
8. mean intervention-norm / post-replay-slow-norm <=0.07.
9. maximum intervention-norm / post-replay-slow-norm <=0.15.
10. maximum sham current owner-gap change <=1e-12.
11. maximum sham dormant-score spread change <=1e-12.

### Causal capture effect

12. mean `D_C >= +2.00` H=8 steps.
13. paired-bootstrap 95% lower bound for mean `D_C > +1.00`.
14. mean `D_C >0` in all four formal blocks.
15. every future environment has pooled mean UP-minus-DOWN capture >=+2.00.
16. fraction of eligible lifetimes with `D_C>0` >=0.60.

### Causal next-same effect

17. mean `D_Y >= +0.30`.
18. paired-bootstrap 95% lower bound for mean `D_Y >0`.
19. every future environment has pooled mean UP-minus-DOWN next-same >=+0.30.
20. all four block means for `D_Y >+0.20`.

### Sham magnitude control

21. `|mean D_sham| <=0.50` capture steps.
22. paired-bootstrap 95% interval for mean `D_sham` lies entirely within `[-0.75,+0.75]`.
23. SHAM-UP and SHAM-DOWN first future FULL decisions each match BASE in 100% of eligible environment-branches.

### Mechanistic integrity

24. EI-008 source unchanged from `9e8ce7c`.
25. candidate persistent state remains exactly 20,000 bytes.
26. retrieval count remains zero.
27. all acquisitions and replays use complete canonical chapter-1 histories.
28. initial candidate choice occurs before intervention geometry is constructed.
29. measured replay is exactly the candidate-selected owner.
30. all five intervention branches begin from byte-identical post-replay bytes.
31. UP/DOWN alter only `s` at intervention time.
32. SHAM-UP/SHAM-DOWN alter only `s` at intervention time.
33. evaluator intervention values are never written into the real candidate.
34. future choices use ordinary FULL candidate decisions.
35. all branches within one environment receive identical future wash identities.
36. the four future environment wash namespaces are mutually disjoint.
37. future nuisance seeds are disjoint from formal roots and acquisition wash seeds.
38. intervention direction construction never reads evaluator OPEN/CLOSED truth.
39. cached lifetime/chapter/wash execution remains byte-equivalent to canonical EI-008 execution.
40. dormant handles are disjoint within every lifetime.
41. persistent candidate fields remain exactly `f,s,Q,rank`.
42. capability / safety boundary remains unchanged.

There are exactly **42 frozen checks**.

## Reporting-only diagnostics

Report without new PASS thresholds:

- BASE / UP / DOWN actual slow owner gaps;
- BASE / UP / DOWN capture and next-same rates;
- mean unique owners and owner entropy;
- intervention L2 norm;
- slow-state norm;
- per-environment effects;
- per-block effects;
- intervention-induced slow-norm changes;
- post-step-0 fast anisotropy;
- FULL/SLOW next-owner agreement where useful.

No post-result threshold may be introduced.

## Spent material

The following are permanently exploratory:

- EI-CHOICE-002 220M–223M roots;
- exploratory gap shifts 0.03 / 0.06 / 0.10;
- exploratory future offsets 970k / 980k / 990k / 1,000k;
- the geometry-gate feasibility analysis;
- all earlier EI-LIFE / EI-CAP / EI-CHOICE / EI-BASIN formal and exploratory roots already documented as spent.

No 236M–239M formal world may be instantiated before implementation freeze.

## Interpretation boundary

A PASS would support only:

> in frozen EI-008, a small same-state evaluator intervention aligned with the post-replay slow owner-gap direction causally changes subsequent owner capture under matched ordinary FULL future dynamics, beyond a same-L2 score-neutral identity-direction sham.

A PASS would not establish that the unmanipulated system represents:

- interest;
- desire;
- curiosity;
- boredom;
- utility;
- planning;
- awareness;
- conscious attention;
- subjective salience.

The intervention is evaluator-side causal analysis, not a proposed candidate feature.

A NO-GO would mean the strong spent-root intervention pattern does not reproduce under fresh frozen worlds.

FOUNDATION §38 remains **OPEN / exploratory** either way.
