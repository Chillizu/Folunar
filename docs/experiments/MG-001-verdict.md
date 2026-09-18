# MG-001 v1 — benchmark-hardening addendum

Date: 2026-09-18

Canonical frozen result: [MG-001 result v1](./MG-001-result-v1.md)

## Status

**MG-001 v1 passes its frozen non-parametric episodic-memory baseline gate.**
The stronger Foundation-level memory research question remains open.

This addendum records an interpretation issue found after the run; it does not
rewrite the preregistration or invalidate the canonical result.

## What the run established

At 100,000 generated environment steps, bounded recent context had fallen to
chance-like behavior while deterministic persistent episodic retrieval retained
the one-shot causal event perfectly. The target was absent from active context
in every evaluation.

That is enough to establish the P0 lifetime-memory substrate and to support the
next causal question tested by PG-001: whether experience can alter future
behavior without explicit episode retrieval at decision time.

## Benchmark weakness exposed by the result

The target memory is an effectively unique nearest neighbor: legal distractors
never match both the target program and suffix. Therefore B2's perfect score is
expected once persistence/retrieval is implemented correctly.

The run should **not** be interpreted as showing that:

- retrieval itself is a hard unsolved problem in this world;
- a more complex memory mechanism is justified;
- Folunar beats a strong vector-retrieval baseline;
- the full Foundation memory research agenda is closed.

Long lifetime length alone does not create meaningful memory interference.

## Foundation alignment

`FOUNDATION.md` explicitly keeps stronger comparisons open, including:

- context versus external episodic memory;
- top-k versus spreading activation;
- accessibility / strength / activation distinctions;
- conflicting and stale memories;
- eventual comparison against stronger retrieval and plastic mechanisms.

So the correct combined interpretation is:

> MG-001 v1 passed the frozen **baseline gate** and made the lifetime harness
> usable, while simultaneously revealing that the memory benchmark itself still
> needs an interference/ambiguity successor.

That successor can proceed in parallel later. It must not erase MG-001 v1 or
retroactively change its frozen criteria.
