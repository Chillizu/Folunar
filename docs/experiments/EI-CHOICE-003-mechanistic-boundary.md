# EI-CHOICE-003 Mechanistic Boundary Note

Status: **NO-GO — pooled H=8 utility is weakly positive but not stable, ranked, or permutation-supported**

Date: 2026-09-21

## What was tested

EI-CHOICE-003 asks whether the target chosen by the unchanged EI-008 neutral
policy has better long-horizon consequences than seven same-state alternative
first replays.

For every formal lifetime:

1. the real candidate makes one neutral choice;
2. that choice is frozen;
3. 32 evaluator-only clones are created:
   8 forced-first replay options ×4 pre-frozen future nuisance environments;
4. every clone receives the same H=8 ordinary endogenous continuation rule;
5. final utility is direct mean slow competence across all eight fixed
   disposition gradients.

This holds the pre-state fixed and averages over multiple matched future
environments instead of selecting one convenient nuisance trajectory.

## Result

Formal verdict:

**24/30 NO-GO**

Environment-averaged selected advantage:

**+0.002188**

95% lifetime bootstrap CI:

**[-0.002560,+0.007674]**

Expected-utility rank:

**4.55 / 8**

Top-half:

**46.88%**

Top-1:

**7.81%**

Within-lifetime random-choice permutation p:

**0.25067**

Three of four block means are positive.

All four pooled environment means are also positive, ranging from approximately
+0.0010 to +0.0038.

But only **48.44%** of lifetime-environment combinations give positive selected
advantage on average per lifetime, and **48.44%** of lifetimes flip sign across
the four future nuisance environments.

## Updated mechanism picture

The controlled chain currently supported is:

`experience`
→ exact fast dynamics
→ resettable eligibility
→ exact slow write
→ finite replacement-limited shared capacity
→ retained slow score geometry
→ neutral endogenous selection
→ reexperience / consolidation
→ turnover.

Two tempting stronger arrows have now failed frozen tests:

`selection -> better immediate consolidation utility`

and:

`selection -> reliably better H=8 environment-averaged future slow utility`.

The second failure is not because every pooled mean is negative. It fails
because the weak positive mean lacks lifetime-level uncertainty support,
within-lifetime rank support, permutation support, and environment-stable sign.

## Why this matters for §38

EI-CHOICE-002 shows that neutral return is mostly a readout of already-retained
slow geometry.

EI-CHOICE-003 shows that this slow-dominated choice cannot currently be rescued
as an implicit H=8 prospective-value policy simply by looking farther ahead.

Therefore spontaneous return remains explainable without introducing a
prospective semantic preference:

`currently strong retained geometry -> return -> generic state dynamics`.

A future §38 experiment should not merely extend the horizon until a favorable
mean appears.

A stronger next question must identify a new falsifiable residual that is not
already explained by:

- current slow-score capture;
- recency / spacing;
- finite affine capacity;
- immediate prospective-value failure;
- H=8 future-environment sensitivity;
- generic reexperience and consolidation.

No target-specific interest score, age slot, recurrence counter, review
priority, or retrieval trick should be introduced merely to rescue the claim.

FOUNDATION §38 remains **OPEN / exploratory**.
