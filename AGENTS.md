# AGENTS.md

## Project identity

Folunar is research on **persistent developmental intelligence**: bounded active
context, unbounded lifetime experience, and durable behavior change caused by
experience.

The normative research baseline is **FOUNDATION.md**. Do not silently replace
its definitions with generic "agent memory" conventions.

## Current phase

We are at **P0 / research infrastructure**. The next scientific target is the
Memory Gate, followed by Plasticity. Do not jump ahead to personality,
autonomous goals, curiosity, tool ecosystems, or a custom backbone before the
earlier gates earn them.

## Required research discipline

1. State a falsifiable hypothesis before implementing the mechanism.
2. Freeze baselines, metrics, and success criteria before reading results.
3. Preserve negative results and raw traces.
4. Keep external retrieval distinct from neural/plastic learning.
5. Do not call prompted behavior "emergence".
6. Keep active-context budget explicit in every long-horizon experiment.
7. Treat surprise/novelty/uncertainty as learning signals, not intrinsic value.
8. Keep the safety/capability boundary outside the plastic cognitive system.
9. Personal declarative facts should remain exportable/deletable by design.
10. Prefer the smallest mechanism that can survive the relevant ablation.

## Repository conventions

- `src/folunar/`: reusable runtime/research primitives.
- `tests/`: deterministic unit tests.
- `experiments/`: executable experiments and generators.
- `docs/experiments/`: preregistrations and post-run verdicts.
- `runs/`: local generated traces/results; should not be committed by default.
- `FOUNDATION.md`: research constitution and long-term framing.
- `CURRENT_STATUS.md`: current handoff/status snapshot.

Every experiment should record enough information to reproduce or diagnose it:
seed, code revision, configuration, active-context budget, observation/action/
outcome trace, memory reads/writes, plastic-state/checkpoint identity, verifier
outcome, and compute/time cost.

## Default validation

Use the lowest-cost deterministic checks first:

```bash
PYTHONPATH=src:experiments python3 -m unittest discover -s tests -v
```

When optional dev dependencies are installed:

```bash
uv run pytest
uv run ruff check .
```

## Change policy

Small coherent commits are preferred. A result-changing experiment should not
share a commit with unrelated refactors. Never delete historical evidence to
make a research line look cleaner.
