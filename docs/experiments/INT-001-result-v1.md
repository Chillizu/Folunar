# INT-001 — Slow Thinking to Learned Intuition v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §37 mechanism-track closure supported**

Run date: 2026-09-19

## Provenance

- Frozen preregistration: `3f330ab`
- Frozen implementation: `bc4d1e5`
- Confirmatory code revision:
  `bc4d1e5062ddd24823bc49d4746d334a8a708924`
- Generator: `int001-recurrent-evidence-v1`
- Raw local run: `runs/int001-confirmatory-v1/`
- Worlds: 128
- Lifetime experiences/world: 80
- Early probes/world: 128
- Late probes/world: 128
- Runtime: 6.078 s

## Core mechanism

INT-001 uses one recurrent decision equation before and after learning:

`h_t = h_{t-1} + e_t + 0.35 × tanh(s_φ(x)/8)`

with:

- stopping threshold: |h| >= 3.0;
- maximum recurrent steps: 64;
- slow micro-evidence: Normal(y×0.26, 1.0);
- one micro-evidence token per recurrent step;
- retrieval count: 0.

The only persistent quantity that changes is the unchanged PG-005 S3 state Φ.

There is no:

- fast model;
- slow model;
- router;
- answer cache;
- retrieval path;
- compile-to-reflex function;
- per-instance shortcut table.

## Primary result

| Metric | I1 early | I1 late | Reset late |
|---|---:|---:|---:|
| Accuracy | 86.4% | **96.9%** | 86.8% |
| Mean recurrent steps | 10.30 | **6.82** | 10.40 |
| Median recurrent steps | 8.0 | **5.5** | 8.0 |
| p90 recurrent steps | 20 | **13** | 21 |
| Mean active micro-evidence tokens | 10.30 | **6.82** | 10.40 |
| Retrieval count | 0 | **0** | 0 |

Derived:

- compute ratio: **0.662**
- recurrent-step reduction: **33.8%**
- accuracy gain: **+10.53pp**
- reset / late compute ratio: **1.526**
- direct one-step S3 diagnostic accuracy: **95.8%**

## Frozen baseline control

I0 keeps Φ fixed at zero but otherwise uses the same recurrent equation and
paired evidence-generation process.

I0:

- early accuracy: **86.41%**
- late accuracy: **86.78%**
- accuracy drift: **0.37pp**
- early mean steps: **10.300**
- late mean steps: **10.399**
- mean-step drift: **0.099**

So the cheaper late computation does not arise from the late probe set simply
being easier.

## Reset causal control

After I1 late evaluation, a fresh zero S3 state is evaluated on the same late
probe distribution.

Reset:

- mean steps: **10.399**
- accuracy: **86.78%**

The learned speed-up disappears with the learned developmental state.

This supports a causal interpretation:

> lower compute depends on Φ.

## Transfer / cache disproof

Lifetime feature vectors and late probe feature vectors have exact overlap:

**0**

Surface IDs and action strings are also fresh.

Direct S3 classification on late features is 95.8%, showing that lifetime
experience formed a transferable disposition over the hidden relation rather
than an instance-answer table.

No episodic retrieval is available.

## Frozen checks

All automated checks pass:

- [x] I1 early accuracy >=0.84: **0.864**
- [x] I1 late accuracy >=0.94: **0.969**
- [x] late accuracy not lower than early
- [x] late mean steps <=0.72 × early: **0.662**
- [x] late median <=0.75 × early: **5.5 / 8 = 0.688**
- [x] late p90 <=0.80 × early: **13 / 20 = 0.650**
- [x] active-token count equals recurrent steps
- [x] retrieval count =0
- [x] I0 mean-step drift <=0.25: **0.099**
- [x] I0 accuracy drift <=0.02: **0.0037**
- [x] reset steps restore >=0.95 × early
- [x] reset / late steps >=1.30: **1.526**
- [x] reset accuracy within ±0.02 of early
- [x] direct S3 diagnostic >=0.85: **0.958**
- [x] lifetime/late feature overlap =0
- [x] persistent state fixed at 40 bytes
- [x] recurrent equation/stopping criterion unchanged
- [x] no alternate fast path
- [x] capability boundary unchanged

**INT-001 v1 frozen primary verdict: PASS.**

## Interpretation

The strongest supported claim is:

> In this controlled task family, repeated verified experience changes the
> persistent plastic disposition such that the same recurrent decision dynamic
> reaches its stopping criterion with substantially fewer internal steps and
> active micro-evidence tokens, while accuracy improves on unseen inputs.

This operationalizes the §37 hypothesis:

> learned intuition can appear as faster convergence of the same dynamics,
> rather than as a separately authored System 1 component.

## What this does not establish

INT-001 does not establish:

- human intuition;
- reasoning compression in a language model;
- arbitrary chain-of-thought shortening;
- learned program synthesis;
- universal fast/slow cognition;
- conscious expertise.

The slow evidence channel is synthetic and the task family is low-dimensional.

## Research decision

INT-001 closes `FOUNDATION.md` §37 for the controlled mechanism track.

The next Foundation section, §38, is qualitatively different and explicitly
marks emergent goals/interests as low-evidence and easy to self-deceive about.

Do not promote §38 to a closed gate merely by observing repeated activity.
