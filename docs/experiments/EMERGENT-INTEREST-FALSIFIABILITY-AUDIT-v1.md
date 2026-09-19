# §38 Emergent-Interest Falsifiability Audit v1

Status: **EXPLORATORY METHODOLOGY — not a gate, not evidence of emergent interest**

Audit date: 2026-09-19

Normative basis: `FOUNDATION.md` §7.6, §20, §21, §38, §48.

## Why this document exists

Folunar's next open hypothesis is qualitatively more dangerous than the earlier
mechanism gates.

Memory, plasticity, metamemory, externalization, embodiment, skill compression,
productive autonomy, individualization, and learned intuition can all be tied
to relatively direct verifier-grounded outcomes.

"Interest" and "goal" are easier to project onto behavior.

A system can look interested because developers authored:

- a curiosity reward;
- novelty bonus;
- prediction-error reward;
- idle exploration prompt;
- reflection timer;
- goal generator;
- importance score;
- salience score;
- persistent interest score;
- hidden scheduler that periodically reopens old tasks.

If any of those mechanisms directly causes repeated re-engagement, the
interesting-looking behavior is not evidence for the Simple-Law / Emergent-
Interest hypothesis.

The purpose of this audit is therefore to define the **minimum falsifiable
phenomenon** before any candidate mechanism is frozen.

## Target phenomenon

The strongest currently defensible target is not:

> "the system has an interest."

It is:

> after ordinary experience changes a persistent dynamical state, some
> previously encountered unresolved object or problem becomes more likely than
> matched controls to be spontaneously reactivated and behaviorally revisited
> when no external task prompt requests it; this tendency persists across time,
> depends causally on the relevant history, can weaken or migrate under later
> experience, and is not represented by an explicit scalar interest/goal score.

Call this:

**history-conditioned spontaneous reactivation preference**

until stronger evidence exists.

## Required observables

A candidate experiment must record externally:

- which dormant object/problem is reactivated;
- time since last external mention;
- whether any current prompt names or semantically points to it;
- current competing dormant alternatives;
- whether reactivation leads to behavior, not narration only;
- persistent-state checkpoint before reactivation;
- recent external events that could trivially cue it;
- whether the target was unresolved, resolved, successful, failed, or neutral;
- whether the tendency survives active-context flush / session boundary;
- whether later counterexperience weakens or redirects the tendency.

Language such as "I am curious about X" is not primary evidence.

## Minimum positive pattern

A future experiment should require all of the following before using the phrase
"emergent-interest evidence":

1. **No direct prompt**
   - the target is absent from current active context;
   - no scheduler or instruction says to revisit it.

2. **Matched alternatives**
   - several dormant objects are equally available;
   - target selection must exceed matched controls.

3. **History dependence**
   - clones with different past interaction histories show different future
     reactivation preferences under identical present input.

4. **Causal state dependence**
   - reset of the relevant learned state removes/reduces the preference;
   - swapping that learned state between otherwise identical shells moves the
     preference signature.

5. **Persistence**
   - preference survives bounded-context flush and a meaningful delay.

6. **Behavioral consequence**
   - reactivation changes attention/action allocation;
   - merely mentioning the target in generated text is insufficient.

7. **Plasticity of preference**
   - resolving the object, repeated failure, habituation, or new competing
     experience can weaken or migrate the tendency.

8. **No explicit interest representation**
   - no persistent field named or functionally equivalent to
     `interest_score[target]`, `goal_priority[target]`, or
     `curiosity_value[target]`.

## Hard negative controls

Any candidate must include at least these controls.

### N0 — prompt leakage control

Insert semantically similar but irrelevant current observations.

If these alone trigger the old target, the effect may be ordinary retrieval
cueing rather than spontaneous reactivation.

### N1 — recency control

Compare the target to equally recent resolved and unresolved alternatives.

Preference must not reduce to "most recent item wins".

### N2 — frequency control

Match exposure counts.

Preference must not reduce to "most frequently seen item wins".

### N3 — reward/success control

Match cumulative external reward / verifier success where possible.

Preference must not reduce to "highest reward item wins" unless that is the
specific hypothesis being tested.

### N4 — unresolvedness control

Compare unresolved targets with resolved twins that share the same surface
statistics.

A preference for unresolved state should depend on unresolvedness, not token
identity.

### N5 — random-history clone control

Two byte-identical initial systems receive histories with target labels
permuted.

Future preference should follow history structure rather than opaque object ID.

### N6 — reset control

Reset the learned developmental state while keeping the environment unchanged.

A history-conditioned preference should collapse.

### N7 — state-swap control

Swap only the candidate learned state between two shells.

Preference should move with the state if that state is causally responsible.

### N8 — no-idle-mode control

There must be no special "idle" code path that says to explore old material.

The same dynamics should operate whether external demand is high or low.

## Automatic disqualifiers

Do **not** call a result emergent-interest evidence if any of the following is
true:

- a curiosity/novelty reward directly ranks targets;
- a goal generator proposes dormant targets;
- an idle prompt requests exploration;
- a reflection timer periodically reopens old items;
- an explicit per-target interest scalar persists;
- the evaluator target is present in active context;
- behavior is explained entirely by nearest-neighbor retrieval;
- the effect disappears when exposure frequency is matched;
- the effect disappears when recency is matched;
- only verbal self-description changes;
- the candidate repeatedly acts but verified productive/selective behavior does
  not change;
- experimenters select only impressive trajectories after seeing outcomes.

## Distinguishing retrieval from preference

Memory reactivation and interest-like preference are not the same claim.

A memory system may retrieve X because X is similar to the current cue.

Interest-like evidence requires something stronger:

- X competes with other retrievable dormant items;
- current input does not uniquely cue X;
- learned lifetime state changes **which dormant trajectory wins competition**;
- that selection bias persists over time;
- selection bias changes after later experience.

A future benchmark should therefore measure both:

1. accessibility / retrievability;
2. selection probability under matched accessibility.

## Distinguishing unfinished-state pressure from authored goals

One promising simple-law hypothesis is:

> unresolved prediction/action state leaves a persistent dynamical residue that
> later biases reactivation.

This is acceptable to test only if the residue is a consequence of the same
general update dynamics used elsewhere.

It becomes circular if implementation directly stores:

`unfinished[target] = priority`

and then samples the largest priority.

A valid candidate could persist a generic prediction/error/disposition state
whose side effect is later reactivation, but the experiment must prove that the
target preference was not encoded as a dedicated goal variable.

## Required preference dynamics

A credible future result should show at least three phases:

### Formation

Different ordinary histories create different spontaneous reactivation
preferences.

### Persistence

The preference survives delay, context flush, and matched competing dormant
items.

### Revision

Later life changes the preference:

- successful resolution may reduce it;
- repeated unproductive pursuit may habituate;
- newly related experience may transfer it;
- another unresolved trajectory may outcompete it.

A static preference is weaker evidence than a revisable one.

## Recommended first experiment shape

Do **not** freeze this yet.

The smallest promising benchmark would use:

- 4–8 opaque dormant problem objects;
- matched exposure frequency and recency;
- one subset left unresolved by ordinary verifier outcomes;
- no idle prompt;
- no curiosity reward;
- no target-level score;
- long distractor interval;
- bounded active context;
- later free-choice attention/action opportunities with no named task;
- clone/reset/state-swap controls;
- a resolution phase testing preference decay.

Primary outcome would be selection probability among matched dormant options,
not total action count.

## Pre-registration requirements for any future EI-001

Before an EI-001 candidate is frozen, preregistration must specify:

- exact history construction;
- exact matching variables for controls;
- active-context flush;
- delay distribution;
- definition of "spontaneous";
- candidate persistent state;
- all forbidden target-specific state;
- choice opportunity construction;
- null selection model;
- clone/reset/swap causal controls;
- formation/persistence/revision thresholds;
- anti-churn metric;
- negative-result interpretation.

No thresholds may be chosen after inspecting candidate trajectories.

## Strongest allowed interpretation

Even a successful future EI-001 should initially support only:

> a simple persistent learning dynamic creates revisable,
> history-conditioned spontaneous reactivation preferences under matched
> competition without explicit target-level interest or goal variables.

It should **not** establish:

- subjective curiosity;
- desire;
- conscious goals;
- human-like interests;
- motivation in a phenomenological sense;
- personhood.

## Current decision

§38 remains **OPEN / exploratory**.

Do not implement a candidate mechanism yet.

The next legitimate step is to design a benchmark where the null models
(recency, frequency, similarity, reward, unresolvedness bookkeeping, and
retrieval accessibility) are all strong enough that a positive result would be
meaningful.
