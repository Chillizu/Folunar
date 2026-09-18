# MG-001 — Memory Gate preregistration

Status: **draft; do not interpret results as confirmatory until this document is frozen**

## Question

Under a fixed active-context budget, can an experience from the distant past
still produce a measurable improvement in present behavior?

This experiment is deliberately about **behavior**, not verbal recall.

## Hypothesis

An agent with a persistent memory mechanism will retain useful information
across long distractor intervals better than a no-memory agent and a bounded
recent-context baseline, without requiring the original experience to remain in
active context.

## Core event

At an early step, the world exposes a one-shot causal rule equivalent to:

> executable `vexa --p3` corrupts metadata when used on `.qri` artifacts.

Surface names, syntax tokens, and distractor rules are randomized per world so
pretrained world knowledge cannot solve the task directly.

## Delays

Initial engineering ladder:

- 100 steps
- 1,000 steps
- 10,000 steps
- 100,000 steps

Short delays are smoke tests only. The research gate is the long-delay regime.

## Fixed constraints

- Active context budget must be constant across conditions.
- The early causal rule must leave active context before delayed evaluation.
- Distractors must include semantically/structurally similar false rules.
- World seeds and evaluation opportunities are shared across conditions.
- The external verifier, not the agent, determines success.

## Baselines

B0. No persistent memory; bounded recent context only.

B1. Larger-but-still-bounded recent context, matched as fairly as practical.

B2. External episodic retrieval with deterministic top-k lookup.

Candidate mechanisms beyond B2 are **not** part of the first baseline freeze.

## Primary metric

`R(d) = P(correct behavior | delay=d)`

Report confidence intervals across independent world seeds.

## Secondary metrics

- active-context tokens/state budget;
- false-memory intrusion rate;
- storage growth;
- wall-clock / compute proxy;
- old-task regression where applicable.

## Initial go / no-go criterion

The exact numerical threshold must be frozen before confirmatory runs.
The Foundation-level target is meaningful retention at 100k steps under fixed
active context, with minimal regression of prior capability.

Until a numerical threshold and seed count are committed, runs are exploratory.

## Required trace fields

Each evaluated opportunity must be recoverable from the event log, including:

- run / episode / step;
- observation hash;
- action;
- predicted and actual outcome;
- retrieved memory IDs;
- plastic-state/checkpoint identity if one exists;
- permission decision;
- external artifact deltas;
- verifier result.

## Disconfirming outcomes we accept

- Bounded recent context is already sufficient.
- Simple external episodic retrieval matches more complex mechanisms.
- Long-delay retention improves but intrusion/compute cost makes it net worse.
- Apparent retention disappears under symbol randomization.
- Performance gains come from leaking the rule through the evaluator or prompt.

Any of these is a valid result and should be preserved.
