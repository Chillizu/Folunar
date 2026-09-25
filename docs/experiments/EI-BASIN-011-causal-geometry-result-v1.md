# EI-BASIN-011 causal q50 geometry intervention result v1

Status: **NO-SUPPORT**

This is the fresh paired causal intervention experiment preregistered in:

- `docs/experiments/EI-BASIN-011-causal-geometry-preregister-v1.md`
- preregistration commit:
  `fef900f Preregister EI-BASIN-011 causal geometry`

Development:

- `docs/experiments/EI-BASIN-011-causal-geometry-development-v1.md`
- commit:
  `2c76b7d Develop EI-BASIN-011 causal geometry intervention`

Held-out runner:

- `experiments/ei_basin011_causal_geometry.py`
- commit:
  `ade6f80 Implement EI-BASIN-011 causal geometry runner`

The canonical observability geometry remains frozen at:

- `0324fa4 Freeze shared-context observability probes`

Prior experiment statuses remain unchanged.

## Causal question

Previous experiments established that q50 is prospectively predictive and
improves frozen held-out probability scoring.

EI-BASIN-011 asks whether that predictive geometry is directly manipulable as a
causal factor:

> if the current shared fast context is shifted to lower q50 while preserving
> the latent slow pair, slow separation, discovery history, displacement
> magnitude and baseline shared owner, does later re-expression increase?

The preregistered expected direction was:

    lower q50 -> higher future re-expression

## Fresh naturalistic population

Exactly 128 fresh worlds were instantiated under frozen roots:

- 1000355163
- 1010735035
- 1020230311
- 1030134796

Natural dormant states found:

    **102 / 128**

Operational natural occurrence rate:

    **0.796875**

After the frozen causal intervention gate, causal-eligible states:

    **68**

Block counts:

- block 0: **16**
- block 1: **19**
- block 2: **15**
- block 3: **18**

The preregistered population gate required:

- at least 48 causal states total;
- at least 10 causal states in every block.

Both conditions passed.

## Intervention exclusions

Fresh exclusions:

- no natural dormant state: **26**
- intervention changed baseline shared owner: **8**
- intervention failed to bracket baseline q50: **23**
- intervention q50 gap < 5%: **3**
- nonfinite endpoint q50: **0**
- finite-ray baseline exclusion: **0**

No alternate ray, alternate alpha, relaxed gap or extra roots were added.

## Frozen intervention integrity

For every causal-eligible state:

1. the natural latent slow pair was held fixed;
2. slow separation was unchanged;
3. discovery step/history were unchanged;
4. baseline shared owner was unchanged in both intervention arms;
5. the two fast-context interventions had exactly equal displacement norm from
   baseline;
6. alpha was fixed at **0.25**;
7. baseline q50 was bracketed by the two endpoint q50 values;
8. endpoint q50 relative separation was at least **5%**;
9. arm labeling low/high q50 occurred before future outcomes;
10. low/high arms received identical future environment seed sequences.

Thus the paired contrast successfully manipulated measured current
observability geometry while preserving the preregistered baseline quantities.

## Geometry manipulation achieved

Across the 68 causal states:

Mean q50:

- low-q50 arm: **1.02211**
- baseline: **1.22671**
- high-q50 arm: **1.34528**

Median q50:

- low-q50 arm: **0.91416**
- baseline: **1.11359**
- high-q50 arm: **1.23814**

Relative q50 endpoint gap:

- minimum: **0.06261**
- median: **0.23437**
- mean: **0.27646**
- maximum: **0.90804**

Therefore the causal test did not fail because the intervention was
geometrically negligible.

The frozen intervention produced substantial and correctly ordered q50
separation.

## Primary causal result

For each state:

    Delta_i =
      reexpression_rate_low_q50
      - reexpression_rate_high_q50

Expected preregistered direction:

    Delta_i > 0

Observed arm means:

- low-q50 arm re-expression rate: **0.48621**
- high-q50 arm re-expression rate: **0.49357**

Observed primary mean contrast:

    **mean Delta = -0.0073529412**

The point estimate is slightly opposite the preregistered direction.

The preregistered one-sided state-level sign-flip test used:

- **100,000** permutations;
- RNG seed **3682077540**.

Permuted mean contrasts at least as large as observed:

    **79,232 / 100,000**

Corrected one-sided p-value:

    **p = 0.7923220768**

The frozen SUPPORT rule required:

- population gate passes;
- mean Delta > 0;
- p <= 0.05.

The population gate passed, but the directional and significance criteria did
not.

Therefore:

# **EI-BASIN-011 = NO-SUPPORT**

## Paired-effect distribution

Across the 68 causal states:

- Delta > 0: **14**
- Delta = 0: **36**
- Delta < 0: **18**

Matched future-environment discordance:

- low-q50 arm re-expressed while high-q50 did not: **39**
- high-q50 arm re-expressed while low-q50 did not: **47**

These secondary counts are also inconsistent with a clear causal shift in the
preregistered direction.

## Intervention orientation

The low-q50 endpoint was:

- plus endpoint in **31** states;
- minus endpoint in **37** states.

Thus the low-q50 label was not mechanically tied to one fixed sign of the
canonical ray.

## Interpretation

This result materially constrains the interpretation of q50.

The earlier EI-BASIN evidence supports q50 as:

- a prospective observability coordinate;
- a transferable predictive feature;
- an incremental feature beyond slow-state magnitude/history;
- a frozen out-of-training probability predictor.

EI-BASIN-011 does **not** support the stronger claim that simply moving the
current shared fast context to a lower-q50 point, under this symmetric local
intervention, causes higher 4-step re-expression probability.

The clean predictive interpretation survives.

The specific direct causal-mediator interpretation does not.

## What the negative result may mean

Several mechanisms remain compatible with the full evidence.

### 1. q50 may be a predictive marker rather than a direct mediator

q50 can summarize broader state/context structure that predicts future
susceptibility without itself being the manipulable causal quantity.

### 2. the causal quantity may live in the slow-state geometry

The EI-BASIN-011 intervention changes only the current shared fast context.
The latent slow states remain exactly fixed.

Predictive q50 may partly report how the slow-state pair sits relative to the
whole decision landscape, while a local fast-context displacement changes the
measurement without changing the underlying slow geometry that drives future
susceptibility.

### 3. the natural future can rapidly wash out the initial context intervention

Each future step begins with a shared natural wash before the decision.

Therefore a substantial baseline q50 change can be attenuated before the first
future owner decision.

This is a plausible mechanism but was **not** the preregistered primary
question and must be tested separately.

### 4. not every way of changing q50 is causally equivalent

EI-BASIN-011 changes q50 along one frozen canonical median-exposure ray using a
symmetric fast-context intervention.

The NO-SUPPORT result falsifies this intervention claim, not every conceivable
causal manipulation of observability geometry.

No alternate intervention is allowed to rescue EI-BASIN-011.

## Relationship to predictive evidence

EI-BASIN-011 does not invalidate EI-BASIN-008/009/010.

Prediction and intervention answer different questions.

A variable may:

- reliably summarize future risk;
- add out-of-sample predictive information;
- improve proper probability scoring;

without being a direct causal mediator under a particular intervention.

Therefore the current strongest defensible synthesis is:

> q50 is a validated predictive observability coordinate in this process, but
> the first preregistered direct fast-context intervention on q50 does not
> support a simple causal-mediator interpretation.

## Integrity

Post-run integrity checks are green:

- EI-008 candidate diff from `9e8ce7c`: empty;
- canonical probe contract diff from `0324fa4`: empty;
- EI-BASIN-011 preregistration diff from `fef900f`: empty;
- fresh roots disjoint from prior EI-BASIN roots;
- discovery/future seed spaces disjoint from each other and checked spent
  EI-BASIN-004 through EI-BASIN-010 namespaces;
- fresh discovery seeds: **16384**
- fresh future seeds: **8192**
- slow states unchanged by treatment assignment;
- symmetric treatment displacement verified;
- shared owner preserved in both causal arms;
- arm labels fixed before future outcomes;
- matched future seeds used across low/high arms;
- deterministic regression suite:
  **294 / 294 PASS**.

Unrelated concurrent workspace changes remained untouched.

## Next research question

The next step should be diagnostic and mechanism-discriminating, not an
immediate second causal intervention tuned to this failure.

The highest-information diagnostic is:

> how much of the imposed low/high q50 separation survives the first shared
> future wash, before the first future decision?

On the now-spent EI-BASIN-011 states, one may descriptively trace:

- q50 before future wash;
- q50 immediately after the first matched wash;
- owner-margin / first-exposure geometry after wash;
- whether low/high geometry ordering persists;
- how rapidly arm context separation contracts or rotates.

This diagnostic may distinguish:

- intervention washout;
- nonmediating q50;
- wrong intervention direction/coordinate;
- downstream slow-geometry dominance.

Any subsequent causal intervention must be newly preregistered and may not be
presented as rescuing EI-BASIN-011.

## Files

- development:
  `experiments/ei_basin011_causal_geometry_dev.py`
- development report:
  `docs/experiments/EI-BASIN-011-causal-geometry-development-v1.md`
- preregistration:
  `docs/experiments/EI-BASIN-011-causal-geometry-preregister-v1.md`
- held-out runner:
  `experiments/ei_basin011_causal_geometry.py`
- raw held-out result:
  `runs/ei-basin011-causal-geometry-heldout-v1/`
