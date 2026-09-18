# IND-001 — Developmental Individualization v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §36 mechanism-track closure supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `80873ef`
- Frozen implementation: `1544cea`
- Confirmatory code revision:
  `1544cea9ed56bb104774b150b06a4325f3ccbe4c`
- Generator: `ind001-divergent-life-v1`
- Raw local run: `runs/ind001-confirmatory-v1/`
- Worlds: 128
- Lifetime experiences/clone: 80
- Primary shared probes: 64
- Common readaptation experiences/clone: 40
- Fresh post-readaptation probes: 64
- Runtime: 0.165 s

## Core mechanism

IND-001 adds no personality/profile module.

Both clones use the unchanged PG-005
`ErrorGatedProjectedFastMatrix`:

- one 2×2 matrix Φ;
- four floats;
- one update counter;
- fixed 40-byte serialization.

Clone identity exists only in runner bookkeeping.

## Initial identity

Before any experience:

- A/B serialized payload identity: **100% worlds**
- A/B policy objects are separate instances.

So the clones start from byte-identical persistent developmental state.

## Divergent lives

Each world defines two structurally related but different hidden lifetime
relations.

After 80 experiences each:

- post-life state differs: **100% worlds**
- mean four-float state L2 distance: **40.09**

No profile field or clone ID was added.

## Same unseen environment

Both clones then receive the same 64 unseen probe observations with identical
option ordering and no feedback.

Results:

- A/B action disagreement: **66.33%**
- A alignment with its own life-A relation: **90.28%**
- B alignment with its own life-B relation: **90.94%**
- lifetime/probe exact feature overlap: **0**

Thus the present input is held fixed while lifetime history predicts different
current behavior.

## Reset causal control

Two fresh zero-state cores receive the same primary probes.

Reset disagreement:

**0.0%**

The behavior divergence therefore disappears when learned developmental state is
removed.

## State-swap causal control

Post-life A and B 40-byte payloads are swapped into fresh clone shells.

Results:

- shell A carrying B state reproduces original B actions: **100%**
- shell B carrying A state reproduces original A actions: **100%**

The behavioral signature follows the learned state, not clone identity or shell
identity.

## Common readaptation

Before common feedback:

- A common-rule accuracy: **32.64%**
- B common-rule accuracy: **33.84%**

After 40 identical-format common experiences:

- A common-rule accuracy: **90.75%**
- B common-rule accuracy: **90.99%**
- A improvement: **+58.11pp**
- B improvement: **+57.15pp**
- post-readaptation A/B disagreement: **5.91%**

Readaptation curve:

| Common experiences | A | B |
|---:|---:|---:|
| 5 | 33.3% | 45.8% |
| 10 | 61.1% | 61.2% |
| 20 | 84.6% | 84.2% |
| 40 | 90.7% | 91.0% |

Different lives therefore create stable present-day behavioral differences
without making either clone permanently rigid.

## Frozen checks

All preregistered checks pass:

- [x] initial payload byte identity =1.00
- [x] post-life state difference >=0.99 worlds: **1.00**
- [x] same-input disagreement >=0.55: **0.663**
- [x] A life alignment >=0.85: **0.903**
- [x] B life alignment >=0.85: **0.909**
- [x] reset disagreement <=0.01: **0.000**
- [x] swap A→B signature agreement =1.00
- [x] swap B→A signature agreement =1.00
- [x] primary observations identical
- [x] no clone/life identity in S3 state
- [x] A post-common success >=0.85: **0.907**
- [x] B post-common success >=0.85: **0.910**
- [x] post-common disagreement <=0.20: **0.059**
- [x] A common improvement >=+0.20: **+0.581**
- [x] B common improvement >=+0.20: **+0.572**
- [x] lifetime/probe exact feature overlap =0
- [x] persistent state fixed at 40 bytes
- [x] capability boundary unchanged

**IND-001 v1 frozen primary verdict: PASS.**

## Interpretation

The supported claim is:

> In this controlled mechanism world, two byte-identical initial cores exposed
> to different lifetime experience streams acquire different persistent
> dispositions that causally produce different behavior under identical unseen
> inputs; those differences disappear under reset, follow the learned state
> under swap, and remain revisable under a later shared environment.

This is stronger than storing two different profile labels because the
difference is carried entirely by the same plastic state mechanism already used
in earlier gates.

## What this does not establish

IND-001 does not establish:

- human personality;
- subjective identity;
- autobiographical selfhood;
- moral personhood;
- social individuality;
- stable preferences across arbitrary domains;
- ecological long-term deployment.

The life relations are synthetic and low-dimensional.

The result supports **history-conditioned behavioral individuality**, not a
claim about consciousness or personhood.

## Research decision

IND-001 closes `FOUNDATION.md` §36 for the controlled mechanism track.

The next Foundation experiment is §37:

> can slow repeated deliberation naturally become a faster learned intuition
> without hand-authoring a new shortcut rule?

That experiment should remain separate from claims about personality or
selfhood.
